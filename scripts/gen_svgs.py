"""Generate the Apple Music style SVG set for the GitHub profile README.

Usage:  python3 scripts/gen_svgs.py assets

Plain SVG + SMIL animation, so everything renders inside GitHub <img> tags.
Text that sits on the page itself (headings, album titles, About card) adapts
to light and dark mode through prefers-color-scheme.
"""
import math
import os
import random
import sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

FONT = "-apple-system,'SF Pro Display','SF Pro Text','Helvetica Neue',Helvetica,Arial,sans-serif"
ACCENT = "#FA2D48"
EASE = "0.45 0 0.55 1"
EASE_OUT = "0.2 0.8 0.2 1"
W = 830

DARK = ".t{fill:#F5F5F7}.s{fill:#98989D}.card{fill:#1C1C1E}.sep{fill:#3A3A3C}.sepl{stroke:#3A3A3C}"
LIGHT = ".t{fill:#1D1D1F}.s{fill:#6E6E73}.card{fill:#F2F2F7}.sep{fill:#D2D2D7}.sepl{stroke:#D2D2D7}"


def save(name, body, w, h):
    """Write the SVG. Anything with theme-coloured text is written twice, as
    name-dark.svg and name-light.svg, and the README picks one with GitHub's
    #gh-dark-mode-only / #gh-light-mode-only (follows the viewer's GitHub theme)."""
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}">\n')
    variants = [("", DARK)]
    if 'class="' in body:
        stem = name[:-4]
        variants = [(f"{stem}-dark.svg", DARK), (f"{stem}-light.svg", LIGHT)]
    for fname, css in variants:
        with open(os.path.join(OUT, fname or name), "w") as f:
            f.write(head + f"<style>{css}</style>\n{body}\n</svg>\n")


# ------------------------------------------------------------------ helpers
def grain(fid, opacity=0.10, freq=0.9):
    return (f'<filter id="{fid}" x="0" y="0" width="100%" height="100%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="2" stitchTiles="stitch"/>'
            f'<feColorMatrix type="saturate" values="0"/>'
            f'<feComponentTransfer><feFuncA type="table" tableValues="0 {opacity}"/></feComponentTransfer></filter>')


def drift(dx, dy, dur, begin=0):
    return (f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{dx} {dy};{-dx*0.6:.1f} {dy*0.4:.1f};0 0" keyTimes="0;0.4;0.75;1" '
            f'calcMode="spline" keySplines="{EASE};{EASE};{EASE}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>')


def bob(dx, dy, dur, begin=0):
    return (f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx} {dy};0 0" '
            f'calcMode="spline" keySplines="{EASE};{EASE}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>')


def fade_in(delay, rise=10, dur=1.0):
    total = delay + dur
    k = delay / total
    return (f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1" calcMode="spline" '
            f'keySplines="0 0 1 1;{EASE_OUT}" dur="{total:.2f}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {rise};0 {rise};0 0" '
            f'keyTimes="0;{k:.3f};1" calcMode="spline" keySplines="0 0 1 1;{EASE_OUT}" dur="{total:.2f}s" fill="freeze"/>')


def lg(id_, c1, c2, x2=1, y2=1):
    return (f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')


def label(p, text):
    return f'<text x="8" y="92" font-size="4.6" font-weight="700" letter-spacing="0.9" fill="#fff" opacity="0.85">{esc(text)}</text>'


# ------------------------------------------------------------------ album art (drawn in a 100x100 box)
def art_flightproof(p):
    rotor = lambda x, y, b: (f'<ellipse cx="{x}" cy="{y}" rx="8" ry="2" fill="#fff" opacity="0.8">'
                             f'<animate attributeName="rx" values="8;2.5;8" dur="0.35s" begin="{b}s" repeatCount="indefinite"/></ellipse>')
    chain = ""
    for i, x in enumerate([14, 34, 54, 74]):
        chain += f'<rect x="{x}" y="72" width="12" height="9" rx="2" fill="{"#c9b8ff" if i == 2 else "#fff"}" opacity="{1 if i == 2 else 0.35}"/>'
        if i < 3:
            chain += f'<line x1="{x+12}" y1="76.5" x2="{x+20}" y2="76.5" stroke="#fff" stroke-opacity="0.35" stroke-width="1"/>'
    return (f'<defs>{lg(p+"bg", "#160f3d", "#5b3fd1")}</defs>'
            f'<rect width="100" height="100" fill="url(#{p}bg)"/>'
            f'<circle cx="80" cy="18" r="30" fill="#8f7bff" opacity="0.25"/>'
            f'{chain}'
            f'<g>{bob(0, -3, 3.2)}'
            f'<path d="M36 28 L64 52 M64 28 L36 52" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>'
            f'{rotor(36, 28, 0)}{rotor(64, 28, 0.1)}{rotor(36, 52, 0.2)}{rotor(64, 52, 0.05)}'
            f'<rect x="45" y="35" width="10" height="10" rx="2.5" fill="#fff"/>'
            f'<circle cx="50" cy="40" r="1.6" fill="#5b3fd1"/></g>'
            + label(p, "FLIGHTPROOF"))


def art_sentinel(p):
    rings = "".join(
        f'<circle cx="50" cy="16" r="2" fill="none" stroke="#9fd3ff" stroke-width="0.8">'
        f'<animate attributeName="r" values="2;80" dur="4.5s" begin="{b}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.7;0" dur="4.5s" begin="{b}s" repeatCount="indefinite"/></circle>'
        for b in (0, 1.5, 3))
    return (f'<defs><radialGradient id="{p}bg" cx="0.5" cy="0.1" r="1"><stop offset="0" stop-color="#123a6e"/>'
            f'<stop offset="1" stop-color="#040b18"/></radialGradient>'
            f'<filter id="{p}b"><feGaussianBlur stdDeviation="2.5"/></filter></defs>'
            f'<rect width="100" height="100" fill="url(#{p}bg)"/>'
            f'{rings}'
            f'<g filter="url(#{p}b)" opacity="0.85">'
            f'<path d="M-5 70 C 15 58, 30 78, 50 66 S 85 60, 105 70 L105 105 L-5 105 Z" fill="#2f86e6"/>'
            f'<path d="M-5 80 C 20 72, 40 88, 60 78 S 90 76, 105 82 L105 105 L-5 105 Z" fill="#62b4ff" opacity="0.7"/></g>'
            f'<path d="M10 62 q10 -4 20 0 t20 0 t20 0 t20 0" stroke="#fff" stroke-opacity="0.3" fill="none" stroke-width="0.8"/>'
            f'<circle cx="50" cy="16" r="2.2" fill="#fff"/>'
            + label(p, "SENTINEL-RESPONSE"))


def art_coldmail(p):
    return (f'<defs>{lg(p+"bg", "#ff8a5b", "#ff2d6f")}<filter id="{p}b"><feGaussianBlur stdDeviation="4"/></filter></defs>'
            f'<rect width="100" height="100" fill="url(#{p}bg)"/>'
            f'<circle cx="74" cy="26" r="20" fill="#ffd6a6" opacity="0.55" filter="url(#{p}b)"/>'
            f'<path d="M12 78 C 30 70, 30 52, 46 50" stroke="#fff" stroke-opacity="0.6" stroke-width="1.2" fill="none" stroke-dasharray="2.5 3"/>'
            f'<g>{bob(3, -3, 4)}'
            f'<path d="M44 50 L80 32 L62 66 L58 54 Z" fill="#fff"/>'
            f'<path d="M58 54 L80 32 L54 50 Z" fill="#ffe3ea"/></g>'
            + label(p, "COLD-MAIL"))


def art_crossmission(p):
    orbit = lambda rot: f"M 14 50 A 36 11 {rot} 1 1 86 50 A 36 11 {rot} 1 1 14 50"
    return (f'<defs>{lg(p+"bg", "#03141a", "#0d4a47")}'
            f'<radialGradient id="{p}pl" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="#7fd6ff"/><stop offset="1" stop-color="#0b3b7a"/></radialGradient></defs>'
            f'<rect width="100" height="100" fill="url(#{p}bg)"/>'
            f'<g transform="rotate(-22 50 46)"><ellipse cx="50" cy="46" rx="36" ry="11" fill="none" stroke="#fff" stroke-opacity="0.28" stroke-width="0.7"/></g>'
            f'<g transform="rotate(22 50 46)"><ellipse cx="50" cy="46" rx="36" ry="11" fill="none" stroke="#fff" stroke-opacity="0.28" stroke-width="0.7"/></g>'
            f'<circle cx="50" cy="46" r="9" fill="url(#{p}pl)"/>'
            f'<g transform="rotate(-22 50 46) translate(0 -4)"><circle r="2" fill="#5ff2d0"><animateMotion dur="7s" repeatCount="indefinite" path="{orbit(0)}"/></circle></g>'
            f'<g transform="rotate(22 50 46) translate(0 -4)"><circle r="2" fill="#ffd166"><animateMotion dur="10s" repeatCount="indefinite" path="{orbit(0)}"/></circle></g>'
            f'<polyline points="8,80 18,78 26,81 34,77 42,79 48,66 53,80 62,78 72,80 82,77 92,79" fill="none" stroke="#fff" stroke-opacity="0.75" stroke-width="1.1" stroke-linejoin="round"/>'
            f'<circle cx="48" cy="66" r="1.8" fill="#ff6b6b"><animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
            + label(p, "CROSS-MISSION"))


def art_landguard(p):
    rnd = random.Random(11)
    tones = ["#a3854a", "#7d6a35", "#b89a5a", "#6b7a3a", "#8f7440", "#c2a468", "#5f6b33"]
    plots = ""
    y = 6
    for row in range(5):
        x, hgt = 4, rnd.choice([13, 15, 17])
        while x < 96:
            wdt = rnd.choice([14, 18, 22, 26])
            plots += f'<rect x="{x}" y="{y}" width="{min(wdt, 96-x)-1.5}" height="{hgt-1.5}" rx="1" fill="{rnd.choice(tones)}"/>'
            x += wdt
        y += hgt
    return (f'<defs><linearGradient id="{p}scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0.35"/></linearGradient></defs>'
            f'<rect width="100" height="100" fill="#3a2f1c"/>{plots}'
            f'<rect width="100" height="100" fill="#000" opacity="0.18"/>'
            f'<rect x="52" y="38" width="20" height="14" rx="1.5" fill="none" stroke="#ff4d4d" stroke-width="1.4">'
            f'<animate attributeName="stroke-opacity" values="1;0.35;1" dur="1.8s" repeatCount="indefinite"/></rect>'
            f'<g><animateTransform attributeName="transform" type="translate" values="0 -20;0 100" dur="5s" repeatCount="indefinite"/>'
            f'<rect width="100" height="20" fill="url(#{p}scan)"/><rect y="19.5" width="100" height="0.6" fill="#fff" opacity="0.7"/></g>'
            + label(p, "LANDGUARD"))


def art_crossmission_wide(p):
    """Two missions, a transfer pulse between them, and a telemetry trace with an anomaly."""
    rnd = random.Random(21)
    stars = "".join(
        f'<circle cx="{rnd.uniform(2,138):.1f}" cy="{rnd.uniform(2,62):.1f}" r="{rnd.choice([0.3,0.4,0.55])}" fill="#fff">'
        f'<animate attributeName="opacity" values="0.15;0.9;0.15" dur="{rnd.uniform(3,7):.1f}s" begin="{rnd.uniform(0,4):.1f}s" '
        f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/></circle>' for _ in range(40))
    xs = list(range(8, 133, 3))
    ys = []
    for x in xs:
        y = 82 + 1.6 * math.sin(x * 0.45) + 1.0 * math.sin(x * 1.3)
        if 88 <= x <= 94:
            y = 82 - 14 * (1 - abs(x - 91) / 3.5)
        ys.append(y)
    pts = " ".join(f"{x},{y:.1f}" for x, y in zip(xs, ys))
    L = sum(math.hypot(xs[k+1]-xs[k], ys[k+1]-ys[k]) for k in range(len(xs)-1))
    sx, sy = 91, min(ys)
    orbit = lambda cx, cy, rx, ry: f"M {cx-rx} {cy} A {rx} {ry} 0 1 1 {cx+rx} {cy} A {rx} {ry} 0 1 1 {cx-rx} {cy}"
    sat = lambda c: (f'<circle r="2.4" fill="{c}" opacity="0.35" filter="url(#{p}gl)"/><circle r="1.25" fill="{c}"/>')
    arc = "M 49 33 Q 70 10 91 32"
    return f'''<defs>
  <linearGradient id="{p}bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#020814"/><stop offset="1" stop-color="#06343a"/></linearGradient>
  <radialGradient id="{p}haze" cx="0.75" cy="0.2" r="0.6"><stop offset="0" stop-color="#2dd4bf" stop-opacity="0.22"/><stop offset="1" stop-color="#2dd4bf" stop-opacity="0"/></radialGradient>
  <radialGradient id="{p}pa" cx="0.32" cy="0.28" r="0.85"><stop offset="0" stop-color="#a5e4ff"/><stop offset="0.55" stop-color="#2a7fd4"/><stop offset="1" stop-color="#0a2a5c"/></radialGradient>
  <radialGradient id="{p}pb" cx="0.32" cy="0.28" r="0.85"><stop offset="0" stop-color="#ffe2b8"/><stop offset="0.55" stop-color="#f08a4b"/><stop offset="1" stop-color="#6b2410"/></radialGradient>
  <filter id="{p}gl" x="-300%" y="-300%" width="700%" height="700%"><feGaussianBlur stdDeviation="1.1"/></filter>
  <linearGradient id="{p}fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5ff2d0" stop-opacity="0.16"/><stop offset="1" stop-color="#5ff2d0" stop-opacity="0"/></linearGradient>
</defs>
<rect width="140" height="100" fill="url(#{p}bg)"/><rect width="140" height="100" fill="url(#{p}haze)"/>
{stars}
<g transform="rotate(-18 36 42)"><ellipse cx="36" cy="42" rx="21" ry="6.5" fill="none" stroke="#fff" stroke-opacity="0.22" stroke-width="0.35"/>
  <g>{sat("#5ff2d0")}<animateMotion dur="9s" repeatCount="indefinite" path="{orbit(36, 42, 21, 6.5)}"/></g></g>
<circle cx="36" cy="42" r="9.5" fill="url(#{p}pa)"/>
<g transform="rotate(16 104 40)"><ellipse cx="104" cy="40" rx="17" ry="5.5" fill="none" stroke="#fff" stroke-opacity="0.22" stroke-width="0.35"/>
  <g>{sat("#ffd166")}<animateMotion dur="12s" repeatCount="indefinite" path="{orbit(104, 40, 17, 5.5)}"/></g></g>
<circle cx="104" cy="40" r="7.5" fill="url(#{p}pb)"/>
<path d="{arc}" fill="none" stroke="#fff" stroke-opacity="0.35" stroke-width="0.45" stroke-dasharray="0.8 2"/>
<g opacity="0">
  <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.12;0.85;1" dur="3.4s" repeatCount="indefinite"/>
  <animateMotion dur="3.4s" repeatCount="indefinite" path="{arc}" calcMode="spline" keyPoints="0;1" keyTimes="0;1" keySplines="{EASE}"/>
  <circle r="2.6" fill="#fff" opacity="0.45" filter="url(#{p}gl)"/><circle r="1.1" fill="#fff"/>
</g>
<text x="36" y="60" font-size="3.4" font-weight="700" letter-spacing="0.6" fill="#fff" opacity="0.55" text-anchor="middle">MISSION 1</text>
<text x="104" y="56" font-size="3.4" font-weight="700" letter-spacing="0.6" fill="#fff" opacity="0.55" text-anchor="middle">MISSION 2</text>
<g stroke="#fff" stroke-opacity="0.07" stroke-width="0.3">{"".join(f'<line x1="6" y1="{y}" x2="134" y2="{y}"/>' for y in (70, 76, 82, 88, 94))}</g>
<polygon points="8,96 {pts} 131,96" fill="url(#{p}fl)"/>
<polyline points="{pts}" fill="none" stroke="#e9fffb" stroke-width="0.6" stroke-linejoin="round" stroke-linecap="round"
  stroke-dasharray="{L:.1f}" stroke-dashoffset="0">
  <animate attributeName="stroke-dashoffset" values="{L:.1f};0;0" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.4 0 0.2 1;0 0 1 1" dur="8s" repeatCount="indefinite"/>
  <animate attributeName="stroke-opacity" values="0.9;0.9;0" keyTimes="0;0.9;1" dur="8s" repeatCount="indefinite"/>
</polyline>
<circle cx="{sx}" cy="{sy:.1f}" r="1.5" fill="none" stroke="#ff5a5f" stroke-width="0.5" opacity="0">
  <animate attributeName="r" values="1.5;1.5;9;9" keyTimes="0;0.37;0.6;1" dur="8s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="0;0;0.9;0;0" keyTimes="0;0.37;0.38;0.6;1" dur="8s" repeatCount="indefinite"/>
</circle>
<circle cx="{sx}" cy="{sy:.1f}" r="1.4" fill="#ff5a5f" opacity="0">
  <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.37;0.4;0.9;1" dur="8s" repeatCount="indefinite"/>
</circle>'''


def art_coldmail_wide(p):
    """Envelope to paper plane to a human 'approved' tick."""
    path = "M 38 60 C 60 18, 84 80, 113 35"
    spark = lambda x, y, r, b: (f'<path d="M{x} {y-r} L{x+r*0.28:.2f} {y-r*0.28:.2f} L{x+r} {y} L{x+r*0.28:.2f} {y+r*0.28:.2f} L{x} {y+r} '
                                f'L{x-r*0.28:.2f} {y+r*0.28:.2f} L{x-r} {y} L{x-r*0.28:.2f} {y-r*0.28:.2f} Z" fill="#fff">'
                                f'<animate attributeName="opacity" values="0.2;1;0.2" dur="2.8s" begin="{b}s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/></path>')
    return f'''<defs>
  <linearGradient id="{p}bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb46b"/><stop offset="0.5" stop-color="#ff5e62"/><stop offset="1" stop-color="#b3176f"/></linearGradient>
  <filter id="{p}b5" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>
  <filter id="{p}b2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter>
  <filter id="{p}ds" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="0" dy="1.2" stdDeviation="1.2" flood-color="#7a0f3d" flood-opacity="0.35"/></filter>
</defs>
<rect width="140" height="100" fill="url(#{p}bg)"/>
<circle cx="112" cy="22" r="22" fill="#ffe2b4" opacity="0.6" filter="url(#{p}b5)"/>
<g filter="url(#{p}b2)" fill="#fff" opacity="0.32">
  <g>{drift(8, 0, 30)}<ellipse cx="30" cy="22" rx="16" ry="4"/><ellipse cx="40" cy="19" rx="9" ry="4"/></g>
  <g>{drift(-10, 0, 36, 3)}<ellipse cx="88" cy="84" rx="20" ry="4.5"/><ellipse cx="100" cy="81" rx="10" ry="4"/></g>
</g>
<path d="{path}" fill="none" stroke="#fff" stroke-opacity="0.55" stroke-width="0.5" stroke-dasharray="1 2.2" stroke-linecap="round"/>
<g filter="url(#{p}ds)">
  <rect x="14" y="54" width="24" height="17" rx="2" fill="#fff"/>
  <path d="M14.8 55.2 L26 63.5 L37.2 55.2" fill="none" stroke="#ff7a6b" stroke-width="0.9" stroke-linejoin="round"/>
</g>
<g opacity="0" filter="url(#{p}ds)">
  <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.06;0.6;0.68;1" dur="6.5s" repeatCount="indefinite"/>
  <animateMotion dur="6.5s" repeatCount="indefinite" path="{path}" rotate="auto" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.66;1" keySplines="{EASE};0 0 1 1"/>
  <path d="M6 0 L-6 -4.4 L-2.6 0 L-6 4.4 Z" fill="#fff"/><path d="M6 0 L-2.6 0 L-6 4.4 Z" fill="#ffd9e2"/>
</g>
<g transform="translate(116 33)">
  <g opacity="0">
    <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.64;0.7;0.94;1" dur="6.5s" repeatCount="indefinite"/>
    <animateTransform attributeName="transform" type="scale" values="0.5;0.5;1.12;1;1" keyTimes="0;0.64;0.72;0.78;1" dur="6.5s" repeatCount="indefinite"/>
    <circle r="6.2" fill="#fff" filter="url(#{p}ds)"/>
    <path d="M-2.8 0.2 L-0.8 2.3 L3 -2" fill="none" stroke="#21b573" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>
    <text y="11.5" font-size="3.2" font-weight="700" letter-spacing="0.5" fill="#fff" text-anchor="middle">APPROVED</text>
  </g>
</g>
{spark(64, 22, 2.2, 0)}{spark(92, 60, 1.6, 0.9)}{spark(50, 80, 1.3, 1.7)}{spark(124, 70, 1.8, 0.4)}'''


ALBUMS = [
    # file key, title, subtitle, repo, square art
    ("crossmission", "Cross-Mission", "Python · 2026", "esa-adb-cross-mission", art_crossmission),
    ("coldmail", "Cold-Mail", "Node.js · 2026", "Cold-Mail", art_coldmail),
    ("sentinel", "Sentinel-Response", "PyTorch · Earth Engine", "Sentinel-Response", art_sentinel),
    ("flightproof", "FlightProof", "Solidity · Foundry", "flightproof", art_flightproof),
    ("landguard", "LandGuard", "Sentinel-1/2 · Hackathon", "LandGuard-Hackathon", art_landguard),
]

FEATURED = [
    ("crossmission", "PINNED  ·  RESEARCH", "Cross-Mission Anomaly Detection",
     "Label-free anomaly detection across spacecraft missions", art_crossmission_wide),
    ("coldmail", "PINNED  ·  AI AGENT", "Cold-Mail",
     "An LLM outreach agent that keeps a human in the loop", art_coldmail_wide),
]

def art_block(fn, p, x, y, s, rx, bw=100, bh=100, sheen=True, sheen_begin=0):
    """Place a bw x bh artwork at (x,y), scaled to width s, rounded, grained, with an occasional light sweep."""
    k = s / bw
    sw = ""
    if sheen:
        sw = (f'<defs><linearGradient id="{p}sh" x1="0" y1="0" x2="1" y2="0">'
              f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.16"/>'
              f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
              f'<g transform="rotate(18 {bw/2} {bh/2})"><rect x="{-bw*0.6:.0f}" y="{-bh}" width="{bw*0.32:.0f}" height="{bh*3}" fill="url(#{p}sh)">'
              f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;{bw*1.9:.0f} 0" keyTimes="0;0.7;1" '
              f'calcMode="spline" keySplines="0 0 1 1;0.45 0 0.3 1" dur="10s" begin="{sheen_begin}s" repeatCount="indefinite"/></rect></g>')
    return (f'<defs><clipPath id="{p}clip"><rect width="{bw}" height="{bh}" rx="{rx / k:.2f}"/></clipPath>{grain(p+"gr", 0.09)}</defs>'
            f'<g transform="translate({x} {y}) scale({k:.4f})"><g clip-path="url(#{p}clip)">{fn(p)}'
            f'<rect width="{bw}" height="{bh}" filter="url(#{p}gr)"/>{sw}</g></g>')


def album(i, key, title, sub, _link, fn):
    w, s, x, y = 268, 252, 8, 6
    h = y + s + 54
    body = (f'<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="150%">'
            f'<feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#000" flood-opacity="0.32"/></filter></defs>'
            f'<g>{fade_in(0.1 * i, rise=10, dur=0.9)}'
            f'<rect x="{x+6}" y="{y+8}" width="{s-12}" height="{s-12}" rx="12" fill="#000" filter="url(#sh)"/>'
            + art_block(fn, "a", x, y, s, 12, sheen_begin=1.5 * i)
            + f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="12" fill="none" stroke="#fff" stroke-opacity="0.07"/>'
            f'<text x="{x+2}" y="{y+s+26}" font-size="15.5" font-weight="600" class="t">{esc(title)}</text>'
            f'<text x="{x+2}" y="{y+s+46}" font-size="13" class="s">{esc(sub)}</text></g>')
    save(f"album-{key}.svg", body, w, h)


def featured(i, key, kicker, title, desc, fn):
    w, ax, ay, aw = 410, 6, 82, 398
    ah = aw * 100 / 140
    h = int(ay + ah + 16)
    body = (f'<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="150%">'
            f'<feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#000" flood-opacity="0.34"/></filter></defs>'
            f'<g>{fade_in(0.15 * i, rise=10, dur=1.0)}'
            f'<text x="8" y="17" font-size="11" font-weight="700" letter-spacing="1.3" fill="{ACCENT}">{esc(kicker)}</text>'
            f'<text x="7" y="45" font-size="22" font-weight="700" letter-spacing="-0.4" class="t">{esc(title)}</text>'
            f'<text x="8" y="67" font-size="13.5" class="s">{esc(desc)}</text>'
            f'<rect x="{ax+10}" y="{ay+12}" width="{aw-20}" height="{ah-16:.0f}" rx="16" fill="#000" filter="url(#sh)"/>'
            + art_block(fn, "f", ax, ay, aw, 16, bw=140, bh=100, sheen_begin=2 * i)
            + f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah:.1f}" rx="16" fill="none" stroke="#fff" stroke-opacity="0.07"/></g>')
    save(f"featured-{key}.svg", body, w, h)


# ------------------------------------------------------------------ hero
def hero():
    h = 420
    gx, gy, R = 615, 175, 128
    rnd = random.Random(8)
    stars = "".join(
        f'<circle cx="{rnd.uniform(10, 820):.0f}" cy="{rnd.uniform(10, 250):.0f}" r="{rnd.choice([0.6, 0.8, 1.0])}" fill="#fff">'
        f'<animate attributeName="opacity" values="0.1;0.75;0.1" dur="{rnd.uniform(3, 8):.1f}s" begin="{rnd.uniform(0, 5):.1f}s" '
        f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/></circle>' for _ in range(45))
    lats = ""
    for lat in (-60, -30, 0, 30, 60):
        a = math.radians(lat)
        lats += (f'<ellipse cx="{gx}" cy="{gy - R*math.sin(a):.1f}" rx="{R*math.cos(a):.1f}" ry="{R*math.cos(a)*0.16:.1f}" '
                 f'fill="none" stroke="#fff" stroke-opacity="0.22" stroke-width="0.9"/>')
    lons = ""
    vals = ";".join(f"{abs(R*math.cos(math.radians(t))):.1f}" for t in range(0, 181, 15))
    for k in range(6):
        lons += (f'<ellipse cx="{gx}" cy="{gy}" rx="{R}" ry="{R}" fill="none" stroke="#fff" stroke-opacity="0.22" stroke-width="0.9">'
                 f'<animate attributeName="rx" values="{vals}" dur="24s" begin="{-4*k}s" repeatCount="indefinite"/></ellipse>')
    a, b, t = 185, 46, math.radians(-14)
    p1 = (gx - a * math.cos(t), gy - a * math.sin(t))
    p2 = (gx + a * math.cos(t), gy + a * math.sin(t))
    orbit = f"M {p1[0]:.1f} {p1[1]:.1f} A {a} {b} -14 1 1 {p2[0]:.1f} {p2[1]:.1f} A {a} {b} -14 1 1 {p1[0]:.1f} {p1[1]:.1f}"
    body = f'''
<defs>
  {grain("hg", 0.10)}
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>
  <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.35" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.62"/>
  </linearGradient>
  <radialGradient id="globe" cx="0.32" cy="0.26" r="0.85">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0.24"/><stop offset="0.6" stop-color="#ffffff" stop-opacity="0.05"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.01"/>
  </radialGradient>
  <linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0.7"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.06"/>
  </linearGradient>
  <linearGradient id="trail" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.75"/>
  </linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{h}" fill="#140c33"/>
  <g filter="url(#blur)">
    <circle cx="120" cy="60" r="230" fill="#3b2bd6" opacity="0.85">{drift(50, 30, 24)}</circle>
    <circle cx="760" cy="80" r="210" fill="#ff2d6f" opacity="0.6">{drift(-50, 40, 28, 2)}</circle>
    <circle cx="560" cy="430" r="230" fill="#ff9f43" opacity="0.45">{drift(40, -40, 30, 4)}</circle>
    <circle cx="80" cy="420" r="180" fill="#00b3a4" opacity="0.45">{drift(30, -20, 26, 1)}</circle>
  </g>
  {stars}
  <circle cx="{gx}" cy="{gy}" r="{R}" fill="url(#globe)"/>
  {lats}{lons}
  <circle cx="{gx}" cy="{gy}" r="{R}" fill="none" stroke="url(#rim)" stroke-width="1.2"/>
  <path d="{orbit}" fill="none" stroke="#fff" stroke-opacity="0.18" stroke-width="0.8" stroke-dasharray="1 5"/>
  <g><animateMotion dur="18s" repeatCount="indefinite" path="{orbit}" rotate="auto"/>
    <rect x="-60" y="-0.9" width="60" height="1.8" rx="0.9" fill="url(#trail)"/>
    <circle r="7" fill="#fff" opacity="0.55" filter="url(#glow)"/><circle r="2.6" fill="#fff"/>
  </g>
  <rect width="{W}" height="{h}" fill="url(#shade)"/>
  <rect width="{W}" height="{h}" filter="url(#hg)"/>
</g>

<g>{fade_in(0.2, rise=14, dur=1.1)}
  <text x="38" y="338" font-size="54" font-weight="800" letter-spacing="-1.6" fill="#fff">Shataksha Raj Sharma</text>
</g>
<g>{fade_in(0.45, rise=10, dur=1.0)}
  <text x="40" y="372" font-size="15.5" fill="#fff" opacity="0.82">Machine learning for space &amp; Earth observation  ·  ECE, IIIT Naya Raipur</text>
</g>
<g>{fade_in(0.7, rise=0, dur=0.9)}
  <circle cx="774" cy="352" r="27" fill="{ACCENT}"/>
  <path d="M767 340 L787 352 L767 364 Z" fill="#fff" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/>
  <circle cx="712" cy="352" r="20" fill="#fff" fill-opacity="0.16"/>
  <g fill="#fff"><circle cx="704" cy="352" r="2"/><circle cx="712" cy="352" r="2"/><circle cx="720" cy="352" r="2"/></g>
</g>
'''
    save("hero.svg", body, W, h)


# ------------------------------------------------------------------ about
BIO = [
    "I build things that look down at Earth and up at orbit:",
    "anomaly detection for spacecraft telemetry, flood maps",
    "from satellite radar, tamper-evident logs for drones, and",
    "AI agents that keep a human in the loop.",
]
FACTS = [("GENRE", "ML · Remote sensing · UAVs"), ("HOMETOWN", "Raipur, India"), ("STUDYING", "ECE, IIIT Naya Raipur")]


def about():
    h = 196
    lines = "".join(f'<text x="30" y="{82 + i*24}" font-size="15" class="t" opacity="0.92">{esc(l)}</text>' for i, l in enumerate(BIO))
    facts = "".join(
        f'<text x="560" y="{52 + i*48}" font-size="10.5" font-weight="600" letter-spacing="1" class="s">{k}</text>'
        f'<text x="560" y="{71 + i*48}" font-size="14.5" class="t">{esc(v)}</text>' for i, (k, v) in enumerate(FACTS))
    body = (f'<g>{fade_in(0.1, rise=8, dur=0.9)}'
            f'<rect width="{W}" height="{h}" rx="16" class="card"/>'
            f'<text x="30" y="46" font-size="21" font-weight="700" class="t">About</text>'
            f'{lines}<rect x="528" y="30" width="1" height="{h-60}" class="sep"/>{facts}</g>')
    save("about.svg", body, W, h)


# ------------------------------------------------------------------ section headings
def heading(name, title, see_all=False):
    h = 50
    extra = (f'<text x="{W-6}" y="34" font-size="14.5" fill="{ACCENT}" text-anchor="end">See All</text>' if see_all else "")
    body = (f'<text x="4" y="34" font-size="23" font-weight="700" letter-spacing="-0.3" class="t">{esc(title)}</text>'
            f'<path d="M{14 + len(title)*12.6:.0f} 22 l5 5.5 l-5 5.5" stroke="#98989D" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            + extra)
    save(f"h-{name}.svg", body, W, h)


# ------------------------------------------------------------------ genres
GENRES = [
    ("Machine Learning", "Python · PyTorch · NumPy", "#5e5ce6", "#bf5af2", "nn"),
    ("Remote Sensing", "Earth Engine · Sentinel-1/2", "#0a84ff", "#64d2ff", "orbit"),
    ("AI Agents", "Claude API · Node.js · Postgres", "#ff6b3d", "#ff375f", "wave"),
    ("Web3", "Solidity · Foundry", "#30d158", "#0bbfa4", "chain"),
]


def glyph(kind, x, y):
    st = 'stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == "nn":
        L = [[(0, 10), (0, 40)], [(24, 0), (24, 25), (24, 50)], [(48, 25)]]
        s = "".join(f'<line x1="{x+a[0]}" y1="{y+a[1]}" x2="{x+b[0]}" y2="{y+b[1]}" stroke="#fff" stroke-width="1.6"/>' for l1, l2 in zip(L, L[1:]) for a in l1 for b in l2)
        return s + "".join(f'<circle cx="{x+p[0]}" cy="{y+p[1]}" r="5" fill="#fff"/>' for l in L for p in l)
    if kind == "orbit":
        return (f'<circle cx="{x+24}" cy="{y+25}" r="11" fill="#fff"/>'
                f'<ellipse cx="{x+24}" cy="{y+25}" rx="30" ry="10" {st} transform="rotate(-20 {x+24} {y+25})"/>')
    if kind == "wave":
        return f'<polyline points="{x-4},{y+34} {x+8},{y+30} {x+16},{y+36} {x+24},{y+2} {x+32},{y+34} {x+44},{y+28} {x+54},{y+32}" {st}/>'
    if kind == "code":
        return f'<path d="M{x+12} {y+8} l-14 17 l14 17 M{x+38} {y+8} l14 17 l-14 17 M{x+30} {y+2} l-10 46" {st}/>'
    if kind == "chain":
        return f'<rect x="{x-4}" y="{y+14}" width="32" height="20" rx="10" {st}/><rect x="{x+22}" y="{y+14}" width="32" height="20" rx="10" {st}/>'
    if kind == "db":
        return (f'<ellipse cx="{x+24}" cy="{y+6}" rx="20" ry="6" {st}/>'
                f'<path d="M{x+4} {y+6} v36 a20 6 0 0 0 40 0 v-36 M{x+4} {y+24} a20 6 0 0 0 40 0" {st}/>')
    if kind == "term":
        return f'<path d="M{x} {y+10} l14 14 l-14 14 M{x+22} {y+40} h24" {st}/>'
    return "".join(f'<circle cx="{x+4+i*20}" cy="{y+4+j*20}" r="6" fill="#fff"/>' for i in range(3) for j in range(3))


def genres():
    tw, th, gap = 194, 118, 18
    h = th
    tiles = ""
    for n, (name, sub, c1, c2, kind) in enumerate(GENRES):
        r, c = divmod(n, 4)
        x, y = c * (tw + gap), r * (th + gap)
        tiles += (f'<defs>{lg(f"g{n}", c1, c2)}<clipPath id="c{n}"><rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12"/></clipPath></defs>'
                  f'<g clip-path="url(#c{n})">{fade_in(0.06*n, rise=8, dur=0.8)}'
                  f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="url(#g{n})"/>'
                  f'<g opacity="0.22">{bob(0, -4, 6 + n % 3, n * 0.5)}{glyph(kind, x + tw - 66, y + 14)}</g>'
                  f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" filter="url(#gg)"/>'
                  f'<text x="{x+16}" y="{y+th-34}" font-size="16.5" font-weight="700" fill="#fff" letter-spacing="-0.2">{esc(name)}</text>'
                  f'<text x="{x+16}" y="{y+th-15}" font-size="11.5" fill="#fff" opacity="0.88">{esc(sub)}</text></g>')
    save("genres.svg", f'<defs>{grain("gg", 0.10)}</defs>{tiles}', W, h)


# ------------------------------------------------------------------ replay
def replay():
    h = 250
    rings = ""
    for i, (r, c1, c2, d) in enumerate([(95, "#ff375f", "#ff9f0a", 30), (70, "#bf5af2", "#5e5ce6", 22), (45, "#64d2ff", "#30d158", 16)]):
        circ = 2 * math.pi * r
        rings += (f'<defs>{lg(f"r{i}", c1, c2)}</defs>'
                  f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="#fff" stroke-opacity="0.06" stroke-width="14"/>'
                  f'<g><animateTransform attributeName="transform" type="rotate" values="0;{360 if i % 2 == 0 else -360}" dur="{d}s" repeatCount="indefinite"/>'
                  f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="url(#r{i})" stroke-width="14" stroke-linecap="round" '
                  f'stroke-dasharray="{circ*0.62:.1f} {circ:.1f}"/></g>')
    stats = [("73", "contributions"), ("11", "repositories"), ("5", "featured projects"), ("Python", "top genre")]
    st = "".join(
        f'<g>{fade_in(0.4 + 0.1*i, rise=8, dur=0.8)}<text x="{36 + i*140}" y="186" font-size="30" font-weight="800" fill="#fff" letter-spacing="-0.8">{v}</text>'
        f'<text x="{36 + i*140}" y="208" font-size="12" fill="#fff" opacity="0.72">{lab}</text></g>'
        for i, (v, lab) in enumerate(stats))
    body = f'''
<defs>
  {grain("rg", 0.12)}
  <linearGradient id="rbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a1033"/><stop offset="1" stop-color="#3a0d2e"/></linearGradient>
  <linearGradient id="yr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff375f"/><stop offset="1" stop-color="#ff9f0a"/></linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{h}" fill="url(#rbg)"/>
  <g transform="translate(700 125)">{rings}</g>
  <g>{fade_in(0.1)}<text x="36" y="52" font-size="12" font-weight="700" letter-spacing="2" fill="#fff" opacity="0.7">YOUR YEAR ON GITHUB</text></g>
  <g>{fade_in(0.25, rise=14)}
    <text x="34" y="112" font-size="56" font-weight="800" letter-spacing="-2" fill="#fff">Replay</text>
    <text x="232" y="112" font-size="56" font-weight="800" letter-spacing="-2" fill="url(#yr)">’26</text>
  </g>
  {st}
  <rect width="{W}" height="{h}" filter="url(#rg)"/>
</g>
'''
    save("replay.svg", body, W, h)


# ------------------------------------------------------------------ mini player (cycles through every project)
def mini_player():
    h = 78
    n, slot = len(ALBUMS), 3.5
    T = n * slot
    f = 0.25 / T
    groups = ""
    for i, (key, title, sub, _l, fn) in enumerate(ALBUMS):
        s, e = i / n, (i + 1) / n
        if i == 0:
            v, k = "1;1;0;0;1", f"0;{e:.4f};{e+f:.4f};{1-f:.4f};1"
        elif i == n - 1:
            v, k = "0;0;1;1;0", f"0;{s:.4f};{s+f:.4f};{1-f:.4f};1"
        else:
            v, k = "0;0;1;1;0;0", f"0;{s:.4f};{s+f:.4f};{e:.4f};{e+f:.4f};1"
        groups += (f'<g opacity="{1 if i == 0 else 0}"><animate attributeName="opacity" values="{v}" keyTimes="{k}" dur="{T}s" repeatCount="indefinite"/>'
                   + art_block(fn, f"m{i}", 14, 13, 52, 7)
                   + f'<text x="82" y="36" font-size="15" font-weight="600" class="t">{esc(title)}</text>'
                   f'<text x="82" y="56" font-size="12.5" class="s">Shataksha Raj Sharma  ·  {esc(sub)}</text></g>')
    body = f'''
<defs><clipPath id="frame"><rect width="{W}" height="{h}" rx="16"/></clipPath></defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{h}" class="card"/>
  {groups}
  <rect y="{h-3}" width="{W}" height="3" class="sep"/>
  <rect y="{h-3}" width="0" height="3" fill="{ACCENT}">
    <animate attributeName="width" values="0;{W}" dur="{slot}s" repeatCount="indefinite"/>
  </rect>
</g>
<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="16" fill="none" class="sepl"/>
<g class="t">
  <rect x="{W-90}" y="29" width="5" height="20" rx="1.5"/><rect x="{W-80}" y="29" width="5" height="20" rx="1.5"/>
  <path d="M{W-56} 29 L{W-44} 39 L{W-56} 49 Z M{W-44} 29 L{W-32} 39 L{W-44} 49 Z"/>
</g>
'''
    save("now-playing.svg", body, W, h)


# ------------------------------------------------------------------ contact pills
def pills():
    w, h = 190, 48
    li = (f'<rect width="{w+24}" height="{h}" rx="24" fill="{ACCENT}"/>'
          f'<rect x="28" y="15" width="18" height="18" rx="4" fill="#fff"/>'
          f'<text x="37" y="29" font-size="12" font-weight="800" fill="{ACCENT}" text-anchor="middle">in</text>'
          f'<text x="56" y="29.5" font-size="15" font-weight="600" fill="#fff">Follow on LinkedIn</text>')
    save("btn-linkedin.svg", li, w + 24, h)
    em = (f'<rect width="{w-40}" height="{h}" rx="24" fill="#1C1C1E"/>'
          f'<rect width="{w-40}" height="{h}" rx="24" fill="none" stroke="#3A3A3C" stroke-width="1"/>'
          f'<rect x="30" y="16" width="20" height="15" rx="2.5" fill="none" stroke="{ACCENT}" stroke-width="1.8"/>'
          f'<path d="M31 17.5 l9 7 l9 -7" fill="none" stroke="{ACCENT}" stroke-width="1.8" stroke-linejoin="round"/>'
          f'<text x="60" y="29.5" font-size="15" font-weight="600" fill="#F5F5F7">Say hello</text>')
    save("btn-email.svg", em, w - 40, h)


if __name__ == "__main__":
    hero(); about(); mini_player(); genres(); replay(); pills()
    heading("featured", "Featured"); heading("albums", "Albums", see_all=True); heading("genres", "Genres")
    for i, f in enumerate(FEATURED):
        featured(i, *f)
    for i, a in enumerate(ALBUMS[2:]):
        album(i, *a)
    print("ok")
