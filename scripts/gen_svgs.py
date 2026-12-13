"""Generate the Spotify-style SVG components for the profile README.

Usage: python3 scripts/gen_svgs.py assets
Everything is plain SVG + SMIL animation, so it renders inside GitHub's <img> tags.
"""
import os
import random
import sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

FONT = "'Circular Std','Helvetica Neue',Helvetica,Arial,sans-serif"
GREEN = "#1ED760"
BG = "#121212"
CARD = "#181818"
GRAY = "#B3B3B3"
W = 830
EASE = "0.45 0 0.55 1"          # ease-in-out
EASE_OUT = "0.2 0.8 0.2 1"     # soft landing


def save(name, body, h):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
           f'viewBox="0 0 {W} {h}" font-family="{FONT}">\n{body}\n</svg>\n')
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)


# ------------------------------------------------------------------ helpers
def grain(fid="grain", opacity=0.09, freq=0.85):
    """Film-grain filter definition."""
    return (f'<filter id="{fid}" x="0" y="0" width="100%" height="100%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="2" stitchTiles="stitch"/>'
            f'<feColorMatrix type="saturate" values="0"/>'
            f'<feComponentTransfer><feFuncA type="table" tableValues="0 {opacity}"/></feComponentTransfer>'
            f'</filter>')


def drift(dx, dy, dur, begin=0):
    """Slow, eased back-and-forth drift for a blob."""
    return (f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{dx} {dy};{-dx*0.6:.1f} {dy*0.4:.1f};0 0" keyTimes="0;0.4;0.75;1" '
            f'calcMode="spline" keySplines="{EASE};{EASE};{EASE}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>')


def fade_in(delay, rise=10, dur=0.9):
    """Entry animation that starts at t=0 (so non-animating renderers still show the element)."""
    total = delay + dur
    k = delay / total
    return (f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1" '
            f'calcMode="spline" keySplines="0 0 1 1;{EASE_OUT}" dur="{total:.2f}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {rise};0 {rise};0 0" '
            f'keyTimes="0;{k:.3f};1" calcMode="spline" keySplines="0 0 1 1;{EASE_OUT}" dur="{total:.2f}s" fill="freeze"/>')


def eq_bars(x, y, n=4, color=GREEN, scale=1.0, gap=5):
    out = []
    rnd = random.Random(7)
    for i in range(n):
        bx = x + i * gap * scale
        hs = [rnd.uniform(3, 15) * scale for _ in range(5)]
        hs.append(hs[0])
        dur = rnd.uniform(0.8, 1.3)
        vals_h = ";".join(f"{v:.1f}" for v in hs)
        vals_y = ";".join(f"{y - v:.1f}" for v in hs)
        splines = ";".join([EASE] * (len(hs) - 1))
        kt = ";".join(f"{j/(len(hs)-1):.2f}" for j in range(len(hs)))
        out.append(
            f'<rect x="{bx:.1f}" y="{y-8*scale:.1f}" width="{3*scale:.1f}" height="{8*scale:.1f}" rx="{1.2*scale:.1f}" fill="{color}">'
            f'<animate attributeName="height" values="{vals_h}" keyTimes="{kt}" calcMode="spline" keySplines="{splines}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{vals_y}" keyTimes="{kt}" calcMode="spline" keySplines="{splines}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'</rect>')
    return "\n".join(out)


def satellite(scale=1.0, ping=True):
    """Satellite centred on (0,0): gold bus, blue solar wings, optional telemetry ping."""
    s = scale
    rings = ""
    if ping:
        for b in (0, 1.2):
            rings += (f'<circle r="2" fill="none" stroke="{GREEN}" stroke-width="{1.2*s:.1f}">'
                      f'<animate attributeName="r" values="{2*s};{16*s}" dur="2.4s" begin="{b}s" repeatCount="indefinite"/>'
                      f'<animate attributeName="opacity" values="0.8;0" dur="2.4s" begin="{b}s" repeatCount="indefinite"/></circle>')
    wing = lambda x: (f'<rect x="{x*s:.1f}" y="{-3*s:.1f}" width="{11*s:.1f}" height="{6*s:.1f}" fill="url(#panel)" stroke="#9fd0ff" stroke-width="{0.4*s:.2f}"/>'
                      f'<line x1="{(x+3.7)*s:.1f}" y1="{-3*s:.1f}" x2="{(x+3.7)*s:.1f}" y2="{3*s:.1f}" stroke="#9fd0ff" stroke-width="{0.4*s:.2f}"/>'
                      f'<line x1="{(x+7.3)*s:.1f}" y1="{-3*s:.1f}" x2="{(x+7.3)*s:.1f}" y2="{3*s:.1f}" stroke="#9fd0ff" stroke-width="{0.4*s:.2f}"/>')
    return (rings + wing(-16) + wing(5)
            + f'<line x1="{-5*s:.1f}" y1="0" x2="{5*s:.1f}" y2="0" stroke="#ccc" stroke-width="{0.8*s:.1f}"/>'
            + f'<rect x="{-4*s:.1f}" y="{-4.5*s:.1f}" width="{8*s:.1f}" height="{9*s:.1f}" rx="{1*s:.1f}" fill="url(#gold)"/>'
            + f'<circle cx="0" cy="{-6.5*s:.1f}" r="{1.6*s:.1f}" fill="#eee"/>')


SAT_DEFS = (
    '<linearGradient id="panel" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#1b4fb8"/><stop offset="0.5" stop-color="#4fa3ff"/><stop offset="1" stop-color="#173f99"/></linearGradient>'
    '<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#ffe29a"/><stop offset="1" stop-color="#b8862b"/></linearGradient>'
)


def earth_defs(p=""):
    return (
        f'<radialGradient id="{p}space" cx="0.35" cy="0.3" r="0.95">'
        f'<stop offset="0" stop-color="#16244a"/><stop offset="0.6" stop-color="#0a1020"/><stop offset="1" stop-color="#03050b"/></radialGradient>'
        f'<radialGradient id="{p}earth" cx="0.3" cy="0.15" r="0.9">'
        f'<stop offset="0" stop-color="#6cc4ff"/><stop offset="0.35" stop-color="#1f6fd1"/><stop offset="0.75" stop-color="#0a3478"/><stop offset="1" stop-color="#041533"/></radialGradient>'
        f'<radialGradient id="{p}atmo" cx="0.5" cy="0.5" r="0.5">'
        f'<stop offset="0.9" stop-color="#7cc8ff" stop-opacity="0"/><stop offset="0.96" stop-color="#9fd6ff" stop-opacity="0.65"/><stop offset="1" stop-color="#9fd6ff" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="{p}night" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0.45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.6"/></linearGradient>'
        f'<filter id="{p}soft"><feGaussianBlur stdDeviation="3"/></filter>'
    )


# ------------------------------------------------------------------ header
def header():
    h = 370
    rnd = random.Random(3)
    cx, cy, R = 145, 168, 108
    stars = ""
    for _ in range(26):
        x, y = rnd.uniform(cx - R, cx + R), rnd.uniform(cy - R, cy + 40)
        r = rnd.choice([0.6, 0.8, 1.0, 1.3])
        d = rnd.uniform(2.5, 6)
        lo = rnd.uniform(0.15, 0.4)
        stars += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff">'
                  f'<animate attributeName="opacity" values="{lo:.2f};1;{lo:.2f}" dur="{d:.1f}s" begin="{rnd.uniform(0,3):.1f}s" '
                  f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/></circle>')
    ex, ey, er = cx + 10, cy + 175, 160   # earth centre (mostly below the frame)
    clouds = ""
    for dx, dy, rx, ry in [(-80, -150, 38, 7), (-20, -158, 30, 6), (40, -150, 44, 8), (-110, -128, 26, 6), (90, -130, 30, 6), (0, -138, 22, 5)]:
        clouds += f'<ellipse cx="{ex+dx}" cy="{ey+dy}" rx="{rx}" ry="{ry}" fill="#fff" opacity="0.45"/>'
    land = ""
    for dx, dy, rx, ry, rot in [(-60, -140, 30, 12, -10), (30, -145, 36, 10, 8), (75, -120, 22, 14, 20), (-115, -110, 18, 12, 0)]:
        land += f'<ellipse cx="{ex+dx}" cy="{ey+dy}" rx="{rx}" ry="{ry}" fill="#2f8f5a" opacity="0.55" transform="rotate({rot} {ex+dx} {ey+dy})"/>'
    # orbit: ellipse rx 92 ry 30, tilted -16deg around the avatar centre
    import math
    a, b, t = 92, 30, math.radians(-16)
    p1 = (cx - a * math.cos(t), cy - a * math.sin(t))
    p2 = (cx + a * math.cos(t), cy + a * math.sin(t))
    orbit = f"M {p1[0]:.1f} {p1[1]:.1f} A {a} {b} -16 1 1 {p2[0]:.1f} {p2[1]:.1f} A {a} {b} -16 1 1 {p1[0]:.1f} {p1[1]:.1f}"

    tx = 292
    body = f'''
<defs>
  {grain()}
  {earth_defs()}
  {SAT_DEFS}
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="55"/></filter>
  <filter id="shadow" x="-40%" y="-40%" width="180%" height="180%"><feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="#000" flood-opacity="0.6"/></filter>
  <filter id="tshadow"><feDropShadow dx="0" dy="3" stdDeviation="6" flood-color="#000" flood-opacity="0.35"/></filter>
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="0.55" stop-color="{BG}" stop-opacity="0.35"/><stop offset="1" stop-color="{BG}"/>
  </linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{h}" rx="14"/></clipPath>
  <clipPath id="avatar"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>
</defs>

<g clip-path="url(#frame)">
  <rect width="{W}" height="{h}" fill="#0c1712"/>
  <g filter="url(#blur)">
    <circle cx="170" cy="40" r="210" fill="#1ED760" opacity="0.42">{drift(60, 30, 22)}</circle>
    <circle cx="690" cy="30" r="200" fill="#0b8f8a" opacity="0.5">{drift(-50, 40, 26, 2)}</circle>
    <circle cx="470" cy="250" r="230" fill="#1e3a8a" opacity="0.55">{drift(40, -30, 30, 4)}</circle>
    <circle cx="820" cy="300" r="140" fill="#7c3aed" opacity="0.28">{drift(-40, -20, 24, 1)}</circle>
  </g>
  <rect width="{W}" height="{h}" fill="url(#fade)"/>
  <rect width="{W}" height="{h}" filter="url(#grain)"/>
</g>

<g>
  {fade_in(0.0, rise=0, dur=1.2)}
  <circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#space)" filter="url(#shadow)"/>
  <g clip-path="url(#avatar)">
    <rect x="{cx-R}" y="{cy-R}" width="{2*R}" height="{2*R}" fill="url(#space)"/>
    {stars}
    <circle cx="{ex}" cy="{ey}" r="{er+14}" fill="url(#atmo)"/>
    <circle cx="{ex}" cy="{ey}" r="{er}" fill="url(#earth)"/>
    <g filter="url(#soft)">{land}</g>
    <g filter="url(#soft)">
      <animateTransform attributeName="transform" type="translate" values="-14 0;14 0;-14 0" dur="40s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
      {clouds}
    </g>
    <circle cx="{ex}" cy="{ey}" r="{er}" fill="url(#night)"/>
    <path d="{orbit}" fill="none" stroke="#fff" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="2 5"/>
    <g>
      <animateMotion dur="14s" repeatCount="indefinite" path="{orbit}"/>
      {satellite(1.0)}
    </g>
  </g>
  <circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#fff" stroke-opacity="0.08"/>
</g>

<g filter="url(#tshadow)">
  <g>{fade_in(0.25)}
    <circle cx="{tx+9}" cy="108" r="10" fill="#3d91f4"/>
    <path d="M{tx+4.5} 108 l3 3.2 l6 -6.4" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="{tx+27}" y="113" font-size="13.5" fill="#fff">Verified Researcher</text>
  </g>
  <g>{fade_in(0.4, rise=14)}
    <text x="{tx-4}" y="180" font-size="48" font-weight="900" letter-spacing="-2" fill="#fff">Shataksha Raj Sharma</text>
  </g>
  <g>{fade_in(0.6)}
    <text x="{tx}" y="216" font-size="15.5" fill="#fff" opacity="0.92">ML for space &amp; remote sensing  ·  ECE, IIIT Naya Raipur</text>
  </g>
  <g>{fade_in(0.75)}
    <text x="{tx}" y="242" font-size="13" fill="#d6d6d6">2 missions  ·  0 labels  ·  1 open question</text>
  </g>
</g>

<g>{fade_in(0.95)}
  <circle cx="{tx+28}" cy="310" r="28" fill="none" stroke="{GREEN}" stroke-width="2">
    <animate attributeName="r" values="28;40" dur="2.6s" repeatCount="indefinite" calcMode="spline" keySplines="0.2 0.6 0.4 1"/>
    <animate attributeName="opacity" values="0.7;0" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{tx+28}" cy="310" r="28" fill="{GREEN}"/>
  <path d="M{tx+21} 297.5 L{tx+40} 310 L{tx+21} 322.5 Z" fill="#000" stroke="#000" stroke-width="2" stroke-linejoin="round"/>
  <rect x="{tx+76}" y="294" width="98" height="32" rx="16" fill="none" stroke="#fff" stroke-opacity="0.55"/>
  <text x="{tx+125}" y="315" font-size="13" font-weight="700" fill="#fff" text-anchor="middle">Following</text>
  <g fill="#d0d0d0"><circle cx="{tx+196}" cy="310" r="2"/><circle cx="{tx+204}" cy="310" r="2"/><circle cx="{tx+212}" cy="310" r="2"/></g>
</g>
<text x="808" y="352" font-size="11" fill="{GRAY}" text-anchor="end" opacity="0.75">Raipur, IN</text>
'''
    save("header.svg", body, h)


# ------------------------------------------------------------------ mini cover art
def mini_cover(x, y, s, p="m"):
    """Small square earth-and-satellite cover at (x,y), size s."""
    return f'''
<clipPath id="{p}clip"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*0.08:.1f}"/></clipPath>
<g clip-path="url(#{p}clip)">
  <rect x="{x}" y="{y}" width="{s}" height="{s}" fill="url(#{p}space)"/>
  <circle cx="{x+s*0.22:.1f}" cy="{y+s*0.2:.1f}" r="0.8" fill="#fff"/><circle cx="{x+s*0.8:.1f}" cy="{y+s*0.15:.1f}" r="0.7" fill="#fff" opacity="0.7"/>
  <circle cx="{x+s*0.6:.1f}" cy="{y+s*0.32:.1f}" r="0.6" fill="#fff" opacity="0.6"/>
  <circle cx="{x+s*0.55:.1f}" cy="{y+s*1.45:.1f}" r="{s*0.95:.1f}" fill="url(#{p}atmo)"/>
  <circle cx="{x+s*0.55:.1f}" cy="{y+s*1.45:.1f}" r="{s*0.85:.1f}" fill="url(#{p}earth)"/>
  <circle cx="{x+s*0.55:.1f}" cy="{y+s*1.45:.1f}" r="{s*0.85:.1f}" fill="url(#{p}night)"/>
  <g transform="translate({x+s*0.5:.1f} {y+s*0.36:.1f}) rotate(-12)">{satellite(s/64, ping=False)}</g>
  <rect x="{x}" y="{y}" width="{s}" height="{s}" filter="url(#grain)"/>
</g>'''


# ------------------------------------------------------------------ now playing
def now_playing():
    h = 104
    c = 545
    bw = 220                     # progress bar width
    knob_from, knob_to = c - bw // 2 + 30, c - bw // 2 + bw - 10
    body = f'''
<defs>
  {grain(opacity=0.12)}
  {earth_defs("m")}
  {SAT_DEFS}
  <linearGradient id="tint" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#1f7a52" stop-opacity="0.35"/><stop offset="0.45" stop-color="{CARD}" stop-opacity="0"/>
  </linearGradient>
</defs>
<rect width="{W}" height="{h}" rx="12" fill="{CARD}"/>
<rect width="{W}" height="{h}" rx="12" fill="url(#tint)"/>
{mini_cover(16, 16, 72, "m")}

<text x="104" y="37" font-size="10.5" fill="{GREEN}" font-weight="700" letter-spacing="1.6">NOW PLAYING</text>
<text x="104" y="59" font-size="15.5" font-weight="700" fill="#fff">Cross-Mission Anomaly Detection</text>
<text x="104" y="79" font-size="12.5" fill="{GRAY}">Shataksha Raj Sharma  ·  paper in preparation</text>
<g transform="translate(372 55)"><path d="M0 -5 c-3 -4.5 -10 -3 -10 2.2 c0 4.2 6 8 10 11 c4 -3 10 -6.8 10 -11 c0 -5.2 -7 -6.7 -10 -2.2 z" fill="{GREEN}">
  <animateTransform attributeName="transform" type="scale" values="1;1;1.15;1;1" keyTimes="0;0.7;0.78;0.86;1" dur="3s" repeatCount="indefinite"/>
</path></g>

<g fill="{GRAY}">
  <g stroke="{GREEN}" stroke-width="1.6" fill="none" stroke-linecap="round">
    <path d="M{c-84} 31 h4 l9 11 h5 M{c-84} 42 h4 l9 -11 h5"/>
    <path d="M{c-68} 28.5 l3 2.5 l-3 2.5 M{c-68} 39.5 l3 2.5 l-3 2.5"/>
  </g>
  <rect x="{c-46}" y="29" width="2.4" height="13" rx="1"/><path d="M{c-30} 29 L{c-42} 35.5 L{c-30} 42 Z"/>
  <circle cx="{c}" cy="35.5" r="17" fill="#fff"/>
  <rect x="{c-5.5}" y="29" width="3.6" height="13" rx="1" fill="#000"/><rect x="{c+1.9}" y="29" width="3.6" height="13" rx="1" fill="#000"/>
  <path d="M{c+30} 29 L{c+42} 35.5 L{c+30} 42 Z"/><rect x="{c+43.6}" y="29" width="2.4" height="13" rx="1"/>
  <g stroke="{GREEN}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="M{c+70} 38 v-3 a4 4 0 0 1 4 -4 h10 l-3 -3 M{c+90} 33 v3 a4 4 0 0 1 -4 4 h-10 l3 3"/>
  </g>
  <circle cx="{c+80}" cy="47" r="1.6" fill="{GREEN}"/>
</g>
<text x="{c-bw//2-10}" y="76" font-size="11" fill="{GRAY}" text-anchor="end">1:27</text>
<rect x="{c-bw//2}" y="71" width="{bw}" height="4" rx="2" fill="#4d4d4d"/>
<rect x="{c-bw//2}" y="71" width="30" height="4" rx="2" fill="{GREEN}">
  <animate attributeName="width" values="30;{bw-10};30" dur="48s" calcMode="spline" keySplines="0.3 0 0.7 1;0.7 0 0.3 1" repeatCount="indefinite"/>
</rect>
<circle cx="{knob_from}" cy="73" r="6" fill="#fff">
  <animate attributeName="cx" values="{knob_from};{knob_to};{knob_from}" dur="48s" calcMode="spline" keySplines="0.3 0 0.7 1;0.7 0 0.3 1" repeatCount="indefinite"/>
</circle>
<text x="{c+bw//2+8}" y="77" font-size="13" fill="{GRAY}">∞</text>

<g transform="translate(694 0)">
  {eq_bars(0, 50, n=6, scale=1.25, gap=4.6)}
  <path d="M0 68 h4 l5 -4 v12 l-5 -4 h-4 z" fill="{GREEN}"/>
  <text x="14" y="75" font-size="11" fill="{GREEN}" font-weight="600">Listening on ESA-ADB</text>
</g>
<rect width="{W}" height="{h}" rx="12" filter="url(#grain)"/>
'''
    save("now-playing.svg", body, h)


# ------------------------------------------------------------------ lyrics
LYRICS = [
    "Every new satellite wakes up",
    "with no labelled anomalies.",
    "So I train on one mission",
    "and listen to another.",
    "The model transfers.",
    "The settings don't.",
    "So I calibrate them",
    "without a single label.",
]


def lyrics():
    h = 300
    color = "#2b3f8f"
    lh, top = 46, 128           # line height; y of the active line
    n, d = len(LYRICS), 2.4
    T = n * d
    # group scroll: hold on each line, then glide to the next
    vals, kts, spl = ["0 0"], [0.0], []
    for i in range(n):
        hold_end = (i * d + 0.72 * d) / T
        nxt = 0 if i == n - 1 else -(i + 1) * lh
        vals += [f"0 {-i*lh}", f"0 {nxt}"]
        kts += [hold_end, (i + 1) * d / T]
        spl += ["0 0 1 1", "0.65 0 0.25 1"]
    scroll = (f'<animateTransform attributeName="transform" type="translate" values="{";".join(vals)}" '
              f'keyTimes="{";".join(f"{k:.4f}" for k in kts)}" calcMode="spline" keySplines="{";".join(spl)}" '
              f'dur="{T}s" repeatCount="indefinite"/>')
    lines = []
    f = 0.05
    for i, text in enumerate(LYRICS):
        s, e = (i * d) / T, ((i + 1) * d - 0.28 * d) / T
        if i == 0:
            v, k = "1;1;0.32;0.32;1", f"0;{e:.4f};{e+f:.4f};{1-f:.4f};1"
        else:
            s2 = max(s - 0.02, 0.001)
            e2 = min(e + f, 0.999)
            v, k = "0.32;0.32;1;1;0.32;0.32", f"0;{s2:.4f};{s2+0.03:.4f};{e:.4f};{e2:.4f};1"
        lines.append(
            f'<text x="36" y="{top + i*lh}" font-size="27" font-weight="800" letter-spacing="-0.6" fill="#fff" fill-opacity="0.32">{esc(text)}'
            f'<animate attributeName="fill-opacity" values="{v}" keyTimes="{k}" dur="{T}s" repeatCount="indefinite"/></text>')
    body = f'''
<defs>
  {grain(opacity=0.12)}
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
  <linearGradient id="topfade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="botfade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{color}" stop-opacity="0"/><stop offset="1" stop-color="{color}"/>
  </linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{h}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{h}" fill="{color}"/>
  <g filter="url(#blur)">
    <circle cx="700" cy="60" r="160" fill="#5b8cff" opacity="0.45">{drift(-50, 30, 20)}</circle>
    <circle cx="120" cy="300" r="170" fill="#1ED760" opacity="0.18">{drift(40, -30, 26, 3)}</circle>
  </g>
  <g>{scroll}
    {"".join(lines)}
  </g>
  <rect y="56" width="{W}" height="40" fill="url(#topfade)"/>
  <rect width="{W}" height="58" fill="{color}"/>
  <rect y="{h-70}" width="{W}" height="70" fill="url(#botfade)"/>
  <text x="36" y="42" font-size="17" font-weight="800" fill="#fff">Lyrics</text>
  <text x="{W-36}" y="42" font-size="11" fill="#fff" opacity="0.6" text-anchor="end">Cross-Mission Anomaly Detection</text>
  <rect width="{W}" height="{h}" filter="url(#grain)"/>
</g>
'''
    save("lyrics.svg", body, h)


# ------------------------------------------------------------------ tracklist
COLS = dict(num=30, art=58, title=116, stack=500, lang=806)


def popular_head():
    h = 86
    body = f'''
<rect width="{W}" height="{h}" rx="12" fill="{BG}"/>
<text x="22" y="42" font-size="25" font-weight="800" fill="#fff" letter-spacing="-0.6">Popular</text>
<g font-size="12" fill="{GRAY}">
  <text x="{COLS['num']}" y="74" text-anchor="middle">#</text>
  <text x="{COLS['title']}" y="74">Title</text>
  <text x="{COLS['stack']}" y="74">Stack</text>
  <text x="{COLS['lang']}" y="74" text-anchor="end">Language</text>
</g>
<rect x="16" y="84" width="{W-32}" height="1" fill="#2a2a2a"/>
'''
    save("popular.svg", body, h)


TRACKS = [
    ("Cross-Mission Anomaly Detection", "Can a detector trained on one satellite work on another?",
     "PyTorch · EVT · time series", "Python", "sat"),
    ("Sentinel-Response", "Flood maps from Sentinel-1 radar, alerts to first responders",
     "PyTorch · Earth Engine", "Jupyter", "flood"),
    ("FlightProof", "Tamper-evident drone flight logs, verifiable in the browser",
     "Solidity · Foundry · JS", "Solidity", "drone"),
    ("LandGuard", "Spotting illegal construction from Sentinel-1/2 imagery",
     "Python · Sentinel-1/2", "JavaScript", "land"),
    ("Cold-Mail", "LLM agent that drafts outreach; a human approves every send",
     "Node.js · PostgreSQL · Claude API", "JavaScript", "mail"),
]


def cover(kind, x, y, s=46):
    """Per-project album art."""
    clip = f'<clipPath id="cc"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="4"/></clipPath>'
    st = 'stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == "sat":
        return mini_cover(x, y, s, "m")
    if kind == "flood":
        art = (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="url(#c_flood)"/>'
               + "".join(f'<path d="M{x-4} {y+22+j*7} q6 -5 12 0 t12 0 t12 0 t12 0 t12 0" stroke="#bfe6ff" stroke-opacity="{0.9-j*0.22:.2f}" stroke-width="1.6" {st}/>' for j in range(4))
               + f'<path d="M{x+30} {y+6} a12 12 0 0 1 10 10 M{x+30} {y+11} a7 7 0 0 1 5 5" stroke="#fff" stroke-width="1.4" {st}/><circle cx="{x+30}" cy="{y+16}" r="1.6" fill="#fff"/>')
        defs = '<linearGradient id="c_flood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a2d55"/><stop offset="1" stop-color="#2a8fd6"/></linearGradient>'
    elif kind == "drone":
        art = (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="url(#c_drone)"/>'
               f'<path d="M{x+13} {y+15} L{x+33} {y+31} M{x+33} {y+15} L{x+13} {y+31}" stroke="#fff" stroke-width="2" {st}/>'
               + "".join(f'<ellipse cx="{x+a}" cy="{y+b}" rx="6.5" ry="2" fill="#fff" opacity="0.85"/>' for a, b in [(13, 14), (33, 14), (13, 30), (33, 30)])
               + f'<rect x="{x+19}" y="{y+19}" width="8" height="8" rx="2" fill="#ffd36b"/>'
               f'<path d="M{x+6} {y+41} h34" stroke="#fff" stroke-opacity="0.35" stroke-dasharray="2 3" {st}/>')
        defs = '<linearGradient id="c_drone" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a1145"/><stop offset="1" stop-color="#9b6bd1"/></linearGradient>'
    elif kind == "land":
        cells = ""
        rnd = random.Random(5)
        for i in range(4):
            for j in range(4):
                hot = (i, j) == (2, 1)
                cells += f'<rect x="{x+4+i*10.5:.1f}" y="{y+4+j*10.5:.1f}" width="8.5" height="8.5" rx="1" fill="{"#ff5a3c" if hot else "#f6e3c8"}" opacity="{1 if hot else rnd.uniform(0.25,0.6):.2f}"/>'
        art = (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="url(#c_land)"/>{cells}'
               f'<rect x="{x+23.5}" y="{y+13}" width="13.5" height="13.5" rx="2" fill="none" stroke="#fff" stroke-width="1.3"/>')
        defs = '<linearGradient id="c_land" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b1410"/><stop offset="1" stop-color="#b8432a"/></linearGradient>'
    else:  # mail
        art = (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="url(#c_mail)"/>'
               f'<rect x="{x+9}" y="{y+14}" width="28" height="19" rx="2.5" fill="#fff" opacity="0.95"/>'
               f'<path d="M{x+9.5} {y+15} L{x+23} {y+25} L{x+36.5} {y+15}" stroke="#b07a00" stroke-width="1.6" {st}/>'
               f'<path d="M{x+37} {y+6} l1.4 3.4 l3.4 1.4 l-3.4 1.4 l-1.4 3.4 l-1.4 -3.4 l-3.4 -1.4 l3.4 -1.4 z" fill="#fff"/>')
        defs = '<linearGradient id="c_mail" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5a3c00"/><stop offset="1" stop-color="#f0b429"/></linearGradient>'
    return f'<defs>{defs}{clip}</defs><g clip-path="url(#cc)">{art}<rect x="{x}" y="{y}" width="{s}" height="{s}" filter="url(#grain)"/></g>'


def track(i, title, desc, stack, lang, kind):
    h = 66
    active = i == 1
    num = (eq_bars(COLS['num'] - 8, 39, n=4, scale=1.0, gap=4.5) if active else
           f'<text x="{COLS["num"]}" y="38" font-size="15" fill="{GRAY}" text-anchor="middle">{i}</text>')
    hl = ""
    if active:
        hl = f'''<linearGradient id="hl" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#1ED760" stop-opacity="0.10"/><stop offset="0.6" stop-color="#1ED760" stop-opacity="0.02"/><stop offset="1" stop-color="#1ED760" stop-opacity="0"/></linearGradient>'''
    body = f'''
<defs>{grain(opacity=0.12)}{earth_defs("m")}{SAT_DEFS}{hl}</defs>
<g>{fade_in(0.08 * i, rise=6, dur=0.7)}
<rect width="{W}" height="{h}" rx="8" fill="{'#1d1d1d' if active else BG}"/>
{'<rect width="%d" height="%d" rx="8" fill="url(#hl)"/>' % (W, h) if active else ''}
{num}
{cover(kind, COLS['art'], 10)}
<text x="{COLS['title']}" y="30" font-size="15.5" font-weight="600" fill="{GREEN if active else '#fff'}">{esc(title)}</text>
<text x="{COLS['title']}" y="49" font-size="12.5" fill="{GRAY}">{esc(desc)}</text>
<text x="{COLS['stack']}" y="38" font-size="12.5" fill="{GRAY}">{esc(stack)}</text>
<text x="{COLS['lang']}" y="38" font-size="12.5" fill="{GRAY}" text-anchor="end">{esc(lang)}</text>
</g>
'''
    save(f"track-{i}.svg", body, h)


# ------------------------------------------------------------------ browse all
GENRES = [
    ("Deep Learning", "PyTorch · NumPy · pandas", "#E13300", "nn"),
    ("Remote Sensing", "Earth Engine · Sentinel-1/2", "#1E3264", "swath"),
    ("Time Series", "EVT · anomaly detection", "#148A08", "series"),
    ("Languages", "Python · C · JavaScript", "#8D67AB", "code"),
    ("Web3", "Solidity · Foundry", "#E8115B", "chain"),
    ("Backend", "Node.js · PostgreSQL", "#27856A", "db"),
    ("Toolbox", "Git · Linux · Jupyter", "#477D95", "term"),
    ("Now Learning", "ROS 2 · edge deployment", "#BA5D07", "ros"),
]


def motif(kind, x, y):
    """Motif drawn inside a 72x72 card whose top-left is (x,y)."""
    st = 'stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == "nn":
        L = [[(18, 22), (18, 50)], [(36, 14), (36, 36), (36, 58)], [(54, 36)]]
        lines = "".join(f'<line x1="{x+a[0]}" y1="{y+a[1]}" x2="{x+b[0]}" y2="{y+b[1]}" stroke="#fff" stroke-opacity="0.55" stroke-width="1.2"/>'
                        for l1, l2 in zip(L, L[1:]) for a in l1 for b in l2)
        nodes = "".join(f'<circle cx="{x+p[0]}" cy="{y+p[1]}" r="4.5" fill="#fff"/>' for l in L for p in l)
        return lines + nodes
    if kind == "swath":
        return (f'<path d="M{x+36} {y+10} L{x+14} {y+60} L{x+58} {y+60} Z" fill="#fff" fill-opacity="0.25"/>'
                + "".join(f'<line x1="{x+14}" y1="{y+40+k*7}" x2="{x+58}" y2="{y+40+k*7}" stroke="#fff" stroke-opacity="0.4"/>' for k in range(3))
                + f'<g transform="translate({x+36} {y+11})">{satellite(0.9, ping=False)}</g>')
    if kind == "series":
        return (f'<polyline points="{x+8},{y+46} {x+18},{y+42} {x+26},{y+48} {x+34},{y+40} {x+40},{y+14} {x+46},{y+44} {x+56},{y+38} {x+64},{y+44}" {st}/>'
                f'<circle cx="{x+40}" cy="{y+14}" r="5" fill="#ffd23f"/>')
    if kind == "code":
        return f'<text x="{x+36}" y="{y+46}" font-size="28" font-weight="900" fill="#fff" text-anchor="middle">&lt;/&gt;</text>'
    if kind == "chain":
        return (f'<rect x="{x+10}" y="{y+26}" width="30" height="18" rx="9" {st}/>'
                f'<rect x="{x+32}" y="{y+26}" width="30" height="18" rx="9" {st}/>')
    if kind == "db":
        return (f'<ellipse cx="{x+36}" cy="{y+18}" rx="18" ry="6" {st}/>'
                f'<path d="M{x+18} {y+18} v32 a18 6 0 0 0 36 0 v-32 M{x+18} {y+34} a18 6 0 0 0 36 0" {st}/>')
    if kind == "term":
        return (f'<rect x="{x+10}" y="{y+16}" width="52" height="40" rx="5" {st}/>'
                f'<path d="M{x+18} {y+30} l7 6 l-7 6" {st}/><line x1="{x+30}" y1="{y+44}" x2="{x+44}" y2="{y+44}" {st}/>')
    if kind == "ros":
        return "".join(f'<circle cx="{x+20+i*16}" cy="{y+20+j*16}" r="5.5" fill="#fff" opacity="{0.55 if (i+j)%2 else 1}"/>' for i in range(3) for j in range(3))
    return ""


def browse():
    tw, th, gap, top = 194, 110, 18, 60
    h = top + 2 * th + gap
    tiles = []
    for n, (name, sub, color, kind) in enumerate(GENRES):
        r, c = divmod(n, 4)
        x, y = c * (tw + gap), top + r * (th + gap)
        px, py = x + tw - 62, y + th - 64          # card position
        pcx, pcy = px + 36, py + 36
        tiles.append(f'''
<clipPath id="c{n}"><rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="9"/></clipPath>
<g clip-path="url(#c{n})">{fade_in(0.06 * n, rise=8, dur=0.7)}
  <rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="{color}"/>
  <rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="url(#sheen)"/>
  <g>
    <animateTransform attributeName="transform" type="rotate" values="24 {pcx} {pcy};30 {pcx} {pcy};24 {pcx} {pcy}"
      dur="{6 + n % 3}s" begin="{n * 0.4:.1f}s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    <rect x="{px}" y="{py}" width="72" height="72" rx="5" fill="#000" fill-opacity="0.28" filter="url(#cardshadow)"/>
    <rect x="{px}" y="{py}" width="72" height="72" rx="5" fill="url(#cardfill)"/>
    {motif(kind, px, py)}
  </g>
  <text x="{x+16}" y="{y+33}" font-size="19" font-weight="800" fill="#fff" letter-spacing="-0.4">{esc(name)}</text>
  <text x="{x+16}" y="{y+54}" font-size="11.5" fill="#fff" opacity="0.9">{esc(sub)}</text>
</g>''')
    body = f'''
<defs>
  {grain(opacity=0.13)}
  <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0.14"/><stop offset="0.5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.18"/>
  </linearGradient>
  <linearGradient id="cardfill" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#000" stop-opacity="0.18"/><stop offset="1" stop-color="#000" stop-opacity="0.38"/>
  </linearGradient>
  <filter id="cardshadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="-4" dy="6" stdDeviation="6" flood-color="#000" flood-opacity="0.35"/></filter>
</defs>
<rect width="{W}" height="{h}" rx="12" fill="{BG}"/>
<text x="4" y="38" font-size="25" font-weight="800" fill="#fff" letter-spacing="-0.6">Browse all</text>
{"".join(tiles)}
<rect y="{top}" width="{W}" height="{h-top}" filter="url(#grain)"/>
'''
    save("browse.svg", body, h)


# ------------------------------------------------------------------ wrapped
def wrapped():
    h = 340
    import math
    pts = []
    for k in range(32):
        r = 86 if k % 2 == 0 else 62
        a = math.pi * k / 16
        pts.append(f"{r*math.cos(a):.1f},{r*math.sin(a):.1f}")
    star = " ".join(pts)
    stat = lambda x, y, label, value, sub, size=26: f'''
  <text x="{x}" y="{y}" font-size="12" opacity="0.7" letter-spacing="0.4">{label}</text>
  <text x="{x}" y="{y+30}" font-size="{size}" font-weight="900" letter-spacing="-0.8">{value}</text>
  <text x="{x}" y="{y+50}" font-size="12" opacity="0.7">{sub}</text>'''
    body = f'''
<defs>
  {grain(opacity=0.16)}
  <clipPath id="frame"><rect width="{W}" height="{h}" rx="14"/></clipPath>
  <linearGradient id="bgw" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#2a0f4f"/><stop offset="1" stop-color="#140726"/>
  </linearGradient>
</defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{h}" fill="url(#bgw)"/>

  <circle cx="735" cy="95" r="125" fill="#c5f74f">{drift(-10, 12, 9)}</circle>
  <g transform="translate(690 190)">
    <polygon points="{star}" fill="#ff5ec4">
      <animateTransform attributeName="transform" type="rotate" values="0;360" dur="40s" repeatCount="indefinite"/>
    </polygon>
  </g>
  <circle cx="610" cy="45" r="26" fill="none" stroke="#ffd23f" stroke-width="10">{drift(8, 14, 7, 1)}</circle>
  <circle cx="800" cy="292" r="44" fill="#ff7a29">{drift(-12, -10, 8, 2)}</circle>
  <path d="M560 340 q30 -40 60 0 t60 0 t60 0 t60 0 t60 0" fill="none" stroke="#7dd3fc" stroke-width="9" stroke-linecap="round">
    <animateTransform attributeName="transform" type="translate" values="0 0;-60 0" dur="5s" repeatCount="indefinite"/>
  </path>

  <g>{fade_in(0.1)}
    <text x="34" y="54" font-size="13" font-weight="700" fill="#fff" letter-spacing="3" opacity="0.85">YOUR 2026</text>
  </g>
  <g>{fade_in(0.25, rise=16)}
    <text x="34" y="112" font-size="62" font-weight="900" letter-spacing="-3" fill="none" stroke="#c5f74f" stroke-width="1.6" transform="translate(5 5)">Wrapped</text>
    <text x="34" y="112" font-size="62" font-weight="900" letter-spacing="-3" fill="#fff">Wrapped</text>
  </g>
  <g fill="#fff">
    <g>{fade_in(0.5)}{stat(36, 164, "Top genre", "Python", "notebooks on repeat")}</g>
    <g>{fade_in(0.62)}{stat(250, 164, "Top track", "esa-adb-cross-mission", "most commits this year", size=22)}</g>
  </g>
  <g fill="#fff">
    <g>{fade_in(0.74)}{stat(36, 256, "Contributions", "71", "in 2026")}</g>
    <g>{fade_in(0.86)}{stat(250, 256, "Public repos", "11", "and counting")}</g>
  </g>
  <rect width="{W}" height="{h}" filter="url(#grain)"/>
</g>
'''
    save("wrapped.svg", body, h)


if __name__ == "__main__":
    header(); now_playing(); lyrics(); popular_head()
    for i, t in enumerate(TRACKS, 1):
        track(i, *t)
    browse(); wrapped()
    print("ok")
