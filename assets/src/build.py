"""Builds the README graphics (light and dark). Usage: python3 build.py <folder with Overpass woff2 files>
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

T = {'dark': dict(bg='#210c33', ink='#fbf8ff', soft='#cdbfdd', line='#4a2f63', hot='#fde725', lo=.38, hi=1, chip='#0f0518'),
     'light': dict(bg='#efeaf6', ink='#210c33', soft='#58456b', line='#cfc2de', hot='#d0306b', lo=0, hi=.68, chip='#2b1140')}

def hero(c):
    raw = json.load(open(here / 'kitti05_weighted.json'))
    xs, ys = zip(*raw); k = 352 / (max(ys) - min(ys)); ox = 882 - max(xs)*k; oy = 36 - min(ys)*k
    P = [(x*k + ox, y*k + oy) for x, y in raw]
    S = [0]
    for a, b in zip(P, P[1:]): S.append(S[-1] + math.dist(a, b))
    L = S[-1]; m = k * M_PT
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in P)
    segs = ''; n = 60; i = 0
    for j in range(n):
        q = [P[i]]
        while i < len(P)-1 and S[i+1] <= L*(j+1)/n + 1e-6: i += 1; q.append(P[i])
        if len(q) > 1: segs += f'<path stroke="{ramp(j/(n-1), c["lo"], c["hi"])}" d="M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + '"/>'
    # places where the car comes back to a street it has already driven
    rev = []; inside = False
    for a in range(len(P)):
        near = any(math.dist(P[a], P[b]) < 5*m for b in range(a) if S[a]-S[b] > 120*m)
        if near and not inside: rev.append((P[a], S[a]/L))
        inside = near
    D, E = 18, .8
    rings = ''.join(f'<circle class="r" cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="9" style="animation-delay:{t*D*E:.2f}s"/>' for p, t in rev)
    sx = 40
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 420" role="img" aria-label="Yassine Mtibaa, robotics and embedded systems. Animated map of a LiDAR SLAM trajectory.">
<style>
.t{{stroke-dasharray:{L:.0f};animation:d {D}s linear infinite}}
.c{{offset-path:path("{d}");offset-rotate:0deg;animation:m {D}s linear infinite}}
.b{{animation:s 1.6s linear infinite}}
.r{{fill:none;stroke:{c['hot']};stroke-width:2.5;opacity:0;transform-box:fill-box;transform-origin:center;animation:p {D}s ease-out infinite}}
@keyframes d{{0%{{stroke-dashoffset:{L:.0f}}}{E*100:.0f}%,100%{{stroke-dashoffset:0}}}}
@keyframes m{{0%{{offset-distance:0%}}{E*100:.0f}%,100%{{offset-distance:100%}}}}
@keyframes s{{to{{transform:rotate(360deg)}}}}
@keyframes p{{0%{{opacity:1;transform:scale(.4)}}9%{{opacity:0;transform:scale(3.2)}}100%{{opacity:0}}}}
@media(prefers-reduced-motion:reduce){{.t,.c,.b,.r{{animation:none}}.c{{offset-distance:100%}}}}
</style>
<defs><mask id="k" maskUnits="userSpaceOnUse" x="0" y="0" width="900" height="420"><path class="t" d="{d}" fill="none" stroke="#fff" stroke-width="12"/></mask></defs>
<rect width="900" height="420" rx="14" fill="{c['bg']}"/>
<path d="{d}" fill="none" stroke="{c['line']}" stroke-width="3" stroke-linejoin="round"/>
<g mask="url(#k)" fill="none" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">{segs}</g>
{rings}
<g class="c"><circle r="30" fill="{c['hot']}" opacity=".13"/><g class="b"><path d="M0 0L30 0A30 30 0 0 0 21.2 -21.2Z" fill="{c['hot']}" opacity=".55"/></g><circle r="6.5" fill="{c['hot']}" stroke="{c['bg']}" stroke-width="2.5"/></g>
{text('Yassine', sx-4, 130, 84, 800, c['ink'])}
{text('Mtibaa', sx-4, 212, 84, 800, c['ink'])}
{text('Robots that know', sx, 272, 29, 600, c['soft'])}
{text('where they are.', sx, 308, 29, 600, c['soft'])}
<path d="M{sx} 372v8h{100*m:.1f}v-8" fill="none" stroke="{c['soft']}" stroke-width="2"/>
{text('100 m', sx+100*m+12, 384, 20, 400, c['soft'])}
</svg>''', len(rev)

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
{text('Tunis, Tunisia', 450, 230, 22, 400, '#cdbfdd', 'middle')}
</svg>'''

M_PT = json.load(open(here / 'scale.json'))['pt_per_metre']
for name, c in T.items():
    svg, n = hero(c); (here.parent / f'hero-{name}.svg').write_text(svg)
    (here.parent / f'toolbox-{name}.svg').write_text(chip(c)); print(name, n, 'revisits', len(svg)//1024, 'KB')
