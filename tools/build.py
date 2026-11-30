"""Builds the profile README assets: the tool wall header with its helicopter loop, and the link buttons.

Usage:
    python3 -m venv .venv && .venv/bin/pip install fonttools brotli
    .venv/bin/python tools/build.py

Writes assets/header.svg and assets/button-*.svg. The fonts are downloaded once into
tools/.fonts, then subsetted and embedded, because an SVG shown as an image cannot load
external files. The output is deterministic: same script, same SVGs.
"""
import base64
import io
import math
import random
import urllib.request
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "tools" / ".fonts"
OUT = ROOT / "assets"

ASCII = "".join(chr(c) for c in range(0x20, 0x7F))
STENCIL = "big-shoulders-stencil-latin-wght-normal.woff2"
B500 = "barlow-latin-500-normal.woff2"
B600 = "barlow-latin-600-normal.woff2"
B700 = "barlow-latin-700-normal.woff2"

FONT_URLS = {
    STENCIL: "https://cdn.jsdelivr.net/npm/@fontsource-variable/big-shoulders-stencil@5.2.5/files/" + STENCIL,
    B500: "https://cdn.jsdelivr.net/npm/@fontsource/barlow@5.2.5/files/" + B500,
    B600: "https://cdn.jsdelivr.net/npm/@fontsource/barlow@5.2.5/files/" + B600,
    B700: "https://cdn.jsdelivr.net/npm/@fontsource/barlow@5.2.5/files/" + B700,
}
FONTS.mkdir(parents=True, exist_ok=True)
for name, url in FONT_URLS.items():
    if not (FONTS / name).exists():
        urllib.request.urlretrieve(url, FONTS / name)

C = dict(
    wall="#2e4a3d", board="#3b5a4b", hole="#1d3128", paint="#eef1e8",
    paint_soft="#b9c8bc", tape="#161a18", tape_ink="#f2f3ef", signal="#f2c230",
    signal_ink="#1a1a12", paper="#f6f6f2", ink_soft="#4c5650", steel="#a9b0b3",
)


def embed(name, text=ASCII):
    # A fresh timestamp would change the embedded font, and so every SVG, on each build.
    font = TTFont(FONTS / name, recalcTimestamp=False)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def face(family, weight, name, text=ASCII):
    return (f'@font-face {{ font-family: "{family}"; font-weight: {weight}; '
            f'src: url(data:font/woff2;base64,{embed(name, text)}) format("woff2"); }}')


def text_width(name, text, size, tracking_em=0.0):
    font = TTFont(FONTS / name)
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    upm = font["head"].unitsPerEm
    adv = sum(hmtx[cmap[ord(ch)]][0] for ch in text)
    return adv / upm * size + tracking_em * size * len(text)


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def polygon(points):
    return "M" + " L".join(f"{n(x)},{n(y)}" for x, y in points) + " Z"


def ragged(rng, count, r_lo, r_hi, alt=None):
    pts = []
    for i in range(count):
        a = 2 * math.pi * i / count + rng.uniform(-0.12, 0.12)
        lo, hi = alt if (alt and i % 2) else (r_lo, r_hi)
        r = rng.uniform(lo, hi)
        pts.append((r * math.cos(a), r * math.sin(a)))
    return polygon(pts)



P = 24
PX, PY, PW, PH = 688, 32, P * 23, P * 19
status = "OPEN TO NEW OPPORTUNITIES"
status_size = 19
tape_w = round(14 + 14 + 12 + text_width(B600, status, status_size, 0.09) + 12)


def handheld_path(x, y, w, h, r):
    return f"M{x},{y} H{x + w} V{y + h - r} A{r},{r} 0 0 1 {x + w - r},{y + h} H{x} Z"


def peg(cx, cy):
    return f'<circle class="peg" cx="{cx}" cy="{cy}" r="4.5" fill="{C["steel"]}"/>'


OBJECTS = [
    dict(  # browser
        outline='<rect class="ol" pathLength="1" x="712" y="88" width="320" height="216" rx="3"/>',
        body=f'''
      <rect x="720" y="96" width="304" height="200" rx="2" fill="{C["tape"]}"/>
      <rect x="720" y="96" width="304" height="26" rx="2" fill="{C["paper"]}"/>
      <rect x="720" y="114" width="304" height="8" fill="{C["paper"]}"/>
      <circle cx="734" cy="109" r="4" fill="{C["ink_soft"]}"/>
      <circle cx="748" cy="109" r="4" fill="{C["ink_soft"]}"/>
      <circle cx="762" cy="109" r="4" fill="{C["ink_soft"]}"/>
      <rect x="738" y="142" width="150" height="18" fill="{C["paint"]}"/>
      <rect x="738" y="170" width="208" height="8" fill="{C["paint_soft"]}"/>
      <rect x="738" y="186" width="176" height="8" fill="{C["paint_soft"]}"/>
      <rect x="738" y="212" width="78" height="26" rx="2" fill="{C["signal"]}"/>
      <rect x="826" y="212" width="78" height="26" rx="2" fill="{C["board"]}"/>
      <rect x="738" y="256" width="84" height="24" fill="{C["board"]}"/>
      <rect x="832" y="256" width="84" height="24" fill="{C["board"]}"/>
      <rect x="926" y="256" width="84" height="24" fill="{C["board"]}"/>''',
        pegs=peg(756, 132) + peg(988, 132),
    ),
    dict(  # phone
        outline='<rect class="ol" pathLength="1" x="1072" y="88" width="144" height="248" rx="34"/>',
        body=f'''
      <rect x="1080" y="96" width="128" height="232" rx="28" fill="{C["tape"]}"/>
      <rect x="1124" y="108" width="40" height="8" rx="4" fill="{C["hole"]}"/>
      <rect x="1096" y="140" width="96" height="56" rx="4" fill="{C["board"]}"/>
      <rect x="1096" y="208" width="72" height="8" fill="{C["paint_soft"]}"/>
      <rect x="1096" y="224" width="56" height="8" fill="{C["paint_soft"]}"/>
      <rect x="1096" y="248" width="96" height="28" rx="2" fill="{C["paint"]}"/>
      <rect x="1124" y="308" width="40" height="5" rx="2.5" fill="{C["ink_soft"]}"/>''',
        pegs=peg(1144, 128),
    ),
    dict(  # dart rig
        outline='<circle class="ol" pathLength="1" cx="784" cy="416" r="62"/>',
        body=f'''
      <circle cx="784" cy="416" r="54" fill="{C["tape"]}"/>
      <circle cx="784" cy="416" r="40" fill="none" stroke="{C["steel"]}" stroke-width="2"/>
      <circle cx="784" cy="416" r="24" fill="none" stroke="{C["steel"]}" stroke-width="2"/>
      <circle cx="784" cy="416" r="7" fill="{C["paint"]}"/>''',
        pegs=peg(784, 374),
    ),
    dict(  # handheld
        outline=f'<path class="ol" pathLength="1" d="{handheld_path(872, 356, 120, 120, 40)}"/>',
        body=f'''
      <path d="{handheld_path(880, 364, 104, 104, 32)}" fill="{C["tape"]}"/>
      <rect x="892" y="380" width="80" height="44" rx="2" fill="{C["board"]}"/>
      <rect x="896" y="438" width="18" height="6" fill="{C["steel"]}"/>
      <rect x="902" y="432" width="6" height="18" fill="{C["steel"]}"/>
      <circle cx="950" cy="444" r="5" fill="{C["steel"]}"/>
      <circle cx="962" cy="436" r="5" fill="{C["steel"]}"/>''',
        pegs=peg(896, 372) + peg(968, 372),
    ),
]

# CSS in an <img> SVG has no randomness, so the "random" rounds are drawn once here
# with a fixed seed and baked into one long cycle that loops.

rng = random.Random(1409)
LOOP_START = 4.0
COUNTS = [5, 3, 7, 4, 6]
MUZZLE = (-77, 14)
SHOT_PITCH = 12
RESET_STAGGER = 0.07

EASE_IN_HALF = "cubic-bezier(.45,0,.75,.55)"
EASE_OUT_HALF = "cubic-bezier(.25,.45,.55,1)"
EASE_OUT = "cubic-bezier(.16,1,.3,1)"
EASE_EXIT = "cubic-bezier(.5,0,.85,.45)"


def sample_target():
    o = rng.choices(range(4), [0.4, 0.25, 0.2, 0.15])[0]
    if o == 0:
        return o, rng.uniform(744, 1000), rng.uniform(138, 280)
    if o == 1:
        return o, rng.uniform(1100, 1188), rng.uniform(146, 306)
    if o == 2:
        a, r = rng.uniform(0, 2 * math.pi), 36 * math.sqrt(rng.random())
        return o, 784 + r * math.cos(a), 416 + r * math.sin(a)
    return o, rng.uniform(898, 966), rng.uniform(384, 452)


def muzzle_world(x, y, a, s):
    th = math.radians(a)
    px, py = MUZZLE[0] * s, MUZZLE[1]
    return x + px * math.cos(th) - py * math.sin(th), y + px * math.sin(th) + py * math.cos(th)


stops, shots, resets = [], [], []
entry_ys = [rng.uniform(70, 170) for _ in COUNTS]
t = 0.0
for k, count in enumerate(COUNTS):
    x, y, s = 1400.0, entry_ys[k], 1
    stops.append(dict(t=t, x=x, y=y, a=0, s=1, ease=EASE_IN_HALF))
    placed = []
    for i in range(count):
        while True:
            o, tx, ty = sample_target()
            if all(math.dist((tx, ty), (p[1], p[2])) > 36 for p in placed):
                break
        placed.append((o, tx, ty))
        dx, dy = rng.uniform(105, 150), rng.uniform(-115, -75)
        cy = max(58.0, ty + dy)
        # Hover beside the target on the side with room, nose towards it.
        cx, ns = (tx + dx, 1) if tx + dx <= 1165 else (tx - dx, -1)
        dur = min(1.0, max(0.5, math.dist((x, y), (cx, cy)) / 520 + 0.25))
        if ns != s:
            tilt, ms = 0, 0
        else:
            tilt, ms = -10 * s * max(-1, min(1, (cx - x) * -s / 150)), s
        stops.append(dict(t=t + dur / 2, x=(x + cx) / 2, y=(y + cy) / 2 - 6, a=tilt, s=ms, ease=EASE_OUT_HALF))
        t += dur
        stops.append(dict(t=t, x=cx, y=cy, a=0, s=ns, ease="ease-out"))
        a_shot = -SHOT_PITCH * ns
        t += 0.16
        stops.append(dict(t=t, x=cx, y=cy, a=a_shot, s=ns, ease="linear"))
        mx, my = muzzle_world(cx, cy, a_shot, ns)
        shots.append(dict(obj=o, x=tx, y=ty, mx=mx, my=my, shot=t + 0.04, round=k))
        t += 0.34
        stops.append(dict(t=t, x=cx, y=cy, a=a_shot, s=ns, ease=EASE_IN_HALF))
        x, y, s = cx, cy, ns
    # Fly off over the top, nose first.
    stops[-1]["ease"] = EASE_EXIT
    ex = x - 240 * s
    t_exit = t + 0.95
    stops.append(dict(t=t_exit, x=ex, y=-110, a=-14 * s, s=s, ease="linear"))
    R = shots[-1]["shot"] + 1.7
    resets.append(R)
    for sh in shots:
        if sh["round"] == k:
            sh["off"] = R + 0.35 + sh["obj"] * RESET_STAGGER
    # Park off screen (top, then right edge) for the next entry.
    nxt = entry_ys[(k + 1) % len(COUNTS)]
    stops.append(dict(t=R, x=ex, y=-110, a=-14 * s, s=s, ease="linear"))
    stops.append(dict(t=R + 0.4, x=1400, y=-110, a=0, s=1, ease="linear"))
    stops.append(dict(t=R + 0.6, x=1400, y=nxt, a=0, s=1, ease="linear"))
    t = R + 1.1 + 0.7
T = t
stops.append(dict(t=T, x=1400, y=entry_ys[0], a=0, s=1, ease="linear"))


def pc(sec):
    return f"{sec / T * 100:.4f}"


heli_kf = "\n".join(
    f'  {pc(st["t"])}% {{ transform: translate({n(st["x"])}px, {n(st["y"])}px) rotate({n(st["a"])}deg) '
    f'scale({n(st["s"])}, 1); animation-timing-function: {st["ease"]}; }}'
    for st in stops
)

rst_kf = ["  0% { transform: translateY(0); opacity: 1; }"]
for R in resets:
    rst_kf += [
        f"  {pc(R)}% {{ transform: translateY(0); opacity: 1; animation-timing-function: cubic-bezier(.5,0,.9,.5); }}",
        f"  {pc(R + .25)}% {{ transform: translateY(-18px); opacity: 0; animation-timing-function: linear; }}",
        f"  {pc(R + .45)}% {{ transform: translateY(-26px); opacity: 0; animation-timing-function: {EASE_OUT}; }}",
        f"  {pc(R + 1.1)}% {{ transform: translateY(0); opacity: 1; }}",
    ]
rst_kf.append("  100% { transform: translateY(0); opacity: 1; }")
rst_kf = "\n".join(rst_kf)

hole_kf, hole_els = [], {i: [] for i in range(4)}
for j, sh in enumerate(shots):
    life = sh["off"] - sh["shot"]
    hole_kf.append(
        f"@keyframes h{j} {{ 0% {{ opacity: 1; transform: scale(.2); }} {pc(.12)}% {{ transform: scale(1); }} "
        f"{pc(life)}% {{ opacity: 1; transform: scale(1); }} {pc(life + .01)}% {{ opacity: 0; transform: scale(1); }} "
        f"100% {{ opacity: 0; transform: scale(1); }} }}"
    )
    cracks = []
    for _ in range(3):
        a = rng.uniform(0, 2 * math.pi)
        r0, r1 = 11, 11 + rng.uniform(5, 11)
        cracks.append(f"M{n(r0 * math.cos(a))},{n(r0 * math.sin(a))} L{n(r1 * math.cos(a))},{n(r1 * math.sin(a))}")
    hole_els[sh["obj"]].append(
        f'<g transform="translate({n(sh["x"])} {n(sh["y"])}) rotate({rng.randint(0, 359)})">'
        f'<g class="hole" style="animation: h{j} {n(T)}s linear {n(LOOP_START + sh["shot"])}s infinite">'
        f'<path d="{ragged(rng, 12, 11, 15, alt=(7.5, 9))}" fill="{C["paint"]}"/>'
        f'<path d="{"".join(cracks)}" stroke="{C["paint"]}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<path d="{ragged(rng, 10, 5.5, 7.5)}" fill="{C["board"]}"/>'
        f"</g></g>"
    )

# Confetti: a shared set of trajectories, each burst picks its own mix.
TRAJ = 24
traj_kf = []
for k in range(TRAJ):
    ang = math.radians(rng.uniform(-155, -25))
    v = rng.uniform(240, 430)
    vx, vy = v * math.cos(ang), v * math.sin(ang)
    dur = rng.uniform(1.2, 1.7)
    spin = rng.uniform(-720, 720)
    phase = rng.uniform(0, 2 * math.pi)
    drag, fall = 3.0, 110
    lines = []
    for i in range(9):
        tt = dur * i / 8
        px = vx * (1 - math.exp(-drag * tt)) / drag + 6 * math.sin(tt * 12 + phase) * min(1, tt * 4)
        py = fall * tt + (vy - fall) * (1 - math.exp(-drag * tt)) / drag
        op = 1 if tt < dur * 0.65 else max(0, 1 - (tt - dur * 0.65) / (dur * 0.35))
        lines.append(f"{pc(tt)}% {{ transform: translate({n(px)}px, {n(py)}px) rotate({n(spin * tt)}deg); opacity: {n(op)}; }}")
    lines.append("100% { opacity: 0; }")
    traj_kf.append(f"@keyframes c{k} {{ {' '.join(lines)} }}")

confetti, tracers = [], []
for sh in shots:
    delay = n(LOOP_START + sh["shot"])
    parts = []
    for k in rng.sample(range(TRAJ), 20):
        color = rng.choices([C["signal"], C["paint"], C["steel"]], [0.4, 0.35, 0.25])[0]
        style = f'style="animation: c{k} {n(T)}s linear {delay}s infinite"'
        if rng.random() < 0.7:
            parts.append(f'<rect class="cf" x="-5" y="-2.5" width="10" height="5" fill="{color}" {style}/>')
        else:
            parts.append(f'<circle class="cf" r="3.4" fill="{color}" {style}/>')
    sx = rng.choice([1, -1])
    confetti.append(
        f'<g transform="translate({n(sh["x"])} {n(sh["y"])}) rotate({rng.randint(-25, 25)}) scale({sx} 1)">'
        + "".join(parts) + "</g>"
    )
    flash = ragged(rng, 10, 8, 10, alt=(3, 4))
    tracers.append(
        f'<g class="tr" style="animation-delay: {n(LOOP_START + sh["shot"] - 0.04)}s">'
        f'<line x1="{n(sh["mx"])}" y1="{n(sh["my"])}" x2="{n(sh["x"])}" y2="{n(sh["y"])}" '
        f'stroke="{C["paint"]}" stroke-width="2.5" stroke-linecap="round"/>'
        f'<path transform="translate({n(sh["mx"])} {n(sh["my"])})" d="{flash}" fill="{C["paint"]}"/></g>'
    )

HELI = f'''
<g class="heli"><g class="bob">
  <path d="M30,-9 L106,-13 L106,-3 L30,7 Z" fill="{C["signal"]}"/>
  <path d="M98,-13 L108,-32 L115,-32 L112,-3 Z" fill="{C["signal"]}"/>
  <circle class="nav" cx="112" cy="-30" r="3" fill="{C["paint"]}"/>
  <g transform="translate(110 -7)"><g class="trotor">
    <rect x="-1.5" y="-11" width="3" height="22" rx="1.5" fill="{C["steel"]}"/>
    <rect x="-11" y="-1.5" width="22" height="3" rx="1.5" fill="{C["steel"]}"/>
  </g></g>
  <path d="M-30,20 L-34,34 M18,20 L22,34" stroke="{C["steel"]}" stroke-width="3" fill="none"/>
  <path d="M-60,29 Q-58,34 -50,34 H38" stroke="{C["steel"]}" stroke-width="3" stroke-linecap="round" fill="none"/>
  <rect x="-77" y="11" width="26" height="6" rx="1" fill="{C["steel"]}"/>
  <path d="M-62,4 C-62,-14 -44,-24 -18,-24 H16 C34,-24 44,-14 44,0 C44,14 34,22 16,22 H-46 C-56,22 -62,15 -62,4 Z" fill="{C["signal"]}"/>
  <path d="M-57,1 C-55,-11 -44,-19 -26,-19 H-20 V1 Z" fill="{C["signal_ink"]}"/>
  <rect x="-10" y="-5" width="34" height="4" fill="{C["signal_ink"]}"/>
  <rect x="-3" y="-33" width="6" height="10" fill="{C["signal_ink"]}"/>
  <g transform="translate(0 -34)"><g class="rotor">
    <rect x="-86" y="-2.5" width="172" height="5" rx="2.5" fill="{C["steel"]}"/>
  </g></g>
  <circle cx="0" cy="-34" r="4.5" fill="{C["signal_ink"]}"/>
</g></g>'''

objects_markup = "".join(
    f'''
<g class="rst" style="animation-delay: {n(LOOP_START + i * RESET_STAGGER)}s">
  <g class="drop d{i}">{o["body"]}
  </g>
  {"".join(hole_els[i])}
</g>'''
    for i, o in enumerate(OBJECTS)
)

header = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 520" width="1280" height="520" role="img" aria-labelledby="t d">
<title id="t">Maxim Claeys</title>
<desc id="d">Full-stack developer, based near Ghent, Belgium. Open to new opportunities.</desc>
<style>
{face("BSS", "100 900", STENCIL)}
{face("Barlow", 500, B500)}
{face("Barlow", 600, B600)}

.stencil {{ font-family: "BSS", "Arial Narrow", sans-serif; text-transform: uppercase; }}
.grotesk {{ font-family: "Barlow", "Segoe UI", system-ui, sans-serif; }}
.ol {{ fill: none; stroke: {C["paint"]}; stroke-width: 3; stroke-dasharray: 1; }}

/* Every resting style is the final frame, so with animations off the header is complete and the helicopter stays away. */
.cover {{ transform-box: fill-box; transform-origin: right; transform: scaleX(0); fill: {C["wall"]}; }}
.c1 {{ animation: reveal .5s cubic-bezier(.16,1,.3,1) .1s backwards; }}
.c2 {{ animation: reveal .8s cubic-bezier(.65,0,.35,1) .35s backwards; }}
.c3 {{ animation: reveal .8s cubic-bezier(.65,0,.35,1) .55s backwards; }}
.c4 {{ animation: reveal .7s cubic-bezier(.16,1,.3,1) 1.05s backwards; }}
@keyframes reveal {{ from {{ transform: scaleX(1); }} }}

.o0 {{ animation: paint 1.1s cubic-bezier(.65,0,.35,1) .7s backwards; }}
.o1 {{ animation: paint 1.1s cubic-bezier(.65,0,.35,1) .9s backwards; }}
.o2 {{ animation: paint 1.1s cubic-bezier(.65,0,.35,1) 1.1s backwards; }}
.o3 {{ animation: paint 1.1s cubic-bezier(.65,0,.35,1) 1.3s backwards; }}
.o4 {{ animation: paint 1.1s cubic-bezier(.65,0,.35,1) 1.5s backwards; }}
@keyframes paint {{ from {{ stroke-dashoffset: 1; }} }}

.zone {{ animation: fade .6s ease-out 1s backwards; }}
@keyframes fade {{ from {{ opacity: 0; }} }}

.peg {{ transform-box: fill-box; transform-origin: center; animation: pop .35s cubic-bezier(.34,1.56,.64,1) 1.6s backwards; }}
@keyframes pop {{ from {{ transform: scale(0); }} }}

.d0 {{ animation: drop .7s cubic-bezier(.16,1,.3,1) 1.9s backwards; }}
.d1 {{ animation: drop .7s cubic-bezier(.16,1,.3,1) 2.05s backwards; }}
.d2 {{ animation: drop .7s cubic-bezier(.16,1,.3,1) 2.2s backwards; }}
.d3 {{ animation: drop .7s cubic-bezier(.16,1,.3,1) 2.35s backwards; }}
@keyframes drop {{ from {{ transform: translateY(-22px); opacity: 0; }} }}

.lamp {{ animation: lamp 2.4s steps(1, end) 2.8s infinite; }}
@keyframes lamp {{ 0%, 70% {{ fill: {C["signal"]}; }} 71%, 100% {{ fill: {C["hole"]}; }} }}

/* Helicopter loop: one {n(T)}s cycle of {len(COUNTS)} rounds, then the wall is re-hung. */
.heli {{ transform-box: view-box; transform-origin: 0 0; transform: translate(1400px, -200px);
  animation: heli {n(T)}s linear {n(LOOP_START)}s infinite backwards; }}
@keyframes heli {{
{heli_kf}
}}
.bob {{ animation: bob 1.1s ease-in-out infinite alternate; }}
@keyframes bob {{ to {{ transform: translateY(4px); }} }}
.rotor {{ transform-box: fill-box; transform-origin: center; animation: rotor .14s linear infinite; }}
@keyframes rotor {{ 50% {{ transform: scaleX(.1); }} }}
.trotor {{ transform-box: fill-box; transform-origin: center; animation: spin .2s linear infinite; }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}
.nav {{ animation: nav 1s steps(1, end) infinite; }}
@keyframes nav {{ 50% {{ fill: {C["hole"]}; }} }}

.rst {{ animation: rst {n(T)}s linear infinite; }}
@keyframes rst {{
{rst_kf}
}}
.hole {{ opacity: 0; transform-box: fill-box; transform-origin: center; }}
{chr(10).join(hole_kf)}
.tr {{ opacity: 0; animation: flash {n(T)}s linear infinite; }}
@keyframes flash {{ 0% {{ opacity: 1; }} {pc(.08)}% {{ opacity: 1; }} {pc(.13)}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
.cf {{ opacity: 0; transform-box: fill-box; transform-origin: center; }}
{chr(10).join(traj_kf)}

@media (prefers-reduced-motion: reduce) {{
  * {{ animation: none !important; }}
}}
</style>
<defs>
  <pattern id="holes" width="{P}" height="{P}" patternUnits="userSpaceOnUse" x="{PX}" y="{PY}">
    <rect width="{P}" height="{P}" fill="{C["board"]}"/>
    <circle cx="{P / 2}" cy="{P / 2}" r="2.6" fill="{C["hole"]}"/>
  </pattern>
</defs>

<rect width="1280" height="520" fill="{C["wall"]}"/>

<g>
  <rect x="64" y="72" width="{tape_w}" height="38" rx="2" fill="{C["tape"]}"/>
  <circle class="lamp" cx="85" cy="91" r="6.5" fill="{C["signal"]}"/>
  <text class="grotesk" x="104" y="97.5" font-size="{status_size}" font-weight="600" letter-spacing="{0.09 * status_size:.2f}" fill="{C["tape_ink"]}">{status}</text>
  <rect class="cover c1" x="60" y="68" width="{tape_w + 8}" height="46"/>
</g>
<g class="stencil" font-weight="800" font-size="160" fill="{C["paint"]}">
  <text x="58" y="262">Maxim</text>
  <rect class="cover c2" x="40" y="130" width="620" height="146"/>
  <text x="58" y="400">Claeys</text>
  <rect class="cover c3" x="40" y="268" width="620" height="146"/>
</g>
<g>
  <text class="grotesk" x="66" y="456" font-size="27" font-weight="500" fill="{C["paint_soft"]}">Full-stack developer, based near Ghent, Belgium</text>
  <rect class="cover c4" x="56" y="426" width="620" height="44"/>
</g>

<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="url(#holes)"/>
<g class="stencil zone" font-weight="700" font-size="24" fill="{C["paint"]}" letter-spacing="1">
  <text x="712" y="74">Web</text>
  <text x="1072" y="74">Mobile</text>
  <text x="712" y="340">Hardware</text>
</g>
{"".join(o["outline"].replace('class="ol"', f'class="ol o{i}"') for i, o in enumerate(OBJECTS))}
<rect class="ol o4" pathLength="1" x="1024" y="368" width="192" height="104" rx="3"/>
<g class="stencil zone" font-weight="700" font-size="19" fill="{C["paint_soft"]}" text-anchor="middle" letter-spacing="1">
  <text x="1120" y="414">Private</text>
  <text x="1120" y="438">client work</text>
</g>
{objects_markup}
{"".join(o["pegs"] for o in OBJECTS)}
{"".join(tracers)}
{"".join(confetti)}
{HELI}
</svg>
'''



def icon(kind, x, y, ink, plate):
    if kind == "arrow":
        return (f'<path d="M{x + 2},{y + 14} L{x + 14},{y + 2} M{x + 5},{y + 2} H{x + 14} V{y + 11}" '
                f'stroke="{ink}" stroke-width="2.6" stroke-linecap="square" fill="none"/>')
    if kind == "linkedin":
        return (f'<g transform="translate({x} {y})"><rect width="16" height="16" rx="3" fill="{ink}"/>'
                f'<rect x="3" y="6.4" width="2.5" height="6.6" fill="{plate}"/>'
                f'<circle cx="4.25" cy="3.9" r="1.5" fill="{plate}"/>'
                f'<path d="M7,6.4 H9.4 V7.5 C9.9,6.7 10.8,6.2 11.9,6.2 C13.8,6.2 14.4,7.5 14.4,9.4 V13 H11.9 V9.8 '
                f'C11.9,8.9 11.6,8.4 10.9,8.4 C10.1,8.4 9.5,9 9.5,9.9 V13 H7 Z" fill="{plate}"/></g>')
    return (f'<g transform="translate({x} {y + 1.5})" fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round">'
            f'<rect x="1" y="1" width="14" height="11" rx="1"/><path d="M1.5,2 L8,7.5 L14.5,2"/></g>')


def button(label, kind, primary, idx):
    size, track = 17, 0.09
    tw = text_width(B700, label, size, track) - track * size
    pad, icon_w, gap = 18, 16, 10
    plate_w = round(pad + icon_w + gap + tw + pad)
    frame = 9.5
    px = frame + 5.5
    W, H = round(px * 2 + plate_w), 70
    plate, ink = (C["signal"], C["signal_ink"]) if primary else (C["tape"], C["tape_ink"])
    ix = px + pad
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label.title()}">
<style>
{face("Barlow", 700, B700, label)}
.plate {{ animation: settle .6s cubic-bezier(.16,1,.3,1) {n(2.6 + idx * 0.12)}s backwards; }}
@keyframes settle {{ from {{ transform: translate(-5px, -5px); opacity: 0; }} }}
.lift {{ animation: lift 7s cubic-bezier(.16,1,.3,1) {n(4 + idx * 0.25)}s infinite; }}
@keyframes lift {{ 0%, 86%, 100% {{ transform: translate(0, 0); }} 89%, 95% {{ transform: translate(-5px, -5px); }} }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<rect width="{W}" height="{H}" fill="{C["wall"]}"/>
<rect x="{frame}" y="{frame}" width="{W - 2 * frame}" height="{H - 2 * frame}" rx="3" fill="none" stroke="{C["paint"]}" stroke-width="3"/>
<g class="lift"><g class="plate">
  <rect x="{px}" y="{px}" width="{plate_w}" height="{H - 2 * px}" rx="2" fill="{plate}"/>
  {icon(kind, ix, 27, ink, plate)}
  <text x="{n(ix + icon_w + gap)}" y="41" font-family="Barlow, 'Segoe UI', system-ui, sans-serif" font-size="{size}" font-weight="700" letter-spacing="{n(track * size)}" fill="{ink}">{label}</text>
</g></g>
</svg>
'''


OUT.mkdir(parents=True, exist_ok=True)
(OUT / "header.svg").write_text(header)
for idx, (label, kind, primary) in enumerate([("PORTFOLIO", "arrow", True), ("LINKEDIN", "linkedin", False), ("EMAIL", "mail", False)]):
    (OUT / f"button-{label.lower()}.svg").write_text(button(label, kind, primary, idx))
for f in sorted(OUT.glob("*.svg")):
    print(f"{f.name}: {f.stat().st_size / 1024:.1f} KB")
print(f"cycle {T:.1f}s, {len(shots)} shots, rounds {COUNTS}")
