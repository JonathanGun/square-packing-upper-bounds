# Draws each packing next to the record it replaced, for the README and the site.
# before: jlevy/squares packing/witnesses/known-best/n-NNN.yaml at 31ddae6 (the record when we filed)
# after:  n-NNN-candidate.yaml in this repository
# usage: python3 draw.py   (needs pyyaml and pillow; downloads the five old records once)
import math, os, urllib.request
from fractions import Fraction
import yaml
from PIL import Image, ImageDraw

NS = (127, 204, 232, 264, 305)
OLD = 'https://raw.githubusercontent.com/jlevy/squares/31ddae6/packing/witnesses/known-best/n-{}.yaml'
OUT = 'docs/img'
BG, AXIS, NUDGE, TILT, EDGE, BOX = (11, 16, 32), (61, 75, 140), (108, 86, 168), (79, 214, 182), (11, 16, 32), (226, 230, 240)
# indigo: axis-aligned; lilac: turned under 2 degrees (a nudge, not a tilt); teal: tilted
f = lambda v: float(Fraction(str(v)))
Loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

def squares(path):
    w = yaml.load(open(path), Loader=Loader)['witness']
    out = []
    for s in w['squares']:
        if 'corners' in s:
            P = [(f(x), f(y)) for x, y in s['corners']]
        else:
            cx, cy = map(f, s['center']); ux, uy = map(f, s['basis']); vx, vy = -uy, ux
            P = [(cx + (a * ux + b * vx) / 2, cy + (a * uy + b * vy) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        ex, ey = P[1][0] - P[0][0], P[1][1] - P[0][1]
        turn = abs(math.degrees(math.atan2(ey, ex))) % 90
        out.append((P, min(turn, 90 - turn)))
    return f(w['side']), out

def draw(side, sq, scale_side, path, W=900, SS=3):
    # Both pictures of a pair share one scale, so the smaller box looks smaller.
    im = Image.new('RGB', (W * SS, W * SS), BG); d = ImageDraw.Draw(im)
    m = 0.04 * W * SS; k = (W * SS - 2 * m) / scale_side
    T = lambda x, y: (m + k * x, W * SS - m - k * y)
    for P, t in sq:
        d.polygon([T(*p) for p in P], fill=AXIS if t < 1e-6 else NUDGE if t < 2 else TILT, outline=EDGE, width=max(1, SS))
    d.rectangle([T(0, side), T(side, 0)], outline=BOX, width=2 * SS)
    im.resize((W, W), Image.LANCZOS).quantize(64).save(path, optimize=True)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); os.makedirs('.cache', exist_ok=True)
    for n in NS:
        old = f'.cache/record-n-{n}.yaml'
        if not os.path.exists(old): urllib.request.urlretrieve(OLD.format(n), old)
        (s0, q0), (s1, q1) = squares(old), squares(f'n-{n}-candidate.yaml')
        assert len(q0) == len(q1) == n, (n, len(q0), len(q1))
        draw(s0, q0, s0, f'{OUT}/n-{n}-before.png'); draw(s1, q1, s0, f'{OUT}/n-{n}-after.png')
        print(n, f'{s0:.12f} -> {s1:.12f}', 'tilted', sum(t >= 2 for _, t in q0), '->', sum(t >= 2 for _, t in q1))
