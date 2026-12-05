"""Point the previous part of a series at a newly published part.

Usage (from the repo root):
    python -I tools/series/link_next.py content/posts/<new-part-slug>

What it does to the previous part (same `series`, `series_order` one lower):
  * sets `lastmod:` to the new part's `date:` so the site shows "Updated <date>";
  * adds (or replaces) a "Next in this series" line just above `## Takeaways`
    (or above `## References` when there is no Takeaways section).

Run it in the same commit that publishes the new part. A series never promises
how many parts it will have: each post only ever links to the one after it,
and only once that one exists.
"""
import re
import sys
from pathlib import Path

MARK_START = "<!-- series-next -->"
MARK_END = "<!-- /series-next -->"


def front_matter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        raise SystemExit("no YAML front matter found")
    return m


def field(fm, name):
    m = re.search(rf"^{name}:\s*(.+)$", fm, re.M)
    return m.group(1).strip() if m else None


def main(bundle):
    new_md = Path(bundle) / "index.md"
    new_text = new_md.read_text(encoding="utf-8")
    new_fm = front_matter(new_text).group(1)
    series, order = field(new_fm, "series"), field(new_fm, "series_order")
    date, title = field(new_fm, "date"), field(new_fm, "title").strip('"')
    if not (series and order and date):
        raise SystemExit(f"{new_md}: needs series, series_order and date")
    want = int(order) - 1
    if want < 0:
        print("first part of the series, nothing to link")
        return

    prev_md = None
    for md in Path("content/posts").glob("*/index.md"):
        fm = front_matter(md.read_text(encoding="utf-8")).group(1)
        if field(fm, "series") == series and field(fm, "series_order") == str(want):
            prev_md = md
            break
    if prev_md is None:
        raise SystemExit(f"no part {want} found in series {series}")

    text = prev_md.read_text(encoding="utf-8")
    m = front_matter(text)
    fm = m.group(1)
    if re.search(r"^lastmod:", fm, re.M):
        fm = re.sub(r"^lastmod:.*$", f"lastmod: {date}", fm, flags=re.M)
    else:
        fm = re.sub(r"^(date:.*)$", rf"\1\nlastmod: {date}", fm, count=1, flags=re.M)
    body = text[m.end():]

    slug = Path(bundle).name
    block = (f"{MARK_START}\n**Next in this series:** "
             f'[{title}]({{{{< relref "/posts/{slug}" >}}}})\n{MARK_END}\n\n')
    body = re.sub(re.escape(MARK_START) + r".*?" + re.escape(MARK_END) + r"\n\n", "", body, flags=re.S)
    anchor = "## Takeaways" if "\n## Takeaways" in body else "## References"
    if f"\n{anchor}" not in body:
        raise SystemExit(f"{prev_md}: no '{anchor}' heading to place the link above")
    body = body.replace(f"\n{anchor}", f"\n{block}{anchor}", 1)

    prev_md.write_text(f"---\n{fm}\n---\n{body}", encoding="utf-8", newline="\n")
    print(f"{prev_md}: lastmod {date}, next -> {slug}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
