"""Anime cover for "Three things osv.dev taught me", refined style (refined.py).

Character: a young man with short silver-blue hair, violet eyes and round glasses, in a forest-green jacket, beside a
glowing data grid (the raw OSV export he counted), with the three learnings on a glass panel.
Run from the repo root:  python tools/covers/anime/osv_three_things.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import refined as R  # noqa: E402

ACCENT = "#7c3aed"
PX, PY, PW = 640, 128, 510

panel, h = R.steps_panel(PX, PY, PW, "What the raw data showed", [
    ("npm records: malware", "96.5%"),
    ("Ubuntu 18.04's fixed Log4j", "2.10"),
    ("records for one bug", "17")], ACCENT)

body = (R.figure("short", ("#cbd5e1", "#64748b", "#1e293b"), ("#5b21b6", "#8b5cf6", "#ddd6fe"),
                 outfit=("#166534", "#14532d"), shirt="#f8fafc", acc="#a78bfa", glasses=True, mouth="smile")
        + R.holo("matrix", ACCENT)
        + R.kicker(PX, 92, "osv.dev · three learnings", ACCENT)
        + panel
        + R.chips(PX, PY + h + 22, ["malware", "backports", "aliases"], ACCENT))

R.write("three-things-osv-dev-taught-me",
        "Anime illustration: a young man with short silver-blue hair, violet eyes and round glasses, in a forest-green "
        "jacket, beside a glowing data grid, and a panel titled What the raw data showed: npm records: malware, "
        "96.5%; Ubuntu 18.04's fixed Log4j, 2.10; records for one bug, 17; chips read malware, backports, aliases",
        ("#ddd6fe", "#ede9fe", "#f0fdf4"), ACCENT,
        [(1050, 100, 200, "#c4b5fd", .5), (120, 560, 220, "#bbf7d0", .45), (720, 610, 170, "#bae6fd", .45)],
        body)
