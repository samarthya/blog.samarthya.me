"""Concept banners (feature.png) for the "Getting ready for quantum computers" series.

Each banner pictures the post's idea instead of a character: saved messages waiting for a key, a lock built together,
a magnifier over code, a path of warning signs, a road with milestones. The detailed diagrams are overview.svg
(tools/covers/quantum_safe_series.py), used in the post bodies.

Run from the repo root:  python tools/covers/quantum_safe_banners.py [part ... | shor]
"""
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from cloudflare_series import (ROOT, AMBER, CYAN, VIOLET, GREEN, RED, INK, SOFT, DIM, FONT,  # noqa: E402
                               esc, defs, backdrop, t, flowline)

TEAL = "#2dd4bf"
only = set(sys.argv[1:])     # part numbers, or "shor" for the explainer


def head(n, lines, sub, kicker=None):
    kicker = kicker or f"GETTING READY FOR QUANTUM · {n}"
    out = f'<text x="60" y="92" fill="{TEAL}" font-size="17" font-weight="700" letter-spacing="3.5">{esc(kicker)}</text>'
    for i, ln in enumerate(lines):
        out += f'<text x="60" y="{156 + i * 56}" fill="{INK}" font-size="48" font-weight="800">{esc(ln)}</text>'
    y = 156 + len(lines) * 56 - 8
    return out + f'<text x="60" y="{y}" fill="{SOFT}" font-size="21">{esc(sub)}</text>'


def padlock(x, y, s, col, open_=False, glow=True):
    """Padlock with its body's top-left at x, y; s = scale (body 80x64 at s=1)."""
    sh = (f'<path d="M{x + 16 * s} {y} V{y - 22 * s} A{24 * s} {24 * s} 0 0 1 {x + 64 * s} {y - 22 * s}'
          f' V{y - (8 if open_ else 0) * s}" fill="none" stroke="{col}" stroke-width="{9 * s}" stroke-linecap="round"'
          + (f' transform="rotate(-24 {x + 16 * s} {y})"' if open_ else "") + '/>')
    body = (f'<rect x="{x}" y="{y}" width="{80 * s}" height="{64 * s}" rx="{12 * s}" fill="{col}"/>'
            f'<circle cx="{x + 40 * s}" cy="{y + 28 * s}" r="{8 * s}" fill="#0b1124"/>'
            f'<rect x="{x + 36 * s}" y="{y + 30 * s}" width="{8 * s}" height="{18 * s}" rx="{3 * s}" fill="#0b1124"/>')
    g = ' filter="url(#glow)"' if glow else ""
    return f'<g{g}>{sh}{body}</g>'


def envelope(x, y, w, h, col, label=None):
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#0f172a" stroke="{col}" stroke-width="2"/>'
           f'<path d="M{x} {y} L{x + w / 2} {y + h * .55} L{x + w} {y}" fill="none" stroke="{col}" stroke-width="2"/>')
    if label:
        out += t(x + 14, y + 24, label, 14, col, 800, mono=True)
    return out


def qubit(cx, cy, r, col):
    return (f'<g filter="url(#glow)" transform="translate({cx} {cy})">'
            + "".join(f'<ellipse rx="{r}" ry="{r * .34}" fill="none" stroke="{c}" stroke-width="2.5" transform="rotate({a})"/>'
                      for a, c in [(0, col), (60, CYAN), (-60, col)])
            + f'<circle r="{r * .2}" fill="{col}"/></g>')


def write(n, slug, alt, body):
    if only and str(n) not in only:
        return
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630" font-family="{FONT}">'
           f'<title>{esc(alt)}</title>{defs()}{body}</svg>\n')
    path = ROOT / "content" / "posts" / slug / "banner.svg"
    path.write_text(svg, encoding="utf-8")
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/titles/svg_to_png.py"), str(path),
                    str(path.with_name("feature.png"))], check=True)


# 0. three everyday objects: a padlock, a wax seal, a fingerprint
b = backdrop([(880, 320, 230, TEAL, .22), (280, 560, 170, VIOLET, .2), (1120, 90, 130, CYAN, .18)])
b += head(0, ["The locks I use", "without noticing"], "Key exchange, signatures, AES and hashes, in plain words")
objs = [("keep a secret", "X25519 · RSA · AES", TEAL), ("prove who wrote it", "ECDSA · EdDSA · RSA", VIOLET),
        ("prove nothing changed", "SHA-256 · HMAC", CYAN)]
for i, (lab, algs, col) in enumerate(objs):
    cx = 690 + i * 200
    b += f'<circle cx="{cx}" cy="330" r="78" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-opacity=".5" stroke-width="2"/>'
    if i == 0:
        b += padlock(cx - 40, 320, 1.0, col)
    elif i == 1:   # wax seal: scalloped disc with a check mark
        pts = " ".join(f"{cx + (46 if k % 2 == 0 else 40) * __import__('math').cos(k * 3.14159 / 12):.1f},"
                       f"{330 + (46 if k % 2 == 0 else 40) * __import__('math').sin(k * 3.14159 / 12):.1f}" for k in range(24))
        b += (f'<g filter="url(#glow)"><polygon points="{pts}" fill="{col}"/>'
              f'<circle cx="{cx}" cy="330" r="30" fill="none" stroke="#0b1124" stroke-width="3"/>'
              f'<path d="M{cx - 14} 330 L{cx - 4} 341 L{cx + 16} 318" fill="none" stroke="#0b1124" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g>')
    else:          # fingerprint: nested arcs
        b += '<g filter="url(#glow)" fill="none" stroke-linecap="round">' + "".join(
            f'<path d="M{cx - r} {350} A{r} {r * 1.25} 0 0 1 {cx + r} {350}" stroke="{col}" stroke-width="4"/>'
            for r in (10, 20, 30, 40)) + f'<path d="M{cx - 40} 350 V372 M{cx + 40} 350 V366 M{cx - 20} 350 V380 M{cx + 20} 350 V384" stroke="{col}" stroke-width="4"/></g>'
    b += t(cx, 448, lab, 16, INK, 800, "middle") + t(cx, 474, algs, 13, SOFT, 400, "middle", mono=True)
b += t(890, 548, "one website visit uses all three, in milliseconds", 15, SOFT, 400, "middle")
write(0, "quantum-safe-0-locks-i-use-every-day",
      "Three glowing everyday objects: a padlock for keep a secret (X25519, RSA, AES), a wax seal for prove who wrote it "
      "(ECDSA, EdDSA, RSA) and a fingerprint for prove nothing changed (SHA-256, HMAC). One website visit uses all three.", b)

# 1. saved messages, waiting for a key
b = backdrop([(860, 330, 220, VIOLET, .26), (300, 560, 170, TEAL, .18), (1120, 90, 140, RED, .16)])
b += head(1, ["Saved today,", "read tomorrow"], "Why a computer that doesn't exist yet worries me.")
# archive drawer with stacked envelopes
b += f'<rect x="600" y="250" width="300" height="250" rx="18" fill="#ffffff" fill-opacity=".05" stroke="#ffffff" stroke-opacity=".18"/>'
b += t(620, 280, "RECORDED", 13, SOFT, 700, ls=2.5)
for i, (lab, col) in enumerate([("1943", DIM), ("1977", DIM), ("2026", AMBER)]):
    b += envelope(630 + i * 14, 300 + i * 56, 230, 70, col, lab)
b += t(750, 528, "kept, not readable... yet", 15, SOFT, 400, "middle")
# arrow over time to an opened padlock and a qubit
b += flowline("M906 360 C960 300 1000 300 1030 330", "url(#flow)", 3, dash="8 8")
b += qubit(1060, 220, 46, VIOLET)
b += padlock(1020, 360, 1.1, RED, open_=True)
b += t(1064, 470, "read later", 16, RED, 700, "middle")
# timeline
b += f'<line x1="60" y1="560" x2="1140" y2="560" stroke="#ffffff" stroke-opacity=".2" stroke-width="2"/>'
for x, yr, lab, col in [(100, "1943", "Venona: saved", DIM), (290, "1946", "first read", DIM), (480, "1977", "RSA", CYAN),
                        (660, "1994", "Shor's algorithm", VIOLET), (860, "2026", "traffic recorded", AMBER), (1080, "?", "quantum computer", RED)]:
    b += f'<circle cx="{x}" cy="560" r="7" fill="{col}"/>' + t(x, 545, yr, 15, col, 800, "middle", mono=True) + t(x, 590, lab, 14, SOFT, 400, "middle")
write(1, "quantum-safe-1-why-i-started-worrying",
      "An archive drawer of sealed envelopes labelled 1943, 1977 and 2026, kept but unreadable, with a dashed arrow to a "
      "glowing quantum atom and an opened red padlock labelled read later. A timeline: 1943 Venona saved, 1946 first "
      "read, 1977 RSA, 1994 Shor's algorithm, 2026 traffic recorded, and a question mark for the quantum computer.", b)

# 2. three new padlocks on the bench, with their sizes
b = backdrop([(850, 300, 230, TEAL, .22), (280, 560, 170, CYAN, .18), (1120, 90, 130, VIOLET, .2)])
b += head(2, ["Holding the new", "locks in my hand"], "ML-KEM, ML-DSA and SLH-DSA, run and measured")
for i, (name, std, size, w, col) in enumerate([("ML-KEM", "FIPS 203", "1,184 B key", 70, TEAL),
                                                ("ML-DSA", "FIPS 204", "3,309 B sig", 120, CYAN),
                                                ("SLH-DSA", "FIPS 205", "7,856 B sig", 170, VIOLET)]):
    x = 640 + i * 180
    b += padlock(x, 300, 1.15, col)
    b += t(x + 46, 410, name, 18, INK, 800, "middle", mono=True) + t(x + 46, 434, std, 14, SOFT, 400, "middle")
    b += f'<rect x="{x + 46 - w / 2}" y="{510}" width="{w}" height="14" rx="7" fill="{col}" fill-opacity=".8"/>'
    b += t(x + 46, 552, size, 14, col, 700, "middle", mono=True)
# a key turning in the first lock
b += (f'<g filter="url(#glow)"><circle cx="560" cy="420" r="22" fill="none" stroke="{AMBER}" stroke-width="7"/>'
      f'<path d="M578 404 L650 345 M620 370 L632 384 M636 356 L648 370" stroke="{AMBER}" stroke-width="7" stroke-linecap="round"/></g>')
b += t(60, 440, "$ go run .", 20, GREEN, 700, mono=True) + t(60, 474, "same secret:   true", 20, INK, 400, mono=True)
b += t(60, 530, "$ openssl pkeyutl -verify ...", 18, GREEN, 700, mono=True) + t(60, 562, "Signature Verified Successfully", 18, INK, 400, mono=True)
write(2, "quantum-safe-2-holding-the-new-locks",
      "A key turning in the first of three glowing padlocks labelled ML-KEM (FIPS 203), ML-DSA (FIPS 204) and SLH-DSA "
      "(FIPS 205), with bars growing from a 1,184-byte key to a 3,309-byte and a 7,856-byte signature. Terminal lines: "
      "go run . prints same secret: true, and openssl prints Signature Verified Successfully.", b)

# 3. a lock built together
b = backdrop([(860, 340, 230, TEAL, .24), (260, 560, 170, VIOLET, .2), (1120, 80, 130, CYAN, .18)])
b += head(3, ["Who's already", "working on it?"], "Meeting the PQCA, the open-source alliance")
tiles = [("Open Quantum Safe", "try every algorithm", CYAN), ("PQ Code Package", "verified ML-KEM, ML-DSA", GREEN),
         ("CBOMkit", "find your crypto", TEAL), ("you and me", "inventory, then change", AMBER)]
# a big padlock made of four tiles
b += f'<path d="M760 250 V200 A110 110 0 0 1 980 200 V250" fill="none" stroke="{TEAL}" stroke-width="22" stroke-linecap="round" filter="url(#glow)"/>'
for i, (name, sub, col) in enumerate(tiles):
    x, y = 690 + (i % 2) * 182, 250 + (i // 2) * 128
    b += (f'<rect x="{x}" y="{y}" width="172" height="118" rx="16" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-width="2"/>'
          + t(x + 86, y + 52, name, 17, INK, 800, "middle") + t(x + 86, y + 80, sub, 13, SOFT, 400, "middle"))
b += t(870, 540, "Linux Foundation · since 6 February 2024", 15, SOFT, 400, "middle")
for i, (n_, step) in enumerate([("1", "inventory"), ("2", "abstract"), ("3", "go hybrid"), ("4", "test alternatives")]):
    y = 330 + i * 52
    b += f'<circle cx="80" cy="{y}" r="16" fill="none" stroke="{TEAL}" stroke-width="2"/>' + t(80, y + 6, n_, 15, TEAL, 800, "middle")
    b += t(108, y + 7, step, 22, INK, 700)
write(3, "quantum-safe-3-who-is-the-pqca",
      "A large padlock built from four tiles: Open Quantum Safe (try every algorithm), PQ Code Package (verified ML-KEM "
      "and ML-DSA), CBOMkit (find your crypto) and you and me (inventory, then change), under the Linux Foundation since "
      "6 February 2024. On the left, the PQCA's four steps: inventory, abstract, go hybrid, test alternatives.", b)

# 4. a magnifier over code
b = backdrop([(860, 330, 220, CYAN, .22), (250, 560, 160, AMBER, .18), (1120, 90, 130, VIOLET, .2)])
b += head(4, ["Where is", "my crypto?"], "Meeting the CBOM: an inventory of every lock")
code = [("import jwt", None), ("key = ec.generate_private_key(...)", "ECDSA"), ("jwt.encode(claims, key)", None),
        ("aes = AESGCM(secret)", "AES"), ("rsa.generate_private_key(2048)", "RSA"), ("hashlib.sha256(data)", "SHA-256")]
b += f'<rect x="600" y="200" width="540" height="300" rx="18" fill="#05080f" stroke="#ffffff" stroke-opacity=".15"/>'
for i, (ln, tag) in enumerate(code):
    y = 240 + i * 42
    b += t(624, y + 6, ln, 16, SOFT if not tag else INK, 400, mono=True)
    if tag:
        col = RED if tag in ("ECDSA", "RSA") else GREEN
        b += f'<rect x="980" y="{y - 14}" width="130" height="28" rx="14" fill="{col}" fill-opacity=".16" stroke="{col}"/>' + t(1045, y + 6, tag, 13, col, 700, "middle")
b += f'<circle cx="800" cy="330" r="86" fill="#ffffff" fill-opacity=".04" stroke="{CYAN}" stroke-width="7" filter="url(#glow)"/>'
b += f'<path d="M862 392 L930 460" stroke="{CYAN}" stroke-width="16" stroke-linecap="round"/>'
b += t(60, 380, "algorithm · certificate", 20, CYAN, 700, mono=True) + t(60, 414, "protocol · key material", 20, AMBER, 700, mono=True)
b += t(60, 470, "red: a quantum computer breaks it", 17, RED, 600) + t(60, 500, "green: it stays", 17, GREEN, 600)
b += t(870, 548, "one CycloneDX file lists them all, with file and line", 15, SOFT, 400, "middle")
write(4, "quantum-safe-4-where-is-my-crypto",
      "A magnifying glass over lines of code. Lines that create an ECDSA key, an RSA key, AES-GCM and SHA-256 are tagged; "
      "ECDSA and RSA in red because a quantum computer breaks them, AES and SHA-256 in green because they stay. One "
      "CycloneDX file lists algorithms, certificates, protocols and key material, with file and line.", b)

# 5. a path of warning signs to a thin report
b = backdrop([(320, 420, 200, RED, .2), (950, 330, 220, TEAL, .2), (1120, 80, 130, VIOLET, .18)])
b += head(5, ["What broke when", "I scanned a repo"], "CBOMkit on a real open-source project")
b += flowline("M70 520 C200 440 300 560 420 480 C520 410 600 520 720 440", "url(#flow)", 4, dash="10 10")
for i, (x, y, lab) in enumerate([(110, 490, "TLS trust"), (230, 470, "401"), (350, 510, "long paths"),
                                 (470, 450, "tests"), (600, 480, "empty file")]):
    b += (f'<path d="M{x} {y - 36} L{x + 32} {y + 20} L{x - 32} {y + 20} Z" fill="{AMBER}" fill-opacity=".18" stroke="{AMBER}" stroke-width="3" stroke-linejoin="round"/>'
          + t(x, y + 12, "!", 28, AMBER, 900, "middle") + t(x, y + 48, lab, 14, SOFT, 600, "middle"))
b += f'<rect x="780" y="210" width="360" height="330" rx="18" fill="#ffffff" fill-opacity=".05" stroke="{TEAL}" stroke-width="2"/>'
b += t(810, 246, "cbom.json · PyJWT", 16, TEAL, 700, mono=True)
b += t(810, 330, "14", 72, INK, 800) + t(910, 300, "algorithms", 18, SOFT) + t(910, 326, "in the docs", 18, SOFT)
b += t(810, 430, "1", 72, RED, 800) + t(910, 400, "found by", 18, SOFT) + t(910, 426, "the scanner", 18, SOFT)
b += t(810, 508, "34 file findings, mostly test keys", 16, AMBER, 600)
write(5, "quantum-safe-5-what-broke-with-cbomkit",
      "A dashed path with five amber warning signs, TLS trust, 401, long paths, tests and empty file, leading to a report "
      "card for PyJWT: 14 algorithms in the docs, 1 found by the scanner, and 34 file findings, mostly test keys.", b)

# 6. a road with milestones to a new lock
b = backdrop([(950, 330, 220, GREEN, .2), (300, 560, 180, TEAL, .2), (1120, 80, 130, VIOLET, .18)])
b += head(6, ["So how am I", "getting ready?"], "A plan with open-source tools, one step at a time")
b += f'<path d="M80 560 C300 560 360 470 560 470 C760 470 800 380 1000 370" fill="none" stroke="#ffffff" stroke-opacity=".12" stroke-width="34" stroke-linecap="round"/>'
b += flowline("M80 560 C300 560 360 470 560 470 C760 470 800 380 1000 370", "url(#flow)", 3, dash="12 12")
for x, y, lab, sub, col in [(250, 540, "now", "CBOM in CI", TEAL), (520, 472, "next", "hybrid TLS", CYAN),
                            (760, 430, "later", "new signatures", VIOLET)]:
    b += (f'<path d="M{x} {y} V{y - 70}" stroke="{col}" stroke-width="3"/>'
          f'<path d="M{x} {y - 70} L{x + 46} {y - 58} L{x} {y - 46} Z" fill="{col}"/>'
          + t(x + 8, y - 84, lab, 18, col, 800) + t(x + 8, y + 26, sub, 15, SOFT, 600))
b += padlock(1010, 280, 1.25, GREEN)
b += t(1060, 395, "ML-KEM", 16, GREEN, 700, "middle", mono=True)
b += t(1060, 420, "and the next one", 14, SOFT, 400, "middle")
b += f'<rect x="860" y="470" width="110" height="34" rx="17" fill="{AMBER}" fill-opacity=".16" stroke="{AMBER}"/>' + t(915, 492, "2030", 15, AMBER, 700, "middle", mono=True)
b += f'<rect x="990" y="470" width="110" height="34" rx="17" fill="{RED}" fill-opacity=".16" stroke="{RED}"/>' + t(1045, 492, "2035", 15, RED, 700, "middle", mono=True)
write(6, "quantum-safe-6-how-i-am-getting-ready",
      "A road with three flags, now: CBOM in CI, next: hybrid TLS, later: new signatures, leading to a green padlock "
      "labelled ML-KEM and the next one, with markers for 2030 and 2035.", b)

# shor: a clock with a repeating rhythm opens the old lock; a grid with a nudged point keeps the new one shut
b = backdrop([(780, 360, 200, RED, .16), (1020, 330, 210, GREEN, .18), (300, 560, 170, VIOLET, .2)])
b += head("shor", ["What Shor breaks,", "what lattices keep"], "A rhythm to find, and a grid without one",
          kicker="GETTING READY FOR QUANTUM · EXPLAINED")
# the clock: 4 marks, the hand back at the start every 4 steps
cx, cy = 720, 318
b += f'<circle cx="{cx}" cy="{cy}" r="74" fill="#0f172a" stroke="{AMBER}" stroke-width="4" filter="url(#glow)"/>'
for k, lab in enumerate(["1", "7", "4", "13"]):
    import math
    a = -math.pi / 2 + k * math.pi / 2
    b += (f'<circle cx="{cx + 54 * math.cos(a):.1f}" cy="{cy + 54 * math.sin(a):.1f}" r="5" fill="{AMBER}"/>'
          + t(cx + 92 * math.cos(a), cy + 92 * math.sin(a) + 6, lab, 17, AMBER, 700, "middle", mono=True))
b += f'<path d="M{cx} {cy} L{cx} {cy - 50}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="7" fill="{INK}"/>'
b += padlock(680, 488, .9, RED, open_=True)
b += t(cx, 590, "RSA: the rhythm gives it away", 15, SOFT, 600, "middle")
# the lattice: slanted grid, one nudged point
for r in range(5):
    for c in range(5):
        b += f'<circle cx="{870 + c * 50 + r * 18}" cy="{230 + r * 42}" r="4.5" fill="{VIOLET}"/>'
b += f'<circle cx="1013" cy="308" r="9" fill="{AMBER}" filter="url(#glow)"/>'
b += f'<line x1="1006" y1="314" x2="992" y2="326" stroke="{AMBER}" stroke-width="2" stroke-dasharray="4 3"/>'
b += padlock(970, 488, .9, GREEN)
b += t(1006, 590, "ML-KEM: no rhythm to find", 15, SOFT, 600, "middle")
write("shor", "what-shor-breaks-what-lattices-keep",
      "Left, a clock with four marks, 1, 7, 4 and 13, whose hand comes back every four steps, above an open red padlock: "
      "RSA, the rhythm gives it away. Right, a slanted grid of points with one glowing point nudged off it, above a "
      "closed green padlock: ML-KEM, no rhythm to find.", b)
