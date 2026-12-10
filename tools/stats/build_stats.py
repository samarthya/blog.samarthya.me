"""Write public/stats.json: reading numbers from Google Analytics, joined to the posts in public/catalog.json.

Run by the deploy workflow after `hugo` (on every push and once a day), so https://samarthya.me/stats.json is never
more than a day old. about.samarthya.me reads it in the browser (live.js) for its Popular tiles and Stats page.

    python tools/stats/build_stats.py public/catalog.json public/stats.json

Needs `google-analytics-data` and a service-account key with read access to the GA4 property (GA4_KEY = path to the
key file). Only totals are published: no visitor IDs, cities or single visits, and countries with fewer than
MIN_SESSIONS engaged sessions are folded into "other". If the key is missing or Google fails, the last published
stats.json is copied instead, so a bad day never blanks the numbers.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

try:
    import truststore  # only on a PC whose antivirus intercepts TLS; not installed (or needed) in CI

    truststore.inject_into_ssl()
except ImportError:
    pass

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rank import popularity_score  # noqa: E402

PROPERTY_ID = os.environ.get("GA4_PROPERTY", "316957082")  # samarthya.me GA4 property (not a secret)
SINCE = "2026-10-24"       # GA4 went live on the Hugo site
ALL_TIME = "2022-01-01"    # earliest data in the property (WordPress era)
MIN_SESSIONS = 3
LIVE = "https://samarthya.me/stats.json"


def report(client, dims, mets, start, order_metric=None, limit=10000):
    from google.analytics.data_v1beta.types import DateRange, Dimension, Metric, OrderBy, RunReportRequest

    req = RunReportRequest(
        property=f"properties/{PROPERTY_ID}",
        dimensions=[Dimension(name=d) for d in dims],
        metrics=[Metric(name=m) for m in mets],
        date_ranges=[DateRange(start_date=start, end_date="today")],
        order_bys=[OrderBy(metric=OrderBy.MetricOrderBy(metric_name=order_metric), desc=True)] if order_metric else [],
        limit=limit,
    )
    return [([d.value for d in r.dimension_values], [float(m.value) for m in r.metric_values])
            for r in client.run_report(req).rows]


def fetch(key: str) -> dict:
    """Everything the about site shows, straight from GA4 (same queries as its tools/fetch_ga4.py)."""
    from google.analytics.data_v1beta import BetaAnalyticsDataClient

    client = BetaAnalyticsDataClient.from_service_account_file(key, transport="rest")
    pages: dict[str, dict] = {}
    for window, start in (("v28", "28daysAgo"), ("v90", "90daysAgo"), ("vall", ALL_TIME)):
        for (path,), (views, engagement) in report(client, ["pagePath"], ["screenPageViews", "userEngagementDuration"],
                                                   start, "screenPageViews"):
            p = pages.setdefault(path, {"v28": 0, "v90": 0, "vall": 0, "eng": 0.0})
            p[window] = int(views)
            if window == "vall" and views:
                p["eng"] = engagement / views
    countries, other = [], 0
    for (name, iso), (engaged,) in report(client, ["country", "countryId"], ["engagedSessions"], ALL_TIME,
                                          "engagedSessions"):
        if engaged >= MIN_SESSIONS and iso and iso != "(not set)":
            countries.append({"name": name, "iso": iso, "engaged_sessions": int(engaged)})
        else:
            other += int(engaged)
    years = [{"year": int(y), "readers": int(u), "engaged_sessions": int(e)}
             for (y,), (u, e) in sorted(report(client, ["year"], ["activeUsers", "engagedSessions"], ALL_TIME))]
    totals = {}
    for name, start in (("since_hugo", SINCE), ("all_time", ALL_TIME)):
        rows = report(client, [], ["activeUsers", "screenPageViews", "engagedSessions"], start)
        users, views, engaged = rows[0][1] if rows else (0, 0, 0)
        totals[name] = {"since": start, "readers": int(users), "page_views": int(views),
                        "engaged_sessions": int(engaged)}
    return {"pages": pages, "countries": countries, "other": other, "years": years, "totals": totals}


def per_post(pages: dict, items: list[dict]) -> list[dict]:
    """Add up each post's numbers over its current path and its old /wps/ aliases (as build_data.py does)."""
    by_path = {}
    for item in items:
        if item.get("section") == "posts":
            for p in [item["path"], *item.get("aliases", [])]:
                by_path[p.rstrip("/") + "/"] = item
    out: dict[str, dict] = {}
    for path, m in pages.items():
        item = by_path.get(path.rstrip("/") + "/")
        if not item:
            continue
        t = out.setdefault(item["url"], {"item": item, "v28": 0, "v90": 0, "vall": 0, "eng_total": 0.0})
        for k in ("v28", "v90", "vall"):
            t[k] += m[k]
        t["eng_total"] += m["eng"] * m["vall"]  # weighted by views, not max()
    for t in out.values():
        t["eng"] = t["eng_total"] / t["vall"] if t["vall"] else 0.0
    return list(out.values())


def card(t: dict) -> dict:
    i = t["item"]
    return {"url": i["url"], "title": i["title"], "topic": i.get("topic") or "Notes", "image": i.get("image") or "",
            "date": i["date"], "reads_28d": t["v28"], "reads_all": t["vall"], "avg_read_s": round(t["eng"])}


def build(ga: dict, items: list[dict]) -> dict:
    today = date.today()
    tracked = (today - date.fromisoformat(ALL_TIME)).days
    posts = per_post(ga["pages"], items)
    popular = sorted(posts, key=lambda t: popularity_score(
        t["v28"], t["v90"], t["vall"], t["eng"], (today - date.fromisoformat(t["item"]["date"])).days, tracked),
        reverse=True)[:9]
    most_read = sorted(posts, key=lambda t: t["vall"], reverse=True)[:10]
    return {
        "version": 1,
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "totals": ga["totals"],
        "countries": {"count": len(ga["countries"]), "min_sessions": MIN_SESSIONS,
                      "top": ga["countries"][:10], "other": ga["other"]},
        "years": ga["years"],
        "popular": [card(t) for t in popular],
        "most_read": [card(t) for t in most_read],
    }


def keep_last(out: Path, why: str) -> None:
    print(f"::warning::stats.json not refreshed ({why}); keeping the published copy", file=sys.stderr)
    try:
        with urllib.request.urlopen(urllib.request.Request(LIVE, headers={"User-Agent": "samarthya.me-build"}),
                                    timeout=20) as r:
            data = json.load(r)
        out.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    except Exception as exc:  # first run, or the site is down: publish nothing rather than fail the deploy
        print(f"::warning::no published stats.json to keep either ({exc})", file=sys.stderr)


def main() -> None:
    catalog, out = Path(sys.argv[1]), Path(sys.argv[2])
    key = os.environ.get("GA4_KEY", "")
    if not key or not Path(key).is_file():
        return keep_last(out, "no GA4 key")
    try:
        ga = fetch(key)
    except Exception as exc:
        return keep_last(out, f"Google Analytics: {type(exc).__name__}")
    items = json.loads(catalog.read_text(encoding="utf-8"))["items"]
    stats = build(ga, items)
    out.write_text(json.dumps(stats, separators=(",", ":")), encoding="utf-8")
    t = stats["totals"]["all_time"]
    print(f"[stats] {len(ga['pages'])} paths -> {len(stats['popular'])} popular, {stats['countries']['count']} "
          f"countries, {t['page_views']:,} views since {ALL_TIME}", file=sys.stderr)


if __name__ == "__main__":
    main()
