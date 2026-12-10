"""How "Popular" is decided: a copy of tools/rank.py in the about.samarthya.me repo. Keep the two in step.

build_stats.py calls popularity_score() once per post that has reading data and keeps the nine highest.
"""

import math


def popularity_score(views_28d: int, views_90d: int, views_all: int, avg_engagement_s: float, age_days: int,
                     tracked_days: int) -> float:
    """Return a score; higher means more popular. Only the order matters, not the scale.

    Recent views weigh most, older views count as a yearly rate (so a post doesn't win only by being old), log1p
    keeps a bot spike from dominating, and time spent reading is a capped multiplier (a 0-second page loses most).
    """
    recent = max(views_28d, 0)
    middle = max(views_90d - views_28d, 0)
    older = max(views_all - views_90d, 0)

    years = max(min(age_days, tracked_days) - 90, 0) / 365
    older_per_year = older / max(years, 1)
    views_score = (
        0.45 * math.log1p(recent)
        + 0.30 * math.log1p(middle)
        + 0.25 * math.log1p(older_per_year)
    )

    engagement = min(max(avg_engagement_s, 0.0), 120.0)
    engagement_factor = 0.1 + 0.9 * engagement / 120.0
    return views_score * engagement_factor
