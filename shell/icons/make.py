#!/usr/bin/env python3
"""Every icon of the shell, from one place: lucide.json (Lucide 1.8, ISC) and the few marks below.

Writes shell/bar/bar_art.blood, the top bar's icons as pictures (how much of each pixel they
cover, at the pixel sizes the screens show), and shell/bar/glyph_shapes.blood, the same icons as
lines and curves for the panels. Needs rsvg-convert and magick.
Run it after changing an icon: shell/icons/make.py"""
import json, math, pathlib, re, subprocess, tempfile

HERE = pathlib.Path(__file__).resolve().parent
SIZES = (18, 20, 36)   # one picture pixel per drawn pixel: 100 %, below 100 %, from 150 % on
PEN = 1.75             # as Vell draws them; PEN in glyphs.blood is the same

path = lambda d: ['path', {'d': d}]
LUCIDE = json.loads((HERE / 'lucide.json').read_text())
MARKS = {
    # Threadgate's gate; the thread runs through it while the VPN is up
    'gate': [['rect', dict(x=6, y=4, width=12, height=16, rx=4)]],
    'gate-full': [['rect', dict(x=6, y=4, width=12, height=16, rx=4)], path('M1.5 13.8C8.5 14.8 15.5 9.2 22.5 10.2')],
    # the screen is filmed
    'film': [['circle', dict(cx=12, cy=12, r=9)], ['circle', dict(cx=12, cy=12, r=3, solid=1)]],
    'sleep': [path('M5 7h6l-6 7h6'), path('M14 12h5l-5 6h5')],
}
# solid: as a ring it would be lost at this size
LUCIDE['bell-dot'][-1][1]['solid'] = 1
# the shell's name -> Lucide's, where they differ
NAMES = {'bell-full': 'bell-dot', 'update': 'download', 'close': 'x', 'lyrics': 'text-align-start'}
SAME = [n for n in LUCIDE if n not in NAMES.values()]
ICONS = {**{n: LUCIDE[n] for n in SAME}, **{n: LUCIDE[l] for n, l in NAMES.items()}, **MARKS}
IN_BAR = ['volume-x', 'volume', 'volume-1', 'volume-2', 'wifi', 'wifi-high', 'wifi-low', 'wifi-off', 'bluetooth',
          'bluetooth-connected', 'bluetooth-off', 'battery', 'battery-low', 'battery-medium', 'battery-full',
          'battery-charging', 'battery-warning', 'bell', 'bell-full', 'bell-off', 'mic', 'update', 'gauge', 'gate', 'gate-full', 'film']


def arc(x0, y0, rx, ry, turn, large, sweep, x, y):
    """An SVG arc as cubic curves (SVG 1.1, appendix F.6)."""
    if (x0, y0) == (x, y): return []
    if not rx or not ry: return [('L', x, y)]
    t = math.radians(turn); c, s = math.cos(t), math.sin(t)
    dx, dy = (x0 - x) / 2, (y0 - y) / 2
    a, b = c * dx + s * dy, c * dy - s * dx
    grow = (a / rx) ** 2 + (b / ry) ** 2
    if grow > 1: rx, ry = rx * math.sqrt(grow), ry * math.sqrt(grow)
    under = (rx * b) ** 2 + (ry * a) ** 2
    k = math.sqrt(max(0, (rx * ry) ** 2 - under) / under) * (-1 if large == sweep else 1)
    cx1, cy1 = k * rx * b / ry, -k * ry * a / rx
    cx, cy = c * cx1 - s * cy1 + (x0 + x) / 2, s * cx1 + c * cy1 + (y0 + y) / 2
    begin = math.atan2((b - cy1) / ry, (a - cx1) / rx)
    span = math.atan2((-b - cy1) / ry, (-a - cx1) / rx) - begin
    if sweep and span < 0: span += 2 * math.pi
    if not sweep and span > 0: span -= 2 * math.pi
    n = math.ceil(abs(span) / (math.pi / 2) - 1e-9); step = span / n
    h = 4 / 3 * math.tan(step / 4)
    at = lambda px, py: (c * rx * px - s * ry * py + cx, s * rx * px + c * ry * py + cy)
    out = []
    for i in range(n):
        p, q = begin + i * step, begin + (i + 1) * step
        out.append(('C', *at(math.cos(p) - h * math.sin(p), math.sin(p) + h * math.cos(p)),
                    *at(math.cos(q) + h * math.sin(q), math.sin(q) - h * math.cos(q)), *at(math.cos(q), math.sin(q))))
    return out


TAKES = dict(M=2, L=2, H=1, V=1, C=6, S=4, Q=4, A=7, Z=0)
NUMBER = re.compile(r'[\s,]*([+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?)')


def pieces(d):
    """A path as a list of strokes, each a start and its lines and curves, all absolute."""
    strokes, i, x, y, hold = [], 0, 0.0, 0.0, None
    while i < len(d):
        if d[i] in ' ,\n': i += 1; continue
        cmd = d[i]; i += 1; up = cmd.upper(); first = True
        while True:
            args = []
            for n in range(TAKES[up]):
                if up == 'A' and n in (3, 4):   # flags may stand without a gap
                    while d[i] in ' ,': i += 1
                    args.append(int(d[i])); i += 1; continue
                m = NUMBER.match(d, i)
                args.append(float(m[1])); i = m.end()
            ox, oy = (x, y) if cmd.islower() else (0, 0)
            if up == 'Z':
                sx, sy = strokes[-1][0]
                if (x, y) != (sx, sy): strokes[-1][1].append(('L', sx, sy))
                x, y = sx, sy
            elif up == 'M' and first: x, y = ox + args[0], oy + args[1]; strokes.append(((x, y), []))
            else:
                if up == 'A': new = arc(x, y, *args[:5], ox + args[5], oy + args[6])
                elif up in 'ML': new = [('L', ox + args[0], oy + args[1])]
                elif up == 'H': new = [('L', ox + args[0], y)]
                elif up == 'V': new = [('L', x, oy + args[0])]
                else:
                    p = [v + (oy if n % 2 else ox) for n, v in enumerate(args)]
                    if up == 'S': p = [2 * x - hold[0] if hold else x, 2 * y - hold[1] if hold else y] + p
                    if up == 'Q': p = [x + 2 / 3 * (p[0] - x), y + 2 / 3 * (p[1] - y), p[2] + 2 / 3 * (p[0] - p[2]), p[3] + 2 / 3 * (p[1] - p[3]), p[2], p[3]]
                    new = [('C', *p)]
                strokes[-1][1].extend(new)
                if new: x, y = new[-1][-2:]
                hold = new[-1][3:5] if new and new[-1][0] == 'C' else None
            first = False
            if up == 'Z' or not NUMBER.match(d, i): break
    return strokes


def as_path(tag, a):
    a = {k: v if k in ('d', 'points') else float(v) for k, v in a.items() if k not in ('solid', 'fill')}
    if tag == 'path': return a['d']
    if tag == 'line': return f"M{a['x1']} {a['y1']}L{a['x2']} {a['y2']}"
    if tag in ('polyline', 'polygon'): return 'M' + a['points'] + ('Z' if tag == 'polygon' else '')
    if tag == 'circle': return f"M{a['cx'] - a['r']} {a['cy']}a{a['r']} {a['r']} 0 1 1 {2 * a['r']} 0a{a['r']} {a['r']} 0 1 1 {-2 * a['r']} 0"
    x, y, w, h, r = a['x'], a['y'], a['width'], a['height'], a.get('rx', a.get('ry', 0))
    return f'M{x + r} {y}h{w - 2 * r}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r}a{r} {r} 0 0 1 {-r} {r}h{2 * r - w}a{r} {r} 0 0 1 {-r} {-r}v{2 * r - h}a{r} {r} 0 0 1 {r} {-r}z'


def num(v): return f'{v:.2f}'.rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < 0.005 else f'{v:.2f}'.rstrip('0').rstrip('.')


def shapes(nodes):
    """For Pen.shape in glyphs.blood: `P` a line through points, `C` curves that follow each other."""
    out = []
    for tag, a in nodes:
        if a.get('solid'): out.append([filled([[tag, a]], num(float(a['cx'])), num(float(a['cy'])))])
        for at, parts in pieces(as_path(tag, a)):
            kind = None
            for p in parts:
                k = 'P' if p[0] == 'L' else 'C'
                if k != kind: out.append([k, *map(num, at)]); kind = k
                out[-1] += map(num, p[1:]); at = p[-2:]
    return '; '.join(' '.join(s) for s in out)


def filled(nodes, x, y):
    """The same, filled: a fan from a point that sees the whole outline."""
    points = []
    for at, parts in pieces(as_path(*nodes[0])):
        points.append(at)
        for p in parts:
            if p[0] == 'L': points.append(p[1:])
            else:
                for n in range(1, 9):
                    t = n / 8; u = 1 - t
                    points.append(tuple(u**3 * at[k] + 3 * u * u * t * p[1 + k] + 3 * u * t * t * p[3 + k] + t**3 * p[5 + k] for k in (0, 1)))
            at = p[-2:]
    return f'F {x} {y} ' + ' '.join(f'{num(a)} {num(b)}' for a, b in points)


def cover(nodes, side, tmp):
    svg, png = tmp / 'i.svg', tmp / 'i.png'
    body = ''.join(f'<path d="{as_path(*n)}"' + (' fill="#fff"' if n[1].get('solid') else '') + '/>' for n in nodes)
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{side}" height="{side}" viewBox="0 0 24 24" fill="none" '
                   f'stroke="#fff" stroke-width="{PEN}" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
    subprocess.run(['rsvg-convert', svg, '-o', png], check=True)
    raw = subprocess.run(['magick', png, '-alpha', 'extract', '-depth', '8', 'gray:-'], check=True, capture_output=True).stdout
    assert len(raw) == side * side
    return raw.hex()


HEAD = ['/// Written by shell/icons/make.py: do not edit by hand.', 'namespace bar', '']
out = HEAD + [f'const ART_COUNT: u64 = {len(IN_BAR)}', '', 'fn art_names() -> Vec<str> { [' + ', '.join(f'"{n}"' for n in IN_BAR) + '] }', '']
with tempfile.TemporaryDirectory() as d:
    for side in SIZES:
        out += [f'fn art_{side}(at: u64) -> str {{', '    match at {']
        out += [f'        {i} => "{cover(ICONS[n], side, pathlib.Path(d))}"' for i, n in enumerate(IN_BAR)]
        out += ['        _ => ""', '    }', '}', '']
bar = HERE.parent / 'bar'
(bar / 'bar_art.blood').write_text('\n'.join(out))

lines = {n: shapes(v) for n, v in ICONS.items()}
lines['heart-full'] = filled(LUCIDE['heart'], 12, 12) + '; ' + lines['heart']
lines['arch'] = 'W 1.2 12 3 3 21 8 18.2 12 16.8 16 18.2 21 21 12 3'
out = HEAD + ['fn icon_shapes(name: str) -> str {', '    match name {']
out += [f'        "{n}" => "{lines[n]}"' for n in sorted(lines)] + ['        _ => ""', '    }', '}', '']
(bar / 'glyph_shapes.blood').write_text('\n'.join(out))
