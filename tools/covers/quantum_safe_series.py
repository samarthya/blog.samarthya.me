"""Body diagrams (overview.svg) for the "Getting ready for quantum computers" series.

Same smooth technical look as the Cloudflare series (it reuses those helpers). The banners (feature.png) are concept
illustrations from tools/covers/quantum_safe_banners.py, so this script never writes feature.png.

Run from the repo root:  python tools/covers/quantum_safe_series.py [preview-dir]
"""
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from cloudflare_series import (ROOT, AMBER, CYAN, VIOLET, GREEN, RED, INK, SOFT, DIM, FONT,  # noqa: E402
                               esc, defs, backdrop, card, t, pill, flowline, dot)

TEAL = "#2dd4bf"
PREVIEW = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None


def heading(part, title, sub):
    return (f'<text x="60" y="76" fill="{TEAL}" font-size="17" font-weight="700" letter-spacing="3.5">GETTING READY FOR QUANTUM · {part}</text>'
            f'<text x="60" y="126" fill="{INK}" font-size="44" font-weight="800">{esc(title)}</text>'
            f'<text x="60" y="162" fill="{SOFT}" font-size="20">{esc(sub)}</text>')


def write(slug, alt, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630" font-family="{FONT}">'
           f'<title>{esc(alt)}</title>{defs()}{body}</svg>\n')
    path = ROOT / "content" / "posts" / slug / "overview.svg"
    path.write_text(svg, encoding="utf-8")
    print("wrote", path)
    if PREVIEW:   # feature.png is the concept banner; previews go elsewhere
        PREVIEW.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-I", str(ROOT / "tools/titles/svg_to_png.py"), str(path),
                        str(PREVIEW / f"{slug}.png")], check=True)


def alt_of(slug):
    """The alt text in the post body is the source of truth; reuse it as the SVG <title>."""
    text = (ROOT / "content" / "posts" / slug / "index.md").read_text(encoding="utf-8")
    start = text.index("![") + 2
    return text[start:text.index("](overview.svg", start)]


def row(x, y, w, label, note, colour, mono=True):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="9" fill="#ffffff" fill-opacity=".045"/>'
            + dot(x + 18, y + 17, colour, 4) + t(x + 34, y + 23, label, 15, INK, 700, mono=mono)
            + t(x + w - 14, y + 23, note, 13, SOFT, 400, "end"))


# ---------- 0. primer ----------
def part0():
    slug = "quantum-safe-0-locks-i-use-every-day"
    b = backdrop([(300, 380, 190, TEAL, .2), (900, 380, 190, VIOLET, .18), (1100, 80, 140, CYAN, .2)])
    b += heading(0, "Three jobs, four families", "What the names behind the browser padlock actually do.")
    cards = [("AGREE A KEY", "X25519 · ECDH", "Diffie-Hellman · RSA", "mixing paint in public", TEAL, "public-key"),
             ("SIGN", "ECDSA · EdDSA", "RSA", "a wax seal only you make", VIOLET, "public-key"),
             ("ENCRYPT THE DATA", "AES", "", "a house key cut twice", CYAN, "shared-key"),
             ("FINGERPRINT", "SHA-256", "HMAC", "a fingerprint of the file", AMBER, "shared-key")]
    for i, (h, a1, a2, pic, col, fam) in enumerate(cards):
        x = 60 + i * 272
        b += card(x, 196, 252, 220, stroke=col)
        b += t(x + 24, 228, h, 13, col, 700, ls=2.5)
        b += t(x + 24, 270, a1, 18, INK, 800, mono=True) + t(x + 24, 298, a2, 15, SOFT, 400, mono=True)
        b += t(x + 24, 350, pic, 15, SOFT)
        b += pill(x + 24, 370, fam, col if fam == "public-key" else DIM, w=110)
    b += card(60, 440, 1080, 158)
    b += t(84, 472, "OPENING ONE WEBSITE (TLS 1.3)", 13, TEAL, 700, ls=2.5)
    steps = [("1", "Agree a key", "X25519", TEAL), ("2", "Check the signature", "ECDSA or RSA", VIOLET),
             ("3", "Encrypt the page", "AES", CYAN)]
    for i, (n, h, a, col) in enumerate(steps):
        x = 84 + i * 300
        b += f'<circle cx="{x + 20}" cy="512" r="18" fill="none" stroke="{col}" stroke-width="2"/>' + t(x + 20, 518, n, 16, col, 800, "middle")
        b += t(x + 50, 510, h, 17, INK, 800) + t(x + 50, 534, a, 14, SOFT, 400, mono=True)
        if i < 2:
            b += flowline(f"M{x + 240} 512 C{x + 256} 506 {x + 266} 506 {x + 282} 512", col, 2)
    b += t(84, 578, "Hashes run throughout, so nothing can change unnoticed.", 15, AMBER)
    write(slug, alt_of(slug), b)


# ---------- 1. what breaks ----------
def part1():
    slug = "quantum-safe-1-why-i-started-worrying"
    b = backdrop([(300, 380, 190, RED, .22), (880, 380, 190, GREEN, .18), (1100, 80, 140, TEAL, .2)])
    b += heading(1, "The lock, and what breaks it", "Public-key crypto falls to Shor's algorithm. Symmetric crypto stays.")
    b += card(60, 196, 520, 250, stroke=RED)
    b += t(84, 228, "BREAKS · SHOR'S ALGORITHM", 13, RED, 700, ls=2.5)
    for i, (a, n) in enumerate([("RSA", "key exchange, signatures"), ("ECDSA · EdDSA", "signatures"),
                                ("ECDH · X25519", "key exchange"), ("Diffie-Hellman", "key exchange")]):
        b += row(84, 244 + i * 46, 472, a, n, RED)
    b += card(620, 196, 520, 250, stroke=GREEN)
    b += t(644, 228, "STAYS · NIST EXPECTS NO TRANSITION", 13, GREEN, 700, ls=2.5)
    for i, (a, n) in enumerate([("AES-128/256", "encryption"), ("SHA-2 · SHA-3", "hashing"),
                                ("HMAC", "message authentication"), ("DRBG", "random bit generation")]):
        b += row(644, 244 + i * 46, 472, a, n, GREEN)
    b += card(60, 466, 1080, 132)
    b += t(84, 496, "REPLACEMENTS", 13, TEAL, 700, ls=2.5)
    x = 84
    for lab, col in [("ML-KEM · FIPS 203", TEAL), ("ML-DSA · FIPS 204", TEAL), ("SLH-DSA · FIPS 205", TEAL),
                     ("HQC · backup KEM", VIOLET), ("FN-DSA · to come", VIOLET)]:
        w = int(len(lab) * 8.4 + 30)
        b += pill(x, 510, lab, col, w=w)
        x += w + 12
    b += t(84, 576, "NIST IR 8547:", 15, SOFT, 700)
    b += pill(200, 558, "deprecated after 2030", AMBER, w=190) + pill(402, 558, "disallowed after 2035", RED, w=190)
    b += t(610, 576, "Harvest now, decrypt later: key exchange is urgent today.", 15, SOFT)
    write(slug, alt_of(slug), b)


# ---------- 2. the new locks, run ----------
def part2():
    slug = "quantum-safe-2-holding-the-new-locks"
    b = backdrop([(300, 380, 190, TEAL, .2), (880, 380, 190, VIOLET, .18), (1100, 80, 140, CYAN, .2)])
    b += heading(2, "The new locks, measured", "ML-KEM in Go, all three signers in OpenSSL 3.5, and where they already run.")
    # Go terminal
    b += card(60, 196, 480, 250, fill="#05080f")
    b += ''.join(f'<circle cx="{84 + k * 20}" cy="220" r="6" fill="{c}"/>' for k, c in enumerate(["#f87171", "#fbbf24", "#4ade80"]))
    b += t(150, 225, "crypto/mlkem · Go 1.27", 13, SOFT, 700, mono=True)
    b += t(84, 262, "$ go run .", 15, GREEN, 700, mono=True)
    for k, (line, col) in enumerate([("public key:    1184 bytes", INK), ("ciphertext:    1088 bytes", INK),
                                     ("shared secret: 32 bytes", INK), ("same secret:   true", GREEN)]):
        b += t(84, 294 + k * 28, line, 15, col, 400, mono=True).replace("<text ", '<text xml:space="preserve" ', 1)
    b += t(84, 422, "Alice publishes a key, Bob seals a secret, Alice opens it.", 13, SOFT)
    # OpenSSL sizes
    b += card(580, 196, 560, 250, stroke=TEAL)
    b += t(604, 228, "SIGN ONE FILE · OPENSSL 3.5.9", 13, TEAL, 700, ls=2.5)
    b += t(760, 256, "public key", 12, SOFT, 400) + t(940, 256, "signature", 12, SOFT, 400)
    for i, (alg, pk, sig, col) in enumerate([("Ed25519", 44, 64, RED), ("ML-DSA-65", 1974, 3309, CYAN),
                                             ("SLH-DSA-128s", 50, 7856, VIOLET)]):
        y = 270 + i * 50
        wp, ws = max(4, pk / 7856 * 110), max(4, sig / 7856 * 110)
        b += t(604, y + 22, alg, 15, INK, 700, mono=True)
        b += f'<rect x="760" y="{y + 9}" width="{wp:.0f}" height="16" rx="5" fill="{col}" fill-opacity=".8"/>'
        b += t(760 + wp + 8, y + 22, f"{pk:,} B", 12, SOFT, 400, mono=True)
        b += f'<rect x="940" y="{y + 9}" width="{ws:.0f}" height="16" rx="5" fill="{col}" fill-opacity=".8"/>'
        b += t(940 + ws + 8, y + 22, f"{sig:,} B", 12, SOFT, 400, mono=True)
    b += t(604, 432, "All three: Signature Verified Successfully", 13, GREEN, 600)
    # where they run
    b += card(60, 466, 1080, 132)
    b += t(84, 496, "ALREADY RUNNING IN", 13, TEAL, 700, ls=2.5)
    x = 84
    for lab, col in [("Go TLS · X25519MLKEM768", TEAL), ("OpenSSL 3.5", TEAL), ("pyca/cryptography 48+", CYAN),
                     ("mlkem-native", GREEN), ("liboqs · experiments", AMBER)]:
        w = int(len(lab) * 8.4 + 30)
        b += pill(x, 510, lab, col, w=w)
        x += w + 12
    b += t(84, 576, "Cloudflare, late 2025: most human-initiated traffic already uses post-quantum key agreement.", 15, SOFT)
    write(slug, alt_of(slug), b)


# ---------- 3. PQCA ----------
def part3():
    slug = "quantum-safe-3-who-is-the-pqca"
    b = backdrop([(600, 300, 200, TEAL, .2), (200, 560, 160, VIOLET, .22), (1080, 540, 160, CYAN, .18)])
    b += heading(3, "Who's already working on it?", "Linux Foundation, since 6 February 2024. It writes the code, not the standards.")
    projects = [("Open Quantum Safe", "liboqs: try every", "candidate algorithm", CYAN),
                ("PQ Code Package", "formally verified", "ML-KEM and ML-DSA", GREEN),
                ("CBOMkit", "find the crypto you use", "donated by IBM", TEAL),
                ("Longfellow", "zero-knowledge proofs", "for identity", DIM)]
    for i, (name, l1, l2, col) in enumerate(projects):
        x = 60 + i * 272
        b += card(x, 200, 252, 150, stroke=col)
        b += dot(x + 26, 230, col, 5) + t(x + 42, 236, name, 18, INK, 800)
        b += t(x + 24, 280, l1, 15, SOFT) + t(x + 24, 304, l2, 15, SOFT)
        if name == "Longfellow":
            b += t(x + 24, 332, "not part of the migration", 12, DIM)
    b += card(60, 380, 1080, 216)
    b += t(84, 412, "WHAT IT RECOMMENDS (2 DECEMBER 2026)", 13, TEAL, 700, ls=2.5)
    steps = [("1", "Inventory", "algorithms, key sizes,", "libraries, protocols"),
             ("2", "Abstract", "a swap is configuration,", "not a rewrite"),
             ("3", "Go hybrid", "classical + post-quantum,", "safe if either holds"),
             ("4", "Test alternatives", "different maths: FrodoKEM,", "HQC, SLH-DSA")]
    for i, (n, h, l1, l2) in enumerate(steps):
        x = 84 + i * 264
        b += f'<circle cx="{x + 22}" cy="{460}" r="20" fill="none" stroke="{TEAL}" stroke-width="2"/>'
        b += t(x + 22, 466, n, 17, TEAL, 800, "middle") + t(x + 54, 467, h, 19, INK, 800)
        b += t(x, 512, l1, 14, SOFT) + t(x, 534, l2, 14, SOFT)
        if i < 3:
            b += flowline(f"M{x + 214} 460 C{x + 228} 454 {x + 236} 454 {x + 250} 460", TEAL, 2)
    b += t(84, 576, "Falcon (FN-DSA) is also a structured lattice, so it does not count as diversification.", 14, AMBER)
    write(slug, alt_of(slug), b)


# ---------- 4. CBOM ----------
def part4():
    slug = "quantum-safe-4-where-is-my-crypto"
    b = backdrop([(300, 400, 190, CYAN, .18), (900, 380, 200, TEAL, .22), (1100, 80, 120, VIOLET, .2)])
    b += heading(4, "Where is my crypto?", "Several sources, one CycloneDX 1.6 file of cryptographic assets.")
    sources = [("SOURCE CODE", "API calls, file and line", "sonar-cryptography", CYAN),
               ("FILES · IMAGES", "certs, keys, openssl.cnf", "cbomkit-theia", VIOLET),
               ("DEPENDENCIES", "which crypto libraries", "an SBOM", AMBER),
               ("NETWORK", "protocols, cipher suites", "a TLS scanner", GREEN)]
    for i, (h, l1, tool, col) in enumerate(sources):
        y = 196 + i * 102
        b += card(60, y, 380, 88, stroke=col)
        b += t(84, y + 30, h, 13, col, 700, ls=2.5) + t(84, y + 56, l1, 16, INK, 600)
        b += t(84, y + 77, tool, 13, SOFT, 400, mono=True)
        b += flowline(f"M442 {y + 44} C520 {y + 44} 540 {395 + (i - 1.5) * 30} 600 {395 + (i - 1.5) * 30}", col, 2.5)
    b += card(600, 196, 540, 394, stroke="url(#edge)")
    b += t(626, 230, "cbom.json", 20, INK, 800, mono=True) + t(1116, 230, "specVersion 1.6", 13, SOFT, 400, "end", mono=True)
    for i, (a, ex, col) in enumerate([("algorithm", "ECDSA-secp256r1-SHA-384", CYAN), ("certificate", "X.509, validity, key", VIOLET),
                                      ("protocol", "TLS versions, cipher suites", GREEN), ("related-crypto-material", "keys, tokens, secrets", AMBER)]):
        y = 252 + i * 44
        b += f'<rect x="626" y="{y}" width="490" height="36" rx="9" fill="#ffffff" fill-opacity=".045"/>'
        b += t(642, y + 24, a, 14, col, 700, mono=True) + t(1100, y + 24, ex, 13, SOFT, 400, "end")
    b += t(626, 452, "DEPENDENCIES", 13, TEAL, 700, ls=2.5)
    chain = [("private key", AMBER, 626, 150), ("ECDSA-P256-SHA-384", CYAN, 806, 190), ("SHA-384", SOFT, 1026, 90)]
    for lab, col, x, w in chain:
        b += f'<rect x="{x}" y="470" width="{w}" height="34" rx="17" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".7"/>'
        b += t(x + w / 2, 492, lab, 13, col, 700, "middle", mono=True)
    b += flowline("M778 487 C790 483 796 483 804 487", INK, 2, glow=False) + flowline("M998 487 C1010 483 1016 483 1024 487", INK, 2, glow=False)
    b += t(626, 540, "Read first: evidence (where), primitive (does", 14, SOFT)
    b += t(626, 562, "quantum matter), dependencies (which key, which algorithm).", 14, SOFT)
    write(slug, alt_of(slug), b)


# ---------- 5. CBOMkit on PyJWT ----------
def part5():
    slug = "quantum-safe-5-what-broke-with-cbomkit"
    b = backdrop([(280, 400, 190, RED, .18), (900, 360, 200, TEAL, .2), (1100, 80, 120, VIOLET, .2)])
    b += heading(5, "What broke, and what it found", "Five problems before the first CBOM, then three surprises.")
    b += card(60, 196, 520, 400)
    b += t(84, 228, "BEFORE THE FIRST CBOM", 13, RED, 700, ls=2.5)
    probs = [("PKIX path building failed", "Windows trust store"), ("401 from GitHub Packages", "build 3 repos"),
             ("Filename too long", "core.longpaths"), ("tests/ not excluded", "run on Linux"),
             ("module CBOM empty", "use cbom.json")]
    for i, (p, fix) in enumerate(probs):
        y = 246 + i * 68
        b += f'<rect x="84" y="{y}" width="472" height="56" rx="10" fill="#ffffff" fill-opacity=".045"/>'
        b += t(102, y + 24, f"{i + 1}. {p}", 15, INK, 700, mono=True)
        b += t(124, y + 45, "fix: " + fix, 13, GREEN, 600)
    b += card(620, 196, 520, 400, stroke=TEAL)
    b += t(644, 228, "PYJWT 2.15.1 · RESULTS", 13, TEAL, 700, ls=2.5)
    b += t(644, 300, "14", 64, INK, 800) + t(726, 270, "algorithms in the docs", 15, SOFT) + t(726, 294, "HS, RS, PS, ES, EdDSA", 13, DIM, 400, mono=True)
    b += t(644, 392, "1", 64, RED, 800) + t(726, 362, "found by the source scan", 15, SOFT) + t(726, 386, "RSA (keys built from JWKs)", 13, DIM, 400, mono=True)
    b += t(644, 456, "34", 40, AMBER, 800) + t(726, 444, "file-scan items: test keys,", 15, SOFT) + t(726, 466, "docs examples, false positives", 15, SOFT)
    b += t(644, 510, "DEFAULT POLICY", 13, TEAL, 700, ls=2.5)
    b += pill(644, 524, "RSA: quantum-vulnerable", RED, w=210)
    b += pill(866, 524, "ECDSA, Ed25519 keys: no verdict", AMBER, w=250)
    b += t(644, 578, "No verdict counts as quantum-safe.", 14, SOFT)
    write(slug, alt_of(slug), b)


# ---------- 6. plan ----------
def part6():
    slug = "quantum-safe-6-how-i-am-getting-ready"
    b = backdrop([(250, 420, 180, TEAL, .2), (640, 420, 180, CYAN, .16), (1040, 420, 180, VIOLET, .2)])
    b += heading(6, "So how am I getting ready?", "Now, next, later, and give back. Open-source tools only.")
    cols = [("NOW · INVENTORY", TEAL, ["cbomkit-action in CI", "cbomkit-theia on images", "OPA policy, keys too", "ground-truth test file"]),
            ("NEXT · HYBRID, ABSTRACT", CYAN, ["X25519MLKEM768 on?", "drop CurvePreferences pins", "algorithm from config", "liboqs: ML-KEM, HQC"]),
            ("LATER · SIGNATURES", VIOLET, ["list long-lived keys", "replacement dates", "ML-DSA when CAs ready", "2030 / 2035"])]
    for i, (h, col, items) in enumerate(cols):
        x = 60 + i * 366
        b += card(x, 192, 346, 236, stroke=col)
        b += t(x + 24, 224, h, 13, col, 700, ls=2.5)
        for j, it in enumerate(items):
            y = 242 + j * 44
            b += f'<rect x="{x + 22}" y="{y}" width="302" height="34" rx="9" fill="#ffffff" fill-opacity=".045"/>'
            b += f'<rect x="{x + 34}" y="{y + 9}" width="16" height="16" rx="4" fill="none" stroke="{col}" stroke-width="2"/>'
            b += t(x + 62, y + 23, it, 15, INK, 600)
    # terminal
    b += card(60, 446, 720, 150, fill="#05080f")
    b += ''.join(f'<circle cx="{84 + k * 20}" cy="470" r="6" fill="{c}"/>' for k, c in enumerate(["#f87171", "#fbbf24", "#4ade80"]))
    b += t(150, 475, "tlscheck · Go 1.27 · from Linux", 13, SOFT, 700, mono=True)
    b += t(84, 506, "$ ./tlscheck www.google.com github.com", 15, GREEN, 700, mono=True)
    for k, (line, col) in enumerate([("www.google.com   TLS 1.3  X25519MLKEM768", INK),
                                     ("github.com       TLS 1.3  X25519  (server side)", AMBER),
                                     ("google, pinned → TLS 1.3  X25519  (hybrid gone)", AMBER)]):
        b += t(84, 534 + k * 24, line, 15, col, 400, mono=True).replace("<text ", '<text xml:space="preserve" ', 1)
    b += card(800, 446, 340, 150, stroke=GREEN)
    b += t(824, 478, "GIVE BACK", 13, GREEN, 700, ls=2.5)
    for j, it in enumerate(["Windows path bug: cbomkit-lib", "key rule for quantum_safe.rego", "empty module CBOM, theia version"]):
        b += dot(834, 504 + j * 30, GREEN, 4) + t(850, 509 + j * 30, it, 14, SOFT)
    write(slug, alt_of(slug), b)


if __name__ == "__main__":
    for fn in (part0, part1, part2, part3, part4, part5, part6):
        fn()
