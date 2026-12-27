"""Builds the README graphics. Usage: python3 build.py <folder with Overpass woff2 files>
Text is outlined, so it looks the same on every device. Trajectory: KITTI 05, rotation-weighted KISS-SLAM,
exported from docs/figures/traj_seq05.pdf in yassinmtibaa/lidar-loop-closure-weighting."""
import json, math, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

here = Path(__file__).parent
F = {w: TTFont(f'{sys.argv[1]}/overpass-latin-{w}-normal.woff2') for w in (400, 600, 800)}

def text(s, x, y, size, w=400, fill='', anchor='start'):
    f = F[w]; gs = f.getGlyphSet(); cm = f.getBestCmap(); k = size / f['head'].unitsPerEm
    names = [cm[ord(c)] for c in s]
    width = sum(gs[n].width for n in names) * k
    x -= {'start': 0, 'middle': width / 2, 'end': width}[anchor]
    out = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
    for n in names:
        gs[n].draw(TransformPen(out, (k, 0, 0, -k, x, y))); x += gs[n].width * k
    return f'<path fill="{fill}" d="{out.getCommands()}"/>'

HEAT = ['#7d33a6', '#7d33a6', '#8433a1', '#a5358a', '#c53b73', '#e0475b', '#f55a43', '#fc7934', '#ffa238', '#ffd550']
def ramp(t, lo, hi):
    t = (lo + (hi - lo) * t) * (len(HEAT) - 1); i = min(int(t), len(HEAT) - 2); f = t - i
    a, b = (([int(c[j:j+2], 16) for j in (1, 3, 5)]) for c in (HEAT[i], HEAT[i+1]))
    return '#' + ''.join(f'{round(p + (q-p)*f):02x}' for p, q in zip(a, b))

INK, SOFT, HOT = '#fbf8ff', '#b9c5f2', '#ffb52e'
C = dict(bg='#081138', ink=INK, soft=SOFT, line='#2c4394', hot=HOT, lo=.38, hi=1, chip='#030618')
CALM = '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'

def hero():
    """Real trajectory in 3D perspective. The buildings around it are generated, not scanned."""
    import random
    R = random.Random(5); W, H = 900, 540
    raw = json.load(open(here / 'kitti05_weighted.json')); m = json.load(open(here / 'scale.json'))['pt_per_metre']
    cx = (min(p[0] for p in raw) + max(p[0] for p in raw))/2; cy = (min(p[1] for p in raw) + max(p[1] for p in raw))/2
    P = [((x-cx)/m, -(y-cy)/m) for x, y in raw]          # metres, east and north
    S = [0]
    for a, b in zip(P, P[1:]): S.append(S[-1] + math.dist(a, b))
    L = S[-1]
    dense = []; i = 0; s = 0
    while s < L:
        while S[i+1] < s: i += 1
        f = (s-S[i])/(S[i+1]-S[i]); a, b = P[i], P[i+1]; h = math.dist(a, b)
        dense.append((a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, (b[0]-a[0])/h, (b[1]-a[1])/h, s)); s += 3
    yaw, pitch, dist, foc = math.radians(-62), math.radians(27), 520, 800
    def proj(x, y, z=0):
        u = x*math.cos(yaw) - y*math.sin(yaw); v = x*math.sin(yaw) + y*math.cos(yaw)
        d = dist + v*math.cos(pitch) - z*math.sin(pitch); up = v*math.sin(pitch) + z*math.cos(pitch)
        return 450 + CX + foc*u/d, 352 - foc*up/d, d
    CX = 0
    q = [proj(*p) for p in P]; CX = -((min(a[0] for a in q) + max(a[0] for a in q))/2 - 450)
    grid = {}
    for p in dense: grid.setdefault((int(p[0]//40), int(p[1]//40)), []).append(p)
    def near(x, y):
        best, first = 1e9, None; g = (int(x//40), int(y//40))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for p in grid.get((g[0]+a, g[1]+b), ()):
                    r = math.hypot(x-p[0], y-p[1]); best = min(best, r)
                    if r < 32 and (first is None or p[4] < first): first = p[4]
        return best, first
    pts = []
    def add(x, y, z, hue):
        r, t = near(x, y)
        if r < 7 or t is None: return
        X, Y, d = proj(x, y, z)
        if -5 < X < W+5 and 0 < Y < H: pts.append((X, Y, d, hue, t))
    used = []
    for p in dense[::4]:
        for side in (-1, 1):
            if R.random() < .16: continue
            o = R.uniform(10, 14)*side; x, y = p[0]-p[3]*o, p[1]+p[2]*o
            if any(math.hypot(x-a, y-b) < 11 for a, b in used): continue
            used.append((x, y))
            if R.random() < .28:                         # tree
                h = R.uniform(4, 8)
                for _ in range(34):
                    a, e = R.uniform(0, 6.28), R.uniform(-1, 1); r = 2.6*math.sqrt(1-e*e)
                    add(x+r*math.cos(a), y+r*math.sin(a), h+2.6*e, .35+.05*h)
                continue
            h, wid, dep = R.choice((7, 9, 12, 15, 19, 26)), R.uniform(8, 11), R.uniform(8, 13)*side
            z = .6
            while z <= h:                                # scan lines on the facades
                n = 11
                for k in range(n+1):
                    if R.random() < .1: continue
                    a = (k/n-.5)*wid; add(x+p[2]*a, y+p[3]*a, z, z/24)
                    if k % 2 == 0: b = k/n*dep; add(x+p[2]*wid/2-p[3]*b, y+p[3]*wid/2+p[2]*b, z, z/24); add(x-p[2]*wid/2-p[3]*b, y-p[3]*wid/2+p[2]*b, z, z/24)
                z += 2.3
    for p in dense[::2]:                                 # ground returns
        for _ in range(5):
            o = R.choice((-1, 1))*R.uniform(7.5, 26); add(p[0]-p[3]*o, p[1]+p[2]*o, 0, 0)
    D, E, B = 24, .86, 60
    col = lambda h: ramp(min(1, h), .22, 1)
    G = {}
    for X, Y, d, h, t in pts:
        g = G.setdefault(int(t/L*B), {}); w = 1.0 if d > 640 else 1.35 if d > 480 else 1.9 if d > 380 else 2.5
        g.setdefault((round(min(1, h)*7)/7, w), []).append((round(X), round(Y*2)/2) if w < 1.5 else (round(X*2)/2, round(Y*2)/2))
    n = lambda v: f'{v:g}'
    cloud = ''
    for b, g in sorted(G.items()):
        t = b/B*E*D
        cloud += f'<g class="p" style="animation-delay:{t-D:.1f}s">' + ''.join(
            f'<path stroke="{col(h)}" stroke-width="{w}" d="' + ''.join(f'M{n(x)} {n(y)}h0' for x, y in dict.fromkeys(v)) + '"/>' for (h, w), v in g.items()) + '</g>'
    q = [proj(p[0], p[1]) for p in dense]; d = 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b, _ in q)
    # offset-distance runs on screen length, so give keyframes that keep the car's speed even on the ground
    sl = [0]
    for a, b in zip(q, q[1:]): sl.append(sl[-1] + math.dist(a[:2], b[:2]))
    kf = ''.join(f'{i/(len(q)-1)*E*100:.1f}%{{offset-distance:{sl[i]/sl[-1]*100:.2f}%}}' for i in range(0, len(q)-1, 9))
    kd = ''.join(f'{i/(len(q)-1)*E*100:.1f}%{{stroke-dashoffset:{sl[-1]-sl[i]:.0f}}}' for i in range(0, len(q)-1, 9))
    print('hero points', len(pts))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Yassine Mtibaa. Robots that know where they are. A car drives a real SLAM trajectory through a 3D point-cloud city.">
<style>
.p{{opacity:.17;animation:p {D}s linear infinite}}
.t{{stroke-dasharray:{sl[-1]:.0f};animation:d {D}s linear infinite}}
.c{{offset-path:path("{d}");offset-rotate:0deg;animation:m {D}s linear infinite}}
.b{{animation:s 1.4s linear infinite}}.w{{animation:w 2.8s ease-out infinite}}.v{{animation-delay:-1.4s}}
@keyframes p{{0%{{opacity:.17}}1.5%,80%{{opacity:1}}97%,100%{{opacity:.17}}}}
@keyframes d{{{kd}{E*100:.0f}%,96%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}
@keyframes m{{{kf}{E*100:.0f}%,100%{{offset-distance:100%}}}}
@keyframes s{{to{{transform:rotate(360deg)}}}}
@keyframes w{{0%{{transform:scale(.1);opacity:.9}}100%{{transform:scale(1);opacity:0}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.p{{opacity:1}}.t{{stroke-dasharray:none}}}}
</style>
<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#040a24"/><stop offset=".43" stop-color="#1a3080"/><stop offset=".62" stop-color="#0a1746"/><stop offset="1" stop-color="#040a24"/></linearGradient>
<radialGradient id="g"><stop offset="0" stop-color="{HOT}" stop-opacity=".5"/><stop offset="1" stop-color="{HOT}" stop-opacity="0"/></radialGradient><clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#s)"/>
<path d="{d}" fill="none" stroke="#5872cc" stroke-width="2" stroke-linejoin="round"/>
<g fill="none" stroke-linecap="round">{cloud}</g>
<path class="t" d="{d}" fill="none" stroke="{HOT}" stroke-width="7" opacity=".22" stroke-linejoin="round"/><path class="t" d="{d}" fill="none" stroke="#ffe3a0" stroke-width="2.6" stroke-linejoin="round"/>
<g class="c"><g transform="scale(1 .5)"><circle r="58" fill="url(#g)"/><circle class="w" r="74" fill="none" stroke="{HOT}" stroke-width="2.5"/><circle class="w v" r="74" fill="none" stroke="{HOT}" stroke-width="2.5"/><g class="b"><path d="M0 0L64 0A64 64 0 0 0 52 -37Z" fill="{HOT}" opacity=".5"/></g></g><circle cy="-4" r="6" fill="#fff"/></g>
{text('Yassine Mtibaa', 36, 104, 88, 800, INK)}
{text('Robots that know where they are.', 41, 150, 30, 600, SOFT)}
</g></svg>'''


LEFT = ['STM32', 'ESP32', 'Raspberry Pi', 'KiCad', 'CAN bus', 'VHDL', 'C / C++']
RIGHT = ['ROS 2', 'KISS-SLAM', 'GTSAM', 'Gazebo', 'Python', 'MATLAB', 'Linux']
def chip(c):
    o = ''; css = ''
    for side, names in ((-1, LEFT), (1, RIGHT)):
        for i, n in enumerate(names):
            y = 64 + i*44; py = 88 + i*36; col = ramp(i/6, c['lo'], c['hi'])
            x0 = 450 + side*128; x1 = 450 + side*160; x2 = 450 + side*(160 + abs(y-py)); x3 = 450 + side*222
            d = f'M{x0} {py}H{x1}L{x2} {y}H{x3}'
            o += f'<path d="{d}" fill="none" stroke="{c["line"]}" stroke-width="4"/>'
            flow = d if side > 0 else f'M{x3} {y}H{x2}L{x1} {py}H{x0}'
            o += f'<path class="f" style="animation-delay:-{(i*5 % 7)*.55:.2f}s" d="{flow}" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round" pathLength="100"/>'
            o += f'<rect x="{x0-(16 if side<0 else 0)}" y="{py-6}" width="16" height="12" fill="{c["soft"]}"/><circle cx="{x3}" cy="{y}" r="7" fill="{c["bg"]}" stroke="{col}" stroke-width="4"/>'
            o += text(n, x3 + side*20, y+9, 27, 600, c['ink'], 'start' if side > 0 else 'end')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 392" role="img" aria-label="Toolbox drawn as a microcontroller. Hardware pins: {', '.join(LEFT)}. Software pins: {', '.join(RIGHT)}.">
<style>.f{{stroke-dasharray:16 104;animation:f 3.85s linear infinite}}@keyframes f{{from{{stroke-dashoffset:16}}to{{stroke-dashoffset:-104}}}}@media(prefers-reduced-motion:reduce){{.f{{animation:none;stroke-dasharray:none}}}}</style>
<rect width="900" height="392" rx="14" fill="{c['bg']}"/>
{o}
<rect x="322" y="60" width="256" height="272" rx="10" fill="{c['chip']}"/><path d="M322 70a10 10 0 0 1 10-10h236a10 10 0 0 1 10 10v4H322z" fill="#fff" opacity=".1"/>
<circle cx="346" cy="90" r="7" fill="#fff" opacity=".22"/>
{text('YM-2027', 450, 196, 46, 800, '#fbf8ff', 'middle')}
{text('Tunis, Tunisia', 450, 230, 22, 400, '#b9c5f2', 'middle')}
</svg>'''


import random

def cam(yaw, pitch, dist, foc, ox, oy):
    yaw, pitch = math.radians(yaw), math.radians(pitch); c, s, C2, S2 = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    def proj(x, y, z=0):
        u = x*c - y*s; v = x*s + y*c; d = dist + v*C2 - z*S2
        return ox + foc*u/d, oy - foc*(v*S2 + z*C2)/d, d
    return proj

def box(x, y, z, w, l, h, st, a=0):
    """Surface points of a box centred at x, y with its base at z, turned by a degrees."""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); o = []
    r = lambda n: [i/max(1, round(n/st)) - .5 for i in range(max(1, round(n/st))+1)]
    for p in r(w):
        for q in r(l): o += [(p*w, q*l, h)]
        for q in r(h): o += [(p*w, -l/2, (q+.5)*h), (p*w, l/2, (q+.5)*h)]
    for p in r(l):
        for q in r(h): o += [(-w/2, p*l, (q+.5)*h), (w/2, p*l, (q+.5)*h)]
    return [(x+u*ca-v*sa, y+u*sa+v*ca, z+t) for u, v, t in o]

def lathe(prof, st, x=0, y=0):
    o = []
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        n = max(1, round(math.dist((r0, z0), (r1, z1))/st))
        for i in range(n):
            r = r0+(r1-r0)*i/n; m = max(1, round(6.283*r/st))
            o += [(x+r*math.cos(6.283*k/m+i), y+r*math.sin(6.283*k/m+i), z0+(z1-z0)*i/n) for k in range(m)]
    return o

def wheel(x, y, r, w, st):
    o = [(x+a*math.cos(t*st/a), y+s*w/2, r+a*math.sin(t*st/a)) for s in (-1, 1) for a in (r*.3, r*.62, r) for t in range(int(6.283*a/st))]
    return o + [(x+r*math.cos(t*st/r), y+k, r+r*math.sin(t*st/r)) for k in (-w/4, 0, w/4) for t in range(int(6.283*r/st))]

def leaf(z, a, ln, up):
    o = []; a = math.radians(a)
    for i in range(1, 15):
        t = i/15; wd = math.sin(math.pi*t**.8)*ln*.27
        for k in range(-3, 4):
            r = ln*t; s = wd*k/3; o.append((r*math.cos(a)-s*math.sin(a), r*math.sin(a)+s*math.cos(a), z + up*math.sin(t*2.1) - abs(k)*.02))
    return o

def cloud(pts, proj, zmax, thr, size=2.6, floor=(), hide=True, W=440):
    """Projects points, drops hidden ones, colours by height, and lights them in a left-to-right sweep."""
    q = [(*proj(*p), p[2]) for p in pts]; near = {}
    for X, Y, d, z in q:
        k = (int(X//6), int(Y//6)); near[k] = min(near.get(k, 1e9), d)
    keep = []
    for X, Y, d, z in q:
        a, b = int(X//6), int(Y//6); m = min(near.get((a+i, b+j), 1e9) for i in (-1, 0, 1) for j in (-1, 0, 1))
        if not hide or d < m + thr: keep.append((X, Y, z))
    G = {}
    for X, Y, z in keep: G.setdefault(int(X/W*22), {}).setdefault(round(max(0, min(1, z/zmax))*8)/8, set()).add((round(X, 1), round(Y, 1)))
    o = '<path stroke="#4a63b8" stroke-width="1.8" d="' + ''.join(f'M{X:.0f} {Y:.0f}h0' for X, Y, _ in (proj(*p) for p in floor)) + '"/>'
    for b, g in sorted(G.items()):
        o += f'<g class="sc" style="animation-delay:{b*.09-6:.2f}s">' + ''.join(f'<path stroke="{ramp(h, .36, 1)}" stroke-width="{size}" d="' + ''.join(f'M{x:g} {y:g}h0' for x, y in sorted(v)) + '"/>' for h, v in g.items()) + '</g>'
    return f'<g fill="none" stroke-linecap="round">{o}</g>'

def card(title, l1, l2, art, css, label):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 372" role="img" aria-label="{label}">
<style>.sc{{animation:sc 6s linear infinite}}@keyframes sc{{0%{{opacity:1}}4%{{opacity:1}}60%,97%{{opacity:.72}}100%{{opacity:1}}}}{css}{CALM}</style><defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#040a24"/><stop offset=".5" stop-color="#16296b"/><stop offset=".72" stop-color="#081138"/></linearGradient><clipPath id="r"><rect width="440" height="372" rx="16"/></clipPath></defs>
<g clip-path="url(#r)"><rect width="440" height="372" fill="url(#s)"/>{art}
{text(title, 24, 296, 32, 800, INK)}{text(l1, 24, 326, 21, 400, SOFT)}{text(l2, 24, 352, 21, 400, SOFT)}</g></svg>'''

def cards():
    o = {}; R = random.Random(3)
    ground = lambda n, a: [(R.uniform(-a, a), R.uniform(-a, a), 0) for _ in range(n)]
    P = cam(24, 20, 14, 700, 220, 232)
    pts = lathe([(.86, 0), (1.12, 1.45), (1.26, 1.45), (1.26, 1.75), (1.12, 1.75), (1.08, 1.6), (.1, 1.6)], .1)
    pts += [(.05*math.sin(i/6), .05*math.cos(i/5), 1.6+i*.045) for i in range(52)]
    for i in range(12): pts += leaf(1.95+i*.17, i*137.5, 1.25-.07*i, .45)
    x, y, _ = P(0, -1.12, .75)
    o['nabta'] = card('Nabta', 'A smart pot that waters itself', 'and explains why, offline', cloud(pts, P, 4.3, .55, 2.7, ground(420, 3.4)) + ''.join(f'<circle class="dr" style="animation-delay:{-i*.5}s" cx="{190+i*7}" cy="26" r="3.2" fill="#fff"/>' for i in range(3)), '.dr{animation:dr 1.5s ease-in infinite}@keyframes dr{0%{opacity:0}20%{opacity:1}85%{opacity:1}100%{transform:translateY(112px);opacity:0}}', 'Nabta: a smart plant pot that waters itself and explains why, offline.')
    P = cam(32, 25, 15, 650, 220, 188); T = [(-2.6, .9, 1.5), (0, 1.3, 2.5), (2.6, .9, 1.9), (-1.5, -1.5, 1.2), (1.5, -1.5, 1.6)]; pts = []
    for a, b, h in T:
        pts += box(a, b, 0, 1, 1, h, .125)
    def arc(a, b):
        L = [P(T[a][0]+(T[b][0]-T[a][0])*t/16, T[a][1]+(T[b][1]-T[a][1])*t/16, T[a][2]+(T[b][2]-T[a][2])*t/16+1.1*math.sin(math.pi*t/16)) for t in range(17)]
        return 'M' + 'L'.join(f'{u:.1f} {v:.1f}' for u, v, _ in L)
    arcs = [arc(3, 0), arc(0, 1), arc(1, 2), arc(4, 2), arc(3, 4)]; bad = arc(4, 1); hx, hy, _ = P(0, 1.3, 2.5)
    art = cloud(pts, P, 2.6, .5, 2.5, ground(420, 4.2)) + ''.join(f'<path d="{d}" fill="none" stroke="#6f8af0" stroke-width="2"/><circle class="pk" r="4" fill="#ffffff" style="offset-path:path(\'{d}\');animation-delay:{-i*.7}s"/>' for i, d in enumerate(arcs))
    art += f'<path d="{bad}" fill="none" stroke="{HOT}" stroke-width="2.5" stroke-dasharray="5 6"/><circle class="pk" r="6" fill="{HOT}" style="offset-path:path(\'{bad}\')"/><circle class="al" cx="{hx:.0f}" cy="{hy:.0f}" r="22" fill="none" stroke="{HOT}" stroke-width="3"/>'
    o['intrusion'] = card('Intrusion detection', 'Does an attack detector work', "on networks it's never seen?", art, '.pk{animation:pk 2.8s linear infinite}@keyframes pk{to{offset-distance:100%}}.al{transform-box:fill-box;transform-origin:center;animation:al 2.8s ease-out infinite}@keyframes al{0%{transform:scale(.3);opacity:1}45%,100%{transform:scale(1.7);opacity:0}}', 'Cross-network intrusion detection: testing attack detectors on networks they have never seen.')
    P = cam(-32, 22, 14, 760, 206, 214); pts = []
    for sx in (-1.25, 0, 1.25):
        for sy in (-.95, .95): pts += wheel(sx, sy, .5, .36, .11)
    pts += box(0, 0, .62, 3.2, 1.35, .6, .115) + box(-.55, 0, 1.22, 1.3, .95, .5, .115)
    pts += [(-1, .2, 1.72+i*.07) for i in range(20)] + lathe([(.02, 3.1), (.16, 3.18), (.02, 3.3)], .06, -1, .2)
    pts += [(1.6+i*.08, k, .95-i*.05) for i in range(14) for k in (-.12, .12)] + lathe([(.1, .22), (.35, .22), (.62, .22), (.62, .3)], .1, 3, 0)
    mx, my, _ = P(3, 0, 0)
    o['landmine'] = card('Landmine robot', 'Finds buried metal, then texts', 'the GPS position to an operator', f'<g transform="translate({mx:.0f} {my:.0f}) scale(1 .42)"><circle class="pg" r="78" fill="none" stroke="{HOT}" stroke-width="4"/><circle class="pg" style="animation-delay:-1.2s" r="78" fill="none" stroke="{HOT}" stroke-width="4"/></g>' + cloud(pts, P, 2.2, .45, 2.5, ground(480, 4.4)), '.pg{animation:pg 2.4s ease-out infinite}@keyframes pg{0%{transform:scale(.15);opacity:1}100%{transform:scale(1);opacity:0}}', 'Landmine detection robot: senses buried metal and texts its GPS position to an operator.')
    P = cam(24, 13, 15, 690, 206, 236); pts = []
    for sx in (-1.15, 1.15): pts += box(sx, 0, 0, .22, .4, 4.2, .11)
    pts += box(0, 0, 4.1, 2.52, .4, .24, .11)
    a = math.radians(-74); D = 2.0
    pts += [(-1.03+D*i/18*math.cos(a), D*i/18*math.sin(a), .05+4*k/36) for i in range(19) for k in range(37) if not (3 < i < 15 and (4 < k < 16 or 20 < k < 33) and (i+k) % 2)]
    sx, sy, _ = P(1.04, -.2, 3.7); mx, my, _ = P(-1.03+D*.95*math.cos(a), D*.95*math.sin(a), 3.7)
    o['door'] = card('Door sensor', 'Buzzer, LED and LCD alarm', 'on an STM32 microcontroller', cloud(pts, P, 4.4, .6, 2.5, ground(420, 3.6)) + f'<path d="M{mx:.0f} {my:.0f}L{sx:.0f} {sy:.0f}" stroke="{HOT}" stroke-width="2.5" stroke-dasharray="4 6"/><circle cx="{mx:.0f}" cy="{my:.0f}" r="5" fill="{HOT}"/><circle cx="{sx:.0f}" cy="{sy:.0f}" r="6" fill="{HOT}"/><circle class="al" cx="{sx:.0f}" cy="{sy:.0f}" r="26" fill="none" stroke="{HOT}" stroke-width="3"/>', '.al{transform-box:fill-box;transform-origin:center;animation:al 1.4s ease-out infinite}@keyframes al{0%{transform:scale(.3);opacity:1}100%{transform:scale(1.5);opacity:0}}', 'Door and window sensor: an STM32 alarm with buzzer, LED and LCD.')
    return o

def activity():
    """One building per active day of the last year; height is the number of contributions."""
    from datetime import date, timedelta
    a = json.load(open(here / 'activity.json')); days = {k: int(v) for k, v in (x.split(':') for x in a['days'].split())}
    end = date.fromisoformat(a['end']); start = end - timedelta(364); start -= timedelta((start.weekday()+1) % 7)
    P = cam(-11, 33, 62, 985, 440, 292); pts = []; floor = []; top = max(days.values()); lab = ''; seen = set()
    d = start
    while d <= end:
        n = (d-start).days; x, y = n//7 - 26, 3 - n % 7; c = days.get(str(d), 0)
        if c: pts += box(x, y, 0, .72, .72, .5 + 7.5*c/top, .24)
        else: floor += [(x+i, y+j, 0) for i in (-.22, .22) for j in (-.22, .22)]
        if d.day <= 7 and d.weekday() == 6 and d.month not in seen and d.month % 2 == 1:
            seen.add(d.month); X, Y, _ = P(x, -4.6); lab += text(d.strftime('%b'), X, Y+14, 20, 400, SOFT, 'middle')
        d += timedelta(1)
    best = max(days, key=days.get); total = sum(days.values()); bd = date.fromisoformat(best)
    o = ''; x = 36
    for v, l in ((total, 'contributions in a year'), (len(days), 'active days'), (top, f'on my best day, {bd.day} {bd:%b}')):
        o += text(str(v), x-3, 84, 64, 800, HOT) + text(l, x, 114, 21, 400, SOFT); x += max(text_w(str(v), 64, 800), text_w(l, 21, 400)) + 62
    L = sorted(a['languages'].items(), key=lambda t: -t[1]); n = sum(v for _, v in L); x = 36; bar = ''
    main, rest = L[:1], L[1:]
    for i, (k, v) in enumerate(L):
        w = 828*v/n; bar += f'<rect x="{x:.1f}" y="438" width="{w-4:.1f}" height="38" rx="5" fill="{HOT if i == 0 else ramp(1-i/len(L), .22, .46)}"/>'
        nm = f'{k}, main language in {v} of {n} repos' if i == 0 else k
        for s in (21, 19, 17, 15, 13):
            if text_w(nm, s, 600) < w-6: bar += text(nm, x+(w-4)/2, 464, s, 600, '#081138' if i == 0 else INK, 'middle'); break
        x += w
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 504" role="img" aria-label="{total} contributions in the last year on {len(days)} active days, drawn as a city. Best day: {top}. Main languages by repository: {', '.join(f'{k} {v}' for k, v in L)}."><style>.sc{{animation:sc 9s linear infinite}}@keyframes sc{{0%,4%{{opacity:1}}60%,97%{{opacity:.75}}100%{{opacity:1}}}}{CALM}</style><defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#040a24"/><stop offset=".42" stop-color="#16296b"/><stop offset=".75" stop-color="#081138"/></linearGradient></defs><rect width="900" height="504" rx="16" fill="url(#s)"/>{cloud(pts, P, 8, 1.1, 2.4, floor, W=900)}{lab}{o}{bar}</svg>'''

def result():
    """ATE from weights_validation_test: sequence 05 (tuning) and 08 (held out)."""
    o = ''; css = ''
    for i, (seq, note, a, b, pct) in enumerate((('KITTI 05', 'tuning', .661, .364, '45%'), ('KITTI 08', 'held-out test', 2.524, 2.126, '16%'))):
        x = 36 + i*432; w = 396; r = b/a
        o += text(seq, x, 62, 28, 800, INK) + text(note, x+text_w(seq, 28, 800)+12, 62, 22, 400, SOFT)
        o += text(pct, x-4, 168, 104, 800, HOT) + text('less error', x+text_w(pct, 104, 800)+10, 168, 28, 600, INK)
        o += f'<rect x="{x}" y="200" width="{w}" height="34" rx="6" fill="#3d55b0"/>' + text(f'Default  {a:.3f} m', x+14, 225, 22, 600, INK)
        o += f'<rect x="{x}" y="246" width="{w}" height="34" rx="6" fill="#14235c"/><rect class="b{i}" x="{x}" y="246" width="{w*r:.0f}" height="34" rx="6" fill="{HOT}"/>' + text(f'Weighted  {b:.3f} m', x+14, 271, 22, 600, '#081138')
        css += f'.b{i}{{transform-box:fill-box;transform-origin:0 50%;animation:b{i} 6s ease-in-out infinite}}@keyframes b{i}{{0%,12%{{transform:scaleX({1/r:.3f})}}34%,92%{{transform:none}}100%{{transform:scaleX({1/r:.3f})}}}}'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 312" role="img" aria-label="Absolute trajectory error, default versus rotation-weighted. KITTI 05: 0.661 to 0.364 metres. KITTI 08: 2.524 to 2.126 metres."><style>{css}{CALM}</style><rect width="900" height="312" rx="16" fill="{C["bg"]}"/>{o}</svg>'

def route():
    stops = [('2022', 'Started at', 'MedTech'), ('2024', 'STM32 door', 'sensor'), ('2025', 'Landmine', 'robot'), ('2025', 'Joined LiDAR', 'SLAM research'), ('2026', 'Loop closure', 'results'), ('2027', 'Graduation', '')]
    ys = [92, 66, 98, 70, 96, 62]; xs = [90+i*144 for i in range(6)]
    d = f'M-10 {ys[0]}H{xs[0]}' + ''.join(f'C{xs[i]+72} {ys[i]} {xs[i+1]-72} {ys[i+1]} {xs[i+1]} {ys[i+1]}' for i in range(5))
    now = d.rsplit('C', 1)[0]
    o = f'<path d="{d}H910" fill="none" stroke="#1c3078" stroke-width="22"/><path d="{d}H910" fill="none" stroke="#6580dc" stroke-width="2.5" stroke-dasharray="12 12"/><path d="{now}" fill="none" stroke="{HOT}" stroke-width="6"/>'
    for i, (y, a, b) in enumerate(stops):
        c = HOT if i < 5 else '#6580dc'
        o += (f'<circle class="u" cx="{xs[i]}" cy="{ys[i]}" r="15" fill="{HOT}"/>' if i == 4 else '') + f'<circle cx="{xs[i]}" cy="{ys[i]}" r="11" fill="{C["bg"]}" stroke="{c}" stroke-width="6"/>'
        o += text(y, xs[i], 154, 28, 800, INK, 'middle') + text(a, xs[i], 183, 20, 400, SOFT, 'middle') + (text(b, xs[i], 207, 20, 400, SOFT, 'middle') if b else '')
    o += f'<circle class="car" r="7" fill="#fff" style="offset-path:path(\'{now}\')"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 232" role="img" aria-label="My route: ' + '; '.join(f'{y} {a} {b}'.strip() for y, a, b in stops) + f'."><style>.car{{animation:g 7s ease-in-out infinite}}@keyframes g{{from{{offset-distance:0%}}80%,100%{{offset-distance:100%}}}}.u{{transform-box:fill-box;transform-origin:center;animation:u 2s ease-out infinite}}@keyframes u{{to{{transform:scale(2.4);opacity:0}}}}{CALM}</style><defs><clipPath id="r"><rect width="900" height="232" rx="16"/></clipPath></defs><g clip-path="url(#r)"><rect width="900" height="232" fill="{C["bg"]}"/>{o}</g></svg>'

def text_w(s, size, w):
    f = F[w]; g = f.getGlyphSet(); cm = f.getBestCmap(); return sum(g[cm[ord(c)]].width for c in s)*size/f['head'].unitsPerEm

def button(label, fill, ink):
    w = text_w(label, 25, 800) + 52
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*.8:.0f}" height="42" viewBox="0 0 {w:.0f} 52" role="img" aria-label="{label}"><rect width="{w:.0f}" height="52" rx="12" fill="{fill}"/>{text(label, w/2, 35, 25, 800, ink, "middle")}</svg>'

out = {'hero': hero(), 'toolbox': chip(C), 'result': result(), 'route': route(), 'activity': activity(), 'btn-email': button('Email me', HOT, '#081138'), 'btn-linkedin': button('LinkedIn', '#3a52c4', INK)}
out |= {f'card-{k}': v for k, v in cards().items()}
only = sys.argv[2:]
for k, v in out.items():
    if only and k not in only: continue
    (here.parent / f'{k}.svg').write_text(v); print(k, len(v)//1024, 'KB')

