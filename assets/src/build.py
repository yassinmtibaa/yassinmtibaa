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

VIR = ['#482475', '#414487', '#355f8d', '#2a788e', '#21918c', '#22a884', '#44bf70', '#7ad151', '#bddf26', '#fde725']
def ramp(t, lo, hi):
    t = (lo + (hi - lo) * t) * (len(VIR) - 1); i = min(int(t), len(VIR) - 2); f = t - i
    a, b = (([int(c[j:j+2], 16) for j in (1, 3, 5)]) for c in (VIR[i], VIR[i+1]))
    return '#' + ''.join(f'{round(p + (q-p)*f):02x}' for p, q in zip(a, b))

INK, SOFT, HOT = '#fbf8ff', '#a8cdd0', '#fde725'
C = dict(bg='#06191f', ink=INK, soft=SOFT, line='#1f4a54', hot=HOT, lo=.38, hi=1, chip='#020b0e')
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
<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03141b"/><stop offset=".43" stop-color="#0d4550"/><stop offset=".62" stop-color="#07262e"/><stop offset="1" stop-color="#03141b"/></linearGradient>
<radialGradient id="g"><stop offset="0" stop-color="{HOT}" stop-opacity=".5"/><stop offset="1" stop-color="{HOT}" stop-opacity="0"/></radialGradient><clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#s)"/>
<path d="{d}" fill="none" stroke="#2f7280" stroke-width="2" stroke-linejoin="round"/>
<g fill="none" stroke-linecap="round">{cloud}</g>
<path class="t" d="{d}" fill="none" stroke="{HOT}" stroke-width="7" opacity=".22" stroke-linejoin="round"/><path class="t" d="{d}" fill="none" stroke="#fff6a8" stroke-width="2.6" stroke-linejoin="round"/>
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
{text('Tunis, Tunisia', 450, 230, 22, 400, '#a8cdd0', 'middle')}
</svg>'''


def card(title, l1, l2, bg, deep, art, css, label):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 360" role="img" aria-label="{label}">
<style>*{{transform-box:fill-box}}{css}{CALM}</style><defs><clipPath id="r"><rect width="440" height="360" rx="18"/></clipPath></defs>
<g clip-path="url(#r)"><rect width="440" height="360" fill="{bg}"/>{art}<path d="M0 232H440V360H0Z" fill="{deep}"/>
{text(title, 24, 278, 34, 800, INK)}{text(l1, 24, 311, 22, 400, '#e9e1f2')}{text(l2, 24, 339, 22, 400, '#e9e1f2')}</g></svg>'''

def cards():
    o = {}
    # Nabta
    leaf = lambda x, y, r, f, k=1: f'<g transform="translate({x} {y}) rotate({r}) scale({k})"><path d="M0 0C14 -20 44 -22 62 0C44 20 14 20 0 0Z" fill="{f}"/><path d="M4 0H52" stroke="#0d4a34" stroke-width="2" opacity=".5"/></g>'
    a = '<circle cx="330" cy="66" r="96" fill="#1f7a57"/><circle cx="330" cy="66" r="58" fill="#bddf26"/>'
    a += '<g class="sw"><path d="M220 160C216 120 224 90 219 44" stroke="#7ad151" stroke-width="6" fill="none"/>' + ''.join(leaf(*v) for v in ((220,140,-28,'#44bf70'),(220,140,208,'#2fa866'),(221,104,-34,'#7ad151',.95),(221,104,214,'#44bf70',.95),(220,72,-42,'#a6e05a',.8),(220,72,222,'#7ad151',.8),(219,48,-92,'#d3f07a',.55))) + '</g>'
    a += '<path d="M158 158H282L268 232H172Z" fill="#e8734a"/><path d="M240 158H282L268 232H236Z" fill="#b94f31"/><rect x="148" y="146" width="144" height="22" rx="5" fill="#f58d63"/><path d="M240 146h47a5 5 0 0 1 5 5v12a5 5 0 0 1-5 5h-47z" fill="#c95c3a"/>'
    a += '<rect x="196" y="184" width="48" height="30" rx="5" fill="#2b1140"/><path class="eq" d="M203 200h8l4-8 6 16 5-12 3 4h8" fill="none" stroke="#fde725" stroke-width="3" stroke-linejoin="round" pathLength="100"/>'
    a += '<path d="M40 40V24H132V60" fill="none" stroke="#cfe9ff" stroke-width="10" stroke-linejoin="round"/><path d="M160 58h20l6 12h-32z" fill="#cfe9ff"/>' + ''.join(f'<path class="dr" style="animation-delay:{-i*.4:.1f}s" d="M{x} 78c6 9 8 12 8 16a8 8 0 0 1-16 0c0-4 2-7 8-16z" fill="#8fd3ff"/>' for i, x in enumerate((162, 170, 178)))
    a = a.replace('M40 40V24H132V60', 'M-10 24H170V60')
    o['nabta'] = card('Nabta', 'A smart pot that waters itself', 'and explains why, offline', '#145c43', '#0c3a2b', a, '.sw{transform-origin:50% 100%;animation:sw 4s ease-in-out infinite alternate}@keyframes sw{from{transform:rotate(-4deg)}to{transform:rotate(4deg)}}.dr{animation:dr 1.2s ease-in infinite}@keyframes dr{0%{opacity:0}15%{opacity:1}100%{transform:translateY(58px);opacity:0}}.eq{stroke-dasharray:100;animation:eq 2s linear infinite}@keyframes eq{0%{stroke-dashoffset:100}70%,100%{stroke-dashoffset:0}}', 'Nabta: a smart plant pot that waters spearmint and explains each decision offline.')
    # intrusion detection
    N = [(60,60),(56,176),(150,116),(292,60),(292,176),(388,60),(388,176)]; hub = (224,116)
    e = [(0,2),(1,2),(3,5),(4,6),(3,4)]
    a = ''.join(f'<path d="M{N[i][0]} {N[i][1]}L{N[j][0]} {N[j][1]}" stroke="#5a7fc0" stroke-width="3"/>' for i, j in e) + f'<path d="M150 116H224L292 60M224 116L292 176" fill="none" stroke="#5a7fc0" stroke-width="3"/>'
    ways = ['M60 60L150 116L224 116L292 60L388 60', 'M56 176L150 116L224 116L292 176L388 176']
    for i, w in enumerate(ways):
        for k in range(2): a += f'<circle class="ok" r="6" fill="#9ff0c0" style="offset-path:path(\'{w}\');animation-delay:{-(i*1.1+k*2.2):.1f}s"/>'
    a += '<g class="bad" style="offset-path:path(\'M60 60L150 116L196 116\')"><path d="M0 -11L11 0L0 11L-11 0Z" fill="#ff4d7d"/></g>'
    a += ''.join(f'<rect x="{x-20}" y="{y-16}" width="40" height="32" rx="7" fill="#0f2350" stroke="#a9c6ff" stroke-width="3"/><path d="M{x-9} {y}h18" stroke="#a9c6ff" stroke-width="3"/>' for x, y in N)
    a += '<path class="hit" d="M224 60L272 78V118C272 150 250 168 224 178C198 168 176 150 176 118V78Z" fill="none" stroke="#ff4d7d" stroke-width="7"/><path d="M224 66L266 82V118C266 146 247 162 224 171C201 162 182 146 182 118V82Z" fill="#fde725"/><path d="M224 66L266 82V118C266 146 247 162 224 171Z" fill="#d9b90c"/><path d="M205 118l14 15 26-30" fill="none" stroke="#14295c" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
    o['intrusion'] = card('Intrusion detection', 'Does an attack detector work', "on networks it's never seen?", '#1d3b7a', '#11244d', a, '.ok,.bad{transform-box:view-box}.ok{animation:go 4.4s linear infinite}@keyframes go{from{offset-distance:0}to{offset-distance:100%}}.bad{animation:bad 3.3s ease-in infinite}@keyframes bad{0%{offset-distance:0;opacity:1}60%{offset-distance:100%;opacity:1}66%,100%{offset-distance:100%;opacity:0}}.hit{opacity:0;transform-origin:center;animation:hit 3.3s ease-out infinite}@keyframes hit{0%,58%{opacity:0;transform:scale(1)}62%{opacity:1}90%,100%{opacity:0;transform:scale(1.4)}}', 'Cross-network intrusion detection: testing attack detectors on networks they have never seen.')
    # landmine robot
    a = '<circle cx="352" cy="58" r="34" fill="#ffd9a0"/><path d="M0 150L70 96L140 140L230 84L330 146L440 108V240H0Z" fill="#a8432f"/><path d="M0 168H440V240H0Z" fill="#6e2620"/><path d="M0 168H440V178H0Z" fill="#e98b52"/>'
    a += '<g transform="translate(300 206)"><circle class="ping" r="34" fill="none" stroke="#fde725" stroke-width="4"/><path d="M-26 6h52l-6 10h-40z" fill="#2a0d12"/><path d="M-20 6a20 13 0 0 1 40 0z" fill="#4a1a20"/><rect x="-5" y="-13" width="10" height="7" rx="2" fill="#fde725"/></g>'
    wheel = lambda x: f'<g transform="translate({x} 152)"><circle r="17" fill="#1c0a14"/><g class="wh"><circle r="15" fill="#1c0a14"/><path d="M-10 0H10M0 -10V10" stroke="#f3d9c4" stroke-width="4"/></g></g>'
    a += '<g class="rov"><path class="beam" d="M172 146L152 214H214L194 146Z" fill="#fde725"/><path d="M118 118L182 136" stroke="#f3e6da" stroke-width="7" stroke-linecap="round"/><ellipse cx="183" cy="141" rx="25" ry="7" fill="#fde725"/><path d="M28 104H132L142 140H20Z" fill="#f3e6da"/><path d="M98 104H132L142 140H98Z" fill="#cdb39f"/><rect x="50" y="82" width="46" height="24" rx="5" fill="#2f8f86"/><circle cx="84" cy="94" r="6" fill="#0c2b28"/><path d="M60 82V52" stroke="#f3e6da" stroke-width="4"/><circle class="led" cx="60" cy="50" r="7" fill="#ff4d7d"/>' + wheel(44) + wheel(82) + wheel(120) + '</g>'
    o['landmine'] = card('Landmine robot', 'Finds buried metal, then texts', 'the GPS position to an operator', '#d9683f', '#4a1517', a, '.rov{transform-box:view-box;animation:rov 9s ease-in-out -2.6s infinite}@keyframes rov{0%{transform:translateX(-215px)}45%,72%{transform:translateX(117px)}100%{transform:translateX(450px)}}.wh{transform-origin:center;animation:wh 1.6s linear infinite}@keyframes wh{to{transform:rotate(360deg)}}.beam{animation:be .8s ease-in-out infinite alternate}@keyframes be{from{opacity:.25}to{opacity:.55}}.led{animation:be .5s steps(2) infinite}.ping{opacity:0;transform-origin:center;animation:ping 9s ease-out -2.6s infinite}@keyframes ping{0%,44%{opacity:0;transform:scale(.3)}46%{opacity:1}56%{opacity:0;transform:scale(1.7)}57%{opacity:0;transform:scale(.3)}59%{opacity:1}69%,100%{opacity:0;transform:scale(1.7)}}', 'Landmine detection robot: senses buried metal and texts its GPS position to an operator.')
    # minesweeper: a consistent board, solved tile by tile
    rows = ['1*1001*1', '22111221', '*1001*10', '11001110']
    mines = {(r, c) for r, l in enumerate(rows) for c, v in enumerate(l) if v == '*'}
    cnt = lambda r, c: sum((r+a, c+b) in mines for a in (-1,0,1) for b in (-1,0,1) if a or b)
    tone = {1: '#8fd3ff', 2: '#a6e05a', 3: '#ff8fb0', 4: '#fde725'}; a = ''; z = 46
    for r in range(4):
        for c in range(8):
            x, y = 36+c*z, 26+r*z; dl = ((c*5+r*3) % 16)*.28 + .5
            v = cnt(r, c); inner = ''
            if (r, c) in mines: inner = f'<path d="M{x+16} {y+35}V{y+9}" stroke="#fff" stroke-width="3.5"/><path d="M{x+16} {y+8}L{x+35} {y+16}L{x+16} {y+24}Z" fill="#ff4d7d"/>'
            elif v: inner = text(str(v), x+z/2-1, y+32, 27, 800, tone[v], 'middle')
            under = '#7a3f97' if (r, c) in mines else '#35104a'
            a += f'<rect x="{x}" y="{y}" width="{z-4}" height="{z-4}" rx="6" fill="{under}"/>{inner}<g class="cv" style="animation-delay:{dl-6:.2f}s"><rect x="{x}" y="{y}" width="{z-4}" height="{z-4}" rx="6" fill="#7a3f97"/><path d="M{x+3} {y+5}h{z-10}" stroke="#b77fd0" stroke-width="4" stroke-linecap="round"/></g>'
    o['minesweeper'] = card('Minesweeper AI', 'Solves the board with logic,', 'guesses by probability', '#54206e', '#2f0f42', a, '.cv{opacity:0;transform-origin:center;animation:cv 10s infinite both}@keyframes cv{0%{opacity:1;transform:none}3%,88%{opacity:0;transform:scale(.4)}92%,100%{opacity:1;transform:none}}', 'Minesweeper AI: solves the board by logical inference and guesses by probability.')
    # door sensor
    a = '<path d="M0 0H440V240H0Z" fill="#127a83"/><path d="M0 212H440V240H0Z" fill="#0a4950"/><rect x="66" y="26" width="128" height="190" fill="#f7efe0"/><rect x="78" y="38" width="104" height="178" fill="#fde725"/><path d="M78 216L182 216L236 240H40Z" fill="#fde725" opacity=".35"/>'
    a += '<g class="door"><rect x="78" y="38" width="104" height="178" fill="#d8573c"/><path d="M92 54H168V112H92ZM92 128H168V200H92Z" fill="#b23f2a"/><circle cx="170" cy="132" r="6" fill="#ffe9b0"/><rect x="160" y="42" width="20" height="10" rx="2" fill="#dfe8ea"/></g><rect x="186" y="42" width="14" height="28" rx="3" fill="#0a3338"/>'
    a += '<path d="M200 56H262V92" fill="none" stroke="#0a3338" stroke-width="4"/><rect x="236" y="88" width="168" height="104" rx="10" fill="#0a3338"/><rect x="252" y="104" width="100" height="40" rx="4" fill="#9bd84a"/><g class="cl">' + text('CLOSED', 302, 132, 22, 800, '#17380c', 'middle') + '</g><g class="op">' + text('OPEN', 302, 132, 22, 800, '#17380c', 'middle') + '</g><circle cx="380" cy="124" r="10" fill="#44bf70"/><circle class="op" cx="380" cy="124" r="10" fill="#ff4d7d"/><circle cx="278" cy="168" r="14" fill="#1d5b62"/><circle cx="278" cy="168" r="5" fill="#0a3338"/><g class="op" fill="none" stroke="#fde725" stroke-width="4" stroke-linecap="round"><path d="M300 158q7 10 0 20M312 152q12 16 0 32M324 146q17 22 0 44"/></g>'
    o['door'] = card('Door sensor', 'Buzzer, LED and LCD alarm', 'on an STM32 microcontroller', '#127a83', '#0a3a40', a, '.door{transform-origin:0 50%;animation:door 6s ease-in-out -1s infinite}@keyframes door{0%,30%{transform:none}42%,82%{transform:scaleX(.22) skewY(9deg)}95%,100%{transform:none}}.op{opacity:0;animation:op 6s step-end -1s infinite}@keyframes op{0%{opacity:0}34%{opacity:1}92%{opacity:0}}.cl{animation:cl 6s step-end -1s infinite}@keyframes cl{0%{opacity:1}34%{opacity:0}92%{opacity:1}}', 'Door and window sensor: an STM32 alarm with buzzer, LED and LCD.')
    # quiz
    a = ''; cols = ['#fde725', '#ff8fb0', '#8fd3ff', '#a6e05a']
    for i, c in enumerate(cols):
        y = 34+i*49; a += f'<circle cx="54" cy="{y+16}" r="19" fill="{c}"/><circle cx="48" cy="{y+13}" r="3" fill="#3d0a2b"/><circle cx="60" cy="{y+13}" r="3" fill="#3d0a2b"/><path d="M46 {y+21}q8 7 16 0" stroke="#3d0a2b" stroke-width="3" fill="none" stroke-linecap="round"/><rect x="86" y="{y+2}" width="318" height="28" rx="6" fill="#7a1a50"/><rect class="q{i}" x="86" y="{y+2}" width="318" height="28" rx="6" fill="{c}"/>'
    kq = ((.2,.35,.62,.9),(.3,.52,.6,.74),(.12,.44,.5,.58),(.26,.3,.7,.8))
    css = ''.join(f'.q{i}{{transform-origin:0 50%;transform:scaleX({v[3]});animation:q{i} 7s ease-in-out -2.5s infinite}}@keyframes q{i}{{0%{{transform:scaleX(.09)}}20%{{transform:scaleX({v[0]})}}42%{{transform:scaleX({v[1]})}}64%{{transform:scaleX({v[2]})}}80%,94%{{transform:scaleX({v[3]})}}100%{{transform:scaleX(.09)}}}}' for i, v in enumerate(kq))
    o['quiz'] = card('TCP quiz game', 'Real-time multiplayer trivia', 'on raw Python sockets', '#a3246b', '#520f37', a, css, 'TCP quiz game: real-time multiplayer trivia on Python TCP sockets.')
    return o

def result():
    """ATE from weights_validation_test: sequence 05 (tuning) and 08 (held out)."""
    o = ''; css = ''
    for i, (seq, note, a, b, pct) in enumerate((('KITTI 05', 'tuning', .661, .364, '45%'), ('KITTI 08', 'held-out test', 2.524, 2.126, '16%'))):
        x = 36 + i*432; w = 396; r = b/a
        o += text(seq, x, 62, 28, 800, INK) + text(note, x+text_w(seq, 28, 800)+12, 62, 22, 400, SOFT)
        o += text(pct, x-4, 168, 104, 800, HOT) + text('less error', x+text_w(pct, 104, 800)+10, 168, 28, 600, INK)
        o += f'<rect x="{x}" y="200" width="{w}" height="34" rx="6" fill="#2b6b76"/>' + text(f'Default  {a:.3f} m', x+14, 225, 22, 600, INK)
        o += f'<rect x="{x}" y="246" width="{w}" height="34" rx="6" fill="#0e2e36"/><rect class="b{i}" x="{x}" y="246" width="{w*r:.0f}" height="34" rx="6" fill="{HOT}"/>' + text(f'Weighted  {b:.3f} m', x+14, 271, 22, 600, '#06191f')
        css += f'.b{i}{{transform-box:fill-box;transform-origin:0 50%;animation:b{i} 6s ease-in-out infinite}}@keyframes b{i}{{0%,12%{{transform:scaleX({1/r:.3f})}}34%,92%{{transform:none}}100%{{transform:scaleX({1/r:.3f})}}}}'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 312" role="img" aria-label="Absolute trajectory error, default versus rotation-weighted. KITTI 05: 0.661 to 0.364 metres. KITTI 08: 2.524 to 2.126 metres."><style>{css}{CALM}</style><rect width="900" height="312" rx="16" fill="{C["bg"]}"/>{o}</svg>'

def route():
    stops = [('2022', 'Started at', 'MedTech'), ('2024', 'STM32 door', 'sensor'), ('2025', 'Landmine', 'robot'), ('2025', 'Joined LiDAR', 'SLAM research'), ('2026', 'Loop closure', 'results'), ('2027', 'Graduation', '')]
    ys = [92, 66, 98, 70, 96, 62]; xs = [90+i*144 for i in range(6)]
    d = f'M-10 {ys[0]}H{xs[0]}' + ''.join(f'C{xs[i]+72} {ys[i]} {xs[i+1]-72} {ys[i+1]} {xs[i+1]} {ys[i+1]}' for i in range(5))
    now = d.rsplit('C', 1)[0]
    o = f'<path d="{d}H910" fill="none" stroke="#14404a" stroke-width="22"/><path d="{d}H910" fill="none" stroke="#3c7f8b" stroke-width="2.5" stroke-dasharray="12 12"/><path d="{now}" fill="none" stroke="{HOT}" stroke-width="6"/>'
    for i, (y, a, b) in enumerate(stops):
        c = HOT if i < 5 else '#3c7f8b'
        o += (f'<circle class="u" cx="{xs[i]}" cy="{ys[i]}" r="15" fill="{HOT}"/>' if i == 4 else '') + f'<circle cx="{xs[i]}" cy="{ys[i]}" r="11" fill="{C["bg"]}" stroke="{c}" stroke-width="6"/>'
        o += text(y, xs[i], 154, 28, 800, INK, 'middle') + text(a, xs[i], 183, 20, 400, SOFT, 'middle') + (text(b, xs[i], 207, 20, 400, SOFT, 'middle') if b else '')
    o += f'<circle class="car" r="7" fill="#fff" style="offset-path:path(\'{now}\')"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 232" role="img" aria-label="My route: ' + '; '.join(f'{y} {a} {b}'.strip() for y, a, b in stops) + f'."><style>.car{{animation:g 7s ease-in-out infinite}}@keyframes g{{from{{offset-distance:0%}}80%,100%{{offset-distance:100%}}}}.u{{transform-box:fill-box;transform-origin:center;animation:u 2s ease-out infinite}}@keyframes u{{to{{transform:scale(2.4);opacity:0}}}}{CALM}</style><defs><clipPath id="r"><rect width="900" height="232" rx="16"/></clipPath></defs><g clip-path="url(#r)"><rect width="900" height="232" fill="{C["bg"]}"/>{o}</g></svg>'

def text_w(s, size, w):
    f = F[w]; g = f.getGlyphSet(); cm = f.getBestCmap(); return sum(g[cm[ord(c)]].width for c in s)*size/f['head'].unitsPerEm

def button(label, fill, ink):
    w = text_w(label, 25, 800) + 52
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*.8:.0f}" height="42" viewBox="0 0 {w:.0f} 52" role="img" aria-label="{label}"><rect width="{w:.0f}" height="52" rx="12" fill="{fill}"/>{text(label, w/2, 35, 25, 800, ink, "middle")}</svg>'

out = {'hero': hero(), 'toolbox': chip(C), 'result': result(), 'route': route(), 'btn-email': button('Email me', HOT, '#06191f'), 'btn-linkedin': button('LinkedIn', '#1f6f7c', INK)}
out |= {f'card-{k}': v for k, v in cards().items()}
for k, v in out.items(): (here.parent / f'{k}.svg').write_text(v); print(k, len(v)//1024, 'KB')

