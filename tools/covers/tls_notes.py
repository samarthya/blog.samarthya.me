"""Banners (banner.svg -> feature.png) and body diagrams (overview.svg) for standalone TLS posts:
the RFC 9846 "new edition" post, the antivirus interception story, the crypto cheat sheet, the packet capture post and the tshark quick start.

Run from the repo root:  python tools/covers/tls_notes.py [preview-dir] [rfc|antivirus|cheatsheet|packets|tshark ...]
"""
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from cloudflare_series import (ROOT, AMBER, CYAN, VIOLET, GREEN, RED, INK, SOFT, DIM, FONT,  # noqa: E402
                               esc, defs, backdrop, card, t, pill, flowline)
TEAL = "#2dd4bf"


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

PREVIEW = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None


def svg(alt, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630" font-family="{FONT}">'
            f'<title>{esc(alt)}</title>{defs()}{body}</svg>\n')


def alt_of(slug):
    text = (ROOT / "content" / "posts" / slug / "index.md").read_text(encoding="utf-8")
    start = text.index("![") + 2
    return text[start:text.index("](overview.svg", start)]


def render(path, out):
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/titles/svg_to_png.py"), str(path), str(out)], check=True)


def write(slug, banner_alt, banner, overview):
    d = ROOT / "content" / "posts" / slug
    (d / "banner.svg").write_text(svg(banner_alt, banner), encoding="utf-8")
    render(d / "banner.svg", d / "feature.png")
    (d / "overview.svg").write_text(svg(alt_of(slug), overview), encoding="utf-8")
    if PREVIEW:
        PREVIEW.mkdir(parents=True, exist_ok=True)
        render(d / "overview.svg", PREVIEW / f"{slug}.png")


def kicker(text, y=92):
    return f'<text x="60" y="{y}" fill="{TEAL}" font-size="17" font-weight="700" letter-spacing="3.5">{esc(text)}</text>'


def big(lines, sub, y0=156):
    out = "".join(f'<text x="60" y="{y0 + i * 56}" fill="{INK}" font-size="48" font-weight="800">{esc(l)}</text>'
                  for i, l in enumerate(lines))
    return out + f'<text x="60" y="{y0 + len(lines) * 56 - 8}" fill="{SOFT}" font-size="21">{esc(sub)}</text>'


def book(x, y, w, h, col, title, edition, year, glow=False):
    g = ' filter="url(#glow)"' if glow else ""
    return (f'<g{g}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{col}" fill-opacity=".18" stroke="{col}" stroke-width="3"/>'
            f'<rect x="{x}" y="{y}" width="18" height="{h}" rx="6" fill="{col}" fill-opacity=".6"/></g>'
            + t(x + w / 2 + 9, y + 60, title, 26, INK, 800, "middle")
            + t(x + w / 2 + 9, y + 100, edition, 16, col, 700, "middle", mono=True)
            + t(x + w / 2 + 9, y + 128, year, 15, SOFT, 400, "middle"))


# ---------- RFC 9846 ----------
def rfc():
    slug = "tls-rulebook-new-edition-rfc-9846"
    b = backdrop([(880, 320, 230, TEAL, .22), (280, 560, 170, VIOLET, .2), (1120, 90, 130, CYAN, .18)])
    b += kicker("A NEW EDITION") + big(["The padlock's", "new rulebook"], "TLS 1.3, rewritten in 2026. Same version number.")
    b += book(640, 230, 200, 260, DIM, "TLS 1.3", "RFC 8446", "2018")
    b += book(900, 210, 220, 290, TEAL, "TLS 1.3", "RFC 9846", "July 2026", glow=True)
    b += f'<rect x="980" y="180" width="150" height="34" rx="17" fill="{AMBER}" fill-opacity=".18" stroke="{AMBER}"/>' + t(1055, 203, "2nd edition", 15, AMBER, 700, "middle")
    b += padlock(978, 400, .8, GREEN, glow=False)
    b += flowline("M846 360 C866 350 880 350 896 360", INK, 3, glow=False)
    for i, (n, lab) in enumerate([("1", "old versions shut out"), ("2", "keys stay fresh"), ("3", "tidier rules"), ("4", "room for new locks")]):
        y = 380 + i * 48
        b += f'<circle cx="80" cy="{y}" r="16" fill="none" stroke="{TEAL}" stroke-width="2"/>' + t(80, y + 6, n, 15, TEAL, 800, "middle")
        b += t(108, y + 7, lab, 21, INK, 700)
    banner_alt = ("Two rulebooks labelled TLS 1.3: the first edition, RFC 8446 from 2018, and a glowing second edition, "
                  "RFC 9846 from July 2026, with a green padlock. Four changes: old versions shut out, keys stay fresh, "
                  "tidier rules, room for new locks.")

    o = backdrop([(300, 380, 190, TEAL, .2), (900, 380, 190, VIOLET, .18), (1100, 80, 140, CYAN, .2)])
    o += (f'<text x="60" y="76" fill="{TEAL}" font-size="17" font-weight="700" letter-spacing="3.5">RFC 9846 · JULY 2026</text>'
          f'<text x="60" y="126" fill="{INK}" font-size="44" font-weight="800">Same version, new edition</text>'
          f'<text x="60" y="162" fill="{SOFT}" font-size="20">"A minor update to TLS 1.3 that retains the same version number and is backward compatible."</text>')
    o += card(60, 196, 300, 400)
    o += t(84, 228, "THE EDITIONS", 13, TEAL, 700, ls=2.5)
    for i, (r, yr, col, note) in enumerate([("RFC 8446", "2018", DIM, "first edition, now obsolete"), ("RFC 9846", "July 2026", TEAL, "current edition")]):
        y = 256 + i * 130
        o += f'<rect x="84" y="{y}" width="252" height="108" rx="12" fill="{col}" fill-opacity=".14" stroke="{col}"/>'
        o += t(104, y + 38, r, 22, INK, 800, mono=True) + t(104, y + 66, yr, 15, SOFT) + t(104, y + 90, note, 14, col, 600)
    o += t(84, 556, "Both say: TLS 1.3", 15, SOFT, 600)
    changes = [("OLD VERSIONS SHUT OUT", "TLS 1.0 (1999) and 1.1 (2006)", "can no longer be negotiated", RED),
               ("KEYS STAY FRESH", "no reusing a key share; change keys", "before they're used too much", AMBER),
               ("TIDIER RULES", "corrected limits, a general error,", "clearer closing, more privacy", CYAN),
               ("ROOM FOR NEW LOCKS", "wording fits KEM-based key exchange,", "the door ML-KEM walks through", GREEN)]
    for i, (h, l1, l2, col) in enumerate(changes):
        x, y = 384 + (i % 2) * 388, 196 + (i // 2) * 206
        o += card(x, y, 368, 194, stroke=col)
        o += t(x + 24, y + 34, h, 13, col, 700, ls=2.5) + t(x + 24, y + 86, l1, 17, INK, 600) + t(x + 24, y + 114, l2, 17, INK, 600)
    write(slug, banner_alt, b, o)


# ---------- antivirus story ----------
def antivirus():
    slug = "my-antivirus-answered-for-github"
    b = backdrop([(860, 330, 230, RED, .2), (300, 560, 170, TEAL, .2), (1120, 90, 130, VIOLET, .2)])
    b += kicker("A MEASUREMENT STORY") + big(["My antivirus", "answered for GitHub"], "My test said GitHub was quantum-ready. It wasn't GitHub talking.")
    # machine -> shield (in the middle) -> server
    b += f'<rect x="600" y="300" width="140" height="92" rx="10" fill="#0f172a" stroke="{CYAN}" stroke-width="3"/>'
    b += f'<rect x="580" y="392" width="180" height="12" rx="6" fill="{CYAN}" fill-opacity=".7"/>' + t(670, 352, "my test", 15, CYAN, 700, "middle", mono=True)
    b += (f'<g filter="url(#glow)"><path d="M850 270 L910 292 V350 C910 392 882 418 850 432 C818 418 790 392 790 350 V292 Z" '
          f'fill="{AMBER}" fill-opacity=".2" stroke="{AMBER}" stroke-width="4"/></g>' + t(850, 362, "?", 40, AMBER, 900, "middle"))
    b += f'<rect x="980" y="270" width="140" height="170" rx="12" fill="#0f172a" stroke="{GREEN}" stroke-width="3"/>'
    for k in range(3):
        b += f'<rect x="1000" y="{292 + k * 46}" width="100" height="30" rx="6" fill="{GREEN}" fill-opacity=".2"/>'
    b += t(1050, 466, "GitHub", 16, GREEN, 700, "middle")
    b += flowline("M744 346 C760 346 770 346 786 346", CYAN, 4, glow=False)
    b += flowline("M914 346 C940 346 952 346 976 346", RED, 3, dash="6 8", glow=False)
    b += pill(620, 430, "X25519MLKEM768 ✓", GREEN, w=170) + t(705, 490, "what my test saw", 14, SOFT, 400, "middle")
    b += pill(960, 486, "hidden leg", RED, w=130)
    b += t(850, 560, "two connections, and I could only see the first", 16, SOFT, 400, "middle")
    banner_alt = ("A machine running my test connects to an amber shield with a question mark, the antivirus in the middle, "
                  "which opens its own hidden connection to GitHub's servers. My test saw X25519MLKEM768; the leg to "
                  "GitHub was hidden.")

    o = backdrop([(300, 380, 190, RED, .18), (900, 380, 190, TEAL, .2), (1100, 80, 140, VIOLET, .2)])
    o += (f'<text x="60" y="76" fill="{TEAL}" font-size="17" font-weight="700" letter-spacing="3.5">ONE MACHINE, TWO ANSWERS · 4 DEC 2026</text>'
          f'<text x="60" y="126" fill="{INK}" font-size="44" font-weight="800">Two connections, one hidden</text>'
          f'<text x="60" y="162" fill="{SOFT}" font-size="20">On Windows my test stopped at the antivirus. From Linux, GitHub turned the hybrid down.</text>')
    for row, (h, col, y) in enumerate([("WINDOWS · THROUGH THE ANTIVIRUS", AMBER, 196), ("LINUX · DIRECT", GREEN, 410)]):
        o += card(60, y, 1080, 186, stroke=col)
        o += t(84, y + 32, h, 13, col, 700, ls=2.5)
    # windows row
    def box(x, y, w, lab, sub, col):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="76" rx="12" fill="{col}" fill-opacity=".14" stroke="{col}"/>'
                + t(x + w / 2, y + 32, lab, 17, INK, 800, "middle") + t(x + w / 2, y + 56, sub, 13, SOFT, 400, "middle"))
    o += box(84, 252, 200, "local program", "Go, Windows roots", CYAN)
    o += box(470, 252, 220, "antivirus", "own root certificate", AMBER)
    o += box(876, 252, 220, "github.com", "real server", GREEN)
    o += flowline("M288 290 C360 290 400 290 466 290", CYAN, 3, glow=False) + t(377, 278, "X25519MLKEM768", 13, GREEN, 700, "middle", mono=True)
    o += t(377, 318, "issuer: antivirus", 12, SOFT, 400, "middle")
    o += flowline("M694 290 C760 290 800 290 872 290", RED, 3, dash="6 8", glow=False) + t(783, 278, "? unseen", 13, RED, 700, "middle", mono=True)
    o += t(84, 360, "OpenSSL (own roots): \"unable to verify the first certificate\". Go (Windows roots): no complaint.", 14, SOFT)
    # linux row
    o += box(84, 466, 200, "openssl 3.5", "Linux under WSL", CYAN)
    o += box(876, 466, 220, "github.com", "issuer: Sectigo", GREEN)
    o += flowline("M288 504 C500 504 660 504 872 504", GREEN, 3, glow=False)
    o += t(580, 490, "only X25519MLKEM768 offered → handshake failure", 14, RED, 700, "middle", mono=True)
    o += t(580, 526, "X25519 also offered → X25519", 14, INK, 600, "middle", mono=True)
    o += t(84, 574, "Google and Cloudflare accepted X25519MLKEM768 directly. GitHub, on this date, did not.", 14, SOFT)
    write(slug, banner_alt, b, o)


# ---------- crypto cheat sheet ----------
def cheatsheet():
    slug = "crypto-words-cheat-sheet"
    b = backdrop([(880, 330, 230, VIOLET, .2), (300, 560, 170, TEAL, .2), (1120, 90, 130, CYAN, .18)])
    b += kicker("A REFRESHER") + big(["My cryptography", "cheat sheet"], "One sheet for the names in my TLS and quantum posts.")
    # three fanned index cards with real names on them
    cards = [(-6, 610, 250, AMBER, ["AES-128-GCM", "SHA-384", "HKDF"]),
             (0, 802, 222, TEAL, ["X25519", "ECDSA P-256", "Ed25519"]),
             (6, 994, 250, VIOLET, ["ML-KEM", "ML-DSA", "SLH-DSA"])]
    for rot, x, y, col, words in cards:
        cx, cy = x + 85, y + 120
        b += f'<g transform="rotate({rot} {cx} {cy})">'
        b += card(x, y, 170, 240, stroke=col)
        b += f'<rect x="{x}" y="{y}" width="170" height="10" rx="5" fill="{col}" fill-opacity=".8"/>'
        for i, w in enumerate(words):
            b += t(x + 85, y + 76 + i * 56, w, 17, INK, 700, "middle", mono=True)
        b += '</g>'
    banner_alt = ("Three fanned index cards with the names I kept looking up: AES-128-GCM, SHA-384 and HKDF; X25519, "
                  "ECDSA P-256 and Ed25519; ML-KEM, ML-DSA and SLH-DSA.")

    o = backdrop([(300, 380, 190, TEAL, .2), (900, 380, 190, VIOLET, .18), (1100, 80, 140, CYAN, .2)])
    o += (f'<text x="60" y="76" fill="{TEAL}" font-size="17" font-weight="700" letter-spacing="3.5">CHEAT SHEET</text>'
          f'<text x="60" y="126" fill="{INK}" font-size="44" font-weight="800">The tabs I kept open, on one page</text>'
          f'<text x="60" y="162" fill="{SOFT}" font-size="20">One line per word; the full tables are in the post.</text>')
    # A: three jobs
    o += card(60, 192, 340, 210) + t(84, 222, "THE THREE JOBS", 13, TEAL, 700, ls=2.5)
    for i, (job, ex, col) in enumerate([("agree a key", "X25519 · ML-KEM", CYAN), ("prove who's talking", "ECDSA · ML-DSA", VIOLET),
                                        ("encrypt the data", "AES · ChaCha20", GREEN), ("hashes throughout", "SHA-256 · HMAC", AMBER)]):
        y = 256 + i * 38
        o += f'<circle cx="92" cy="{y - 5}" r="6" fill="{col}"/>' + t(108, y, job, 16, INK, 700) + t(380, y, ex, 13, SOFT, 400, "end", mono=True)
    # B: AES modes
    o += card(420, 192, 340, 210) + t(444, 222, "AES MODES", 13, TEAL, 700, ls=2.5)
    for i, (m, what, col) in enumerate([("ECB", "repeats patterns", RED), ("CBC", "chains blocks", SOFT),
                                        ("CTR", "encrypts a counter", SOFT), ("GCM", "counter + tag", GREEN)]):
        y = 256 + i * 30
        o += t(444, y, m, 16, col, 800, mono=True) + t(500, y, what, 15, INK, 500)
    o += t(444, 384, "never reuse an IV with one key", 14, AMBER, 700)
    # C: reading a suite
    o += card(780, 192, 360, 210) + t(804, 222, "READING A TLS 1.3 SUITE", 13, TEAL, 700, ls=2.5)
    parts = [("TLS_", SOFT, "protocol"), ("AES_128_", CYAN, "cipher, key"), ("GCM_", GREEN, "mode"), ("SHA256", AMBER, "hash, HKDF")]
    x = 804
    for s, col, lab in parts:
        w = len(s) * 12.6
        o += t(x, 280, s, 21, col, 800, mono=True)
        o += f'<line x1="{x + 2}" y1="292" x2="{x + w - 8}" y2="292" stroke="{col}" stroke-width="3"/>'
        o += t(x + (w - 6) / 2, 318 + (0 if lab != "mode" else 24), lab, 13, col, 600, "middle")
        x += w
    o += t(804, 384, "key exchange and signature: agreed separately", 13, SOFT)
    # D: hash sizes
    o += card(60, 422, 520, 178) + t(84, 452, "HASH OUTPUT SIZES (BITS)", 13, TEAL, 700, ls=2.5)
    for i, (h, bits) in enumerate([("SHA-256", 256), ("SHA-384", 384), ("SHA-512", 512)]):
        y = 478 + i * 38
        o += t(84, y + 17, h, 15, INK, 700, mono=True)
        o += f'<rect x="180" y="{y}" width="{bits * 0.62:.0f}" height="22" rx="4" fill="{AMBER}" fill-opacity=".75"/>'
        o += t(180 + bits * 0.62 + 10, y + 17, str(bits), 14, SOFT, 600)
    # E: new locks
    o += card(600, 422, 540, 178) + t(624, 452, "THE NEW LOCKS", 13, TEAL, 700, ls=2.5)
    for i, (n, fips, job, col) in enumerate([("ML-KEM", "FIPS 203", "agree a key", CYAN), ("ML-DSA", "FIPS 204", "sign", VIOLET),
                                             ("SLH-DSA", "FIPS 205", "sign, hash-based backup", GREEN)]):
        y = 494 + i * 38
        o += t(624, y, n, 18, col, 800, mono=True) + t(744, y, fips, 14, SOFT, 600, mono=True) + t(844, y, job, 16, INK, 600)
    write(slug, banner_alt, b, o)


# ---------- every packet of one HTTPS request ----------
def packets():
    slug = "every-packet-of-one-https-request"
    b = backdrop([(880, 360, 240, CYAN, .2), (300, 560, 170, VIOLET, .2), (1120, 90, 130, AMBER, .16)])
    b += kicker("ONE REQUEST, EVERY LAYER") + big(["Every packet for", "my HTTPS request"], "32 packets and 167 ms, from DNS to goodbye.")
    # the packet as nested envelopes: Ethernet > IPv4 > TCP > TLS > HTTP
    layers = [("ETHERNET", SOFT, "Hyper-V virtual NIC"), ("IPv4", CYAN, "to 140.82.113.4"), ("TCP", VIOLET, "port 443"),
              ("TLS 1.3", GREEN, "AES-128-GCM"), ("HTTP/2", AMBER, "")]
    x, y, w, h = 640, 196, 500, 380
    for i, (name, col, note) in enumerate(layers):
        glow = ' filter="url(#glow)"' if i == 4 else ""
        b += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{col}" fill-opacity=".07" stroke="{col}" '
              f'stroke-width="2.5"{glow}/>')
        if i < 4:
            b += t(x + 18, y + 30, name, 15, col, 800, ls=2) + t(x + w - 18, y + 30, note, 14, SOFT, 500, "end")
        x, y, w, h = x + 26, y + 46, w - 52, h - 66
    b += t(x - 26 + (w + 52) / 2, y - 46 + 52, "HEAD /  →  200 OK", 22, AMBER, 800, "middle", mono=True)
    for i, lab in enumerate(["DNS", "TCP", "TLS", "HTTP/2", "close"]):
        b += pill(60 + i * 104, 300, lab, [AMBER, VIOLET, GREEN, AMBER, RED][i], w=92)
    banner_alt = ("A packet drawn as nested envelopes: Ethernet on a Hyper-V virtual network card, inside it IPv4 to "
                  "140.82.113.4, then TCP to port 443, then TLS 1.3 with AES-128-GCM, and at the centre the HTTP/2 "
                  "request HEAD / and its answer, 200 OK. Five steps: DNS, TCP, TLS, HTTP/2, close.")

    o = backdrop([(300, 380, 190, CYAN, .18), (900, 380, 190, VIOLET, .18), (1100, 80, 140, AMBER, .16)])
    o += (f'<text x="60" y="76" fill="{TEAL}" font-size="17" font-weight="700" letter-spacing="3.5">GITHUB.COM · 5 DEC 2026 · FROM WSL</text>'
          f'<text x="60" y="126" fill="{INK}" font-size="44" font-weight="800">One request, 32 packets, 167 ms</text>'
          f'<text x="60" y="162" fill="{SOFT}" font-size="20">curl -I https://github.com/, captured on lo and eth0, decrypted with a key log.</text>')
    o += card(60, 192, 1080, 410)
    x0, x1, ms_max = 290, 1110, 170
    px = lambda ms: x0 + (x1 - x0) * ms / ms_max
    lanes = [("HTTP/2 · DNS", AMBER), ("TLS", GREEN), ("TRANSPORT", VIOLET), ("INTERNET", CYAN), ("LINK", SOFT)]
    for i, (name, col) in enumerate(lanes):
        y = 214 + i * 64
        o += t(110, y + 28, name, 13, col, 700, ls=2.5)
        o += f'<line x1="{x0}" y1="{y + 22}" x2="{x1}" y2="{y + 22}" stroke="{col}" stroke-opacity=".18" stroke-width="1"/>'
    bars = [(0, 0, 31, "DNS: A + AAAA", AMBER, False), (0, 105, 131, "HEAD / → 200", AMBER, False),
            (1, 72, 105, "handshake + certs", GREEN, False), (1, 132, 167, "close_notify ×2", GREEN, False),
            (2, 31, 64, "SYN, SYN-ACK, ACK", VIOLET, False), (2, 132, 167, "FIN ×2, RST ×2", VIOLET, False), (2, 0, 31, "UDP :53", VIOLET, True),
            (3, 0, 31, "IPv4, loopback", CYAN, True), (3, 31, 167, "IPv4: my machine ⇄ 140.82.113.4", CYAN, False),
            (4, 0, 31, "lo", SOFT, True), (4, 31, 167, "Ethernet on WSL's virtual network card", SOFT, False)]
    for lane, a, z, lab, col, dashed in bars:
        y = 214 + lane * 64 + 5
        dash = ' stroke-dasharray="5 5"' if dashed else ""
        o += (f'<rect x="{px(a):.1f}" y="{y}" width="{px(z) - px(a):.1f}" height="34" rx="9" fill="{col}" '
              f'fill-opacity=".2" stroke="{col}"{dash}/>')
        o += t((px(a) + px(z)) / 2, y + 23, lab, 13, INK, 700, "middle")
    o += t((px(31) + px(64)) / 2, 214 + 2 * 64 + 58, "1 round trip: 33 ms", 12, VIOLET, 600, "middle")
    for ms in (0, 31, 64, 105, 131, 167):
        o += f'<line x1="{px(ms):.1f}" y1="534" x2="{px(ms):.1f}" y2="544" stroke="{SOFT}" stroke-width="1.5"/>'
        o += t(px(ms), 562, f"{ms}", 13, SOFT, 600, "middle", mono=True)
    o += f'<line x1="{x0}" y1="534" x2="{x1}" y2="534" stroke="{SOFT}" stroke-opacity=".5"/>' + t(x1, 586, "ms", 13, SOFT, 600, "end")
    # TCP/IP has four layers; TLS and HTTP/2 are both its application layer, so one bracket spans the top two rows
    o += (f'<path d="M98 222 H88 V320 H98" fill="none" stroke="{AMBER}" stroke-width="2"/>'
          f'<text transform="translate(80 271) rotate(-90)" text-anchor="middle" fill="{AMBER}" font-size="12" '
          f'font-weight="800" letter-spacing="2">APPLICATION</text>')
    o += t(84, 586, "TCP/IP layers; TLS is part of the application layer", 13, SOFT, 500)
    write(slug, banner_alt, b, o)


# ---------- reading the wire with tshark (quick start) ----------
def terminal(x, y, w, h, lines):
    """A terminal window; lines = [(text, colour)], commands in TEAL start with '$'."""
    o = card(x, y, w, h, rx=14)
    for i, c in enumerate([RED, AMBER, GREEN]):
        o += f'<circle cx="{x + 22 + i * 20}" cy="{y + 20}" r="6" fill="{c}" fill-opacity=".85"/>'
    for i, (s, col) in enumerate(lines):
        o += t(x + 22, y + 58 + i * 27, s, 15, col, 700 if s.startswith("$") else 500, mono=True)
    return o


def tshark():
    slug = "reading-the-wire-with-tshark"
    b = backdrop([(880, 360, 240, TEAL, .2), (300, 560, 170, VIOLET, .2), (1120, 90, 130, CYAN, .16)])
    b += kicker("A QUICK START") + big(["Reading the wire", "with tshark"], "Nine recipes, run for real, in a repo you can clone.")
    b += terminal(600, 226, 560, 306, [
        ("$ tshark -D", TEAL), ("1. eth0   2. any   3. lo (Loopback)", SOFT),
        ("$ tshark -r https.pcapng -Y dns", TEAL), ("DNS  Standard query A example.com", SOFT),
        ("DNS  ... response A 172.66.147.243", SOFT),
        ("$ tshark -r https.pcapng -T fields \\", TEAL), ("    -e tls.handshake.extensions_server_name", TEAL),
        ("example.com", AMBER), ("$ █", TEAL)])
    for i, (lab, col) in enumerate([("-f capture", VIOLET), ("-Y display", CYAN), ("-T fields", AMBER), ("-z stats", GREEN)]):
        b += pill(60 + (i % 2) * 150, 330 + (i // 2) * 40, lab, col, w=136)
    banner_alt = ("A terminal window running tshark: listing the interfaces eth0, any and lo; reading a capture with the "
                  "display filter dns, which shows the lookup of example.com; and printing the name each TLS connection "
                  "asked for, example.com. Beside it, four flags: -f capture, -Y display, -T fields, -z stats.")

    o = backdrop([(300, 380, 190, TEAL, .18), (900, 380, 190, VIOLET, .18), (1100, 80, 140, CYAN, .16)])
    o += (f'<text x="60" y="76" fill="{TEAL}" font-size="17" font-weight="700" letter-spacing="3.5">TSHARK · NINE RECIPES</text>'
          f'<text x="60" y="126" fill="{INK}" font-size="44" font-weight="800">Capture once, read many times</text>'
          f'<text x="60" y="162" fill="{SOFT}" font-size="20">Capturing needs root; every step after that only reads the file.</text>')
    o += card(60, 192, 1080, 410)

    def box(x, y, w, h, title, col, flags, ex):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".8"/>'
                + t(x + 16, y + 26, title, 13, col, 800, ls=2) + t(x + 16, y + 54, flags, 15, INK, 700, mono=True)
                + t(x + 16, y + 78, ex, 13, SOFT, 500))

    o += box(84, 214, 236, 96, "1 · FIND", TEAL, "-D", "which interface: eth0, lo")
    o += box(364, 214, 330, 96, "2 · CAPTURE (root)", VIOLET, "-f  -i  -a  -w", "record DNS + HTTPS to a file")
    o += flowline("M322 262 H360", TEAL, 2.5, glow=False) + flowline("M696 262 H736", VIOLET, 2.5, glow=False)
    # the file
    o += (f'<path d="M742 222 h112 l26 26 v62 h-138 z" fill="{AMBER}" fill-opacity=".14" stroke="{AMBER}" stroke-width="2"/>'
          f'<path d="M854 222 v26 h26" fill="none" stroke="{AMBER}" stroke-width="2"/>')
    o += t(811, 278, "https.pcapng", 14, INK, 700, "middle", mono=True) + t(811, 300, "28 packets", 12, SOFT, 600, "middle")
    o += t(912, 254, "in /tmp,", 14, SOFT, 600) + t(912, 276, "never in git", 14, SOFT, 600)
    steps = [("3 · READ", CYAN, "-r  -n  -V", "every packet"), ("4 · FILTER", CYAN, "-Y", "only what you ask"),
             ("5 · EXTRACT", AMBER, "-T fields -e", "columns, CSV"), ("6 · SUMMARISE", GREEN, "-z", "conversations"),
             ("7 · DECRYPT", RED, "-o tls.keylog…", "your own HTTPS")]
    for i, (title, col, flags, ex) in enumerate(steps):
        x = 84 + i * 210
        o += flowline(f"M811 312 C811 360 {x + 98} 350 {x + 98} 396", AMBER, 2, glow=False)
        o += box(x, 400, 196, 96, title, col, flags, ex)
    o += pill(84, 534, "-f  capture filter: what is recorded · libpcap · port 53", VIOLET, w=500)
    o += pill(604, 534, "-Y  display filter: what is shown · field names · dns", CYAN, w=516)
    o += t(84, 586, "with several -i, put -f before them", 13, SOFT, 500)
    write(slug, banner_alt, b, o)


if __name__ == "__main__":
    which = {"rfc": rfc, "antivirus": antivirus, "cheatsheet": cheatsheet, "packets": packets, "tshark": tshark}
    for name in (sys.argv[2:] or which):
        which[name]()
