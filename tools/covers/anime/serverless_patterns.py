"""Anime cover for "Serverless patterns" (2019), in the refined bust-portrait style (refined.py).

The post's idea: a startup can skip the upfront cost of a VM and pay only for what runs; the services come as
storage, computing and others. The character is a young founder with a laptop bag look: a girl with short teal hair
and violet eyes in a mustard jacket, beside a glowing cloud that runs little function blocks on demand.

Run from the repo root:  python tools/covers/anime/serverless_patterns.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import refined as R  # noqa: E402

SKY = ("#cffafe", "#e0f2fe", "#fff7ed")
ACCENT = "#0e7490"
PX, PY, PW = 640, 128, 510


def cloud_holo(x=548, y=196):
    """A glowing cloud with three function blocks dropping out of it, one of them lit (running), and a meter."""
    c = ACCENT
    cloud = ("M-58 6 C-74 6 -80 -16 -64 -26 C-66 -48 -40 -58 -26 -44 C-18 -66 18 -68 26 -46 "
             "C44 -60 72 -44 62 -22 C80 -18 78 8 58 8 Z")
    inner = (f'<path d="{cloud}" fill="#ffffff" fill-opacity="0.85" stroke="{c}" stroke-width="3"/>'
             f'<text x="0" y="-12" text-anchor="middle" font-family="Consolas, Menlo, monospace" font-size="26" '
             f'font-weight="800" fill="{c}">λ</text>'
             + "".join(f'<path d="M{bx} 12 V{by - 12}" stroke="{c}" stroke-width="2" stroke-dasharray="3 4" opacity="0.7"/>'
                       f'<rect x="{bx - 13}" y="{by - 12}" width="26" height="22" rx="6" fill="{fill}" stroke="{c}" stroke-width="2"/>'
                       for bx, by, fill in [(-38, 40, "#ffffff"), (0, 56, "#22d3ee"), (38, 40, "#ffffff")])
             + '<path d="M-6 56 l4 5 l8 -10" stroke="#ffffff" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    return (f'<g transform="translate({x} {y})">'
            f'<circle r="78" fill="#ffffff" opacity="0.35"/>'
            f'<circle r="78" fill="none" stroke="{c}" stroke-opacity="0.35" stroke-width="1.5" stroke-dasharray="3 6"/>'
            f'<g filter="url(#glow)">{inner}</g></g>')


fig = R.figure("short", ("#5eead4", "#0f766e", "#134e4a"), ("#3b0764", "#7c3aed", "#ddd6fe"),
               outfit=("#eab308", "#a16207"), shirt="#f8fafc", acc="#0e7490", earring=True, mouth="smile")
panel, h = R.steps_panel(PX, PY, PW, "Why go serverless?", [
    ("No upfront VM", "pay per use"),
    ("Storage", "buckets, DBs"),
    ("Computing", "functions"),
    ("Others", "queues, APIs"),
], ACCENT)
body = (fig + cloud_holo() + R.kicker(PX, 92, "Serverless patterns", ACCENT) + panel
        + R.chips(PX, PY + h + 22, ["startup friendly", "scales to zero"], ACCENT))

R.write("serverless-patterns",
        "Anime illustration: a girl with short teal hair and violet eyes, in a mustard jacket, beside a glowing cloud "
        "marked lambda that drops small function blocks, one lit as running, and a panel 'Why go serverless?': no "
        "upfront VM, pay per use; storage such as buckets and databases; computing as functions; others such as queues "
        "and APIs. Chips read startup friendly and scales to zero.",
        SKY, ACCENT, [(1050, 100, 210, "#a5f3fc", .55), (120, 560, 220, "#fde68a", .45), (720, 610, 170, "#bae6fd", .5)],
        body)
