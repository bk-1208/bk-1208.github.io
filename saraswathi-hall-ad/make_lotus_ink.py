"""Hand-drawn (pen & ink) lotus artwork, after the engraved reference:
maroon petals, gold ink outlines with nib-like taper and wobble, irregular hatching,
a dry-brush grain on the ink. Writes SVGs; render_art.js rasterises them at print res."""
import math, random, sys

GOLD = "#dcb578"
GOLD_D = "#b08a52"
FILLS = ["#7c2428", "#6c1d22", "#86292d", "#61191d"]

rnd = random.Random(3)

# ---------- smooth 1-D noise for wobble ----------
class Noise1D:
    def __init__(self, seed, n=64):
        r = random.Random(seed)
        self.v = [r.uniform(-1, 1) for _ in range(n)]
    def __call__(self, x):
        n = len(self.v); x = x % (n - 1); i = int(x); f = x - i
        f = f * f * (3 - 2 * f)
        return self.v[i] * (1 - f) + self.v[i + 1] * f

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
            u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1])

def petal_outline(L, w, b, n=36):
    B = b * L
    right = [bez((0, 0), (w*1.05 + .15*B, -.18*L), (w*.85 + .7*B, -.68*L), (B, -L), i/n) for i in range(n + 1)]
    left = [bez((B, -L), (-w*.85 + .8*B, -.72*L), (-w*1.05 + .1*B, -.2*L), (0, 0), i/n) for i in range(1, n + 1)]
    return right + left

def xform(pts, ang, ox, oy):
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    return [(ox + x*c - y*s, oy + x*s + y*c) for x, y in pts]

def wobble(pts, amp, seed, closed=False):
    nz = Noise1D(seed)
    out = []
    for i, (x, y) in enumerate(pts):
        j0, j1 = pts[max(i-1, 0)], pts[min(i+1, len(pts)-1)]
        dx, dy = j1[0]-j0[0], j1[1]-j0[1]; d = math.hypot(dx, dy) or 1
        nx, ny = -dy/d, dx/d
        k = nz(i * .35) * amp
        out.append((x + nx*k, y + ny*k))
    return out

def ink(pts, wmax, seed, wmin=.05, color=GOLD, opacity=1.0, taper=(.25, .35)):
    """Tapered, slightly uneven pen stroke as a filled polygon."""
    nz = Noise1D(seed + 99)
    n = len(pts); L = [], []
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        t = i / (n - 1)
        a, b_ = taper
        f = min(1, t / a if a else 1, (1 - t) / b_ if b_ else 1)
        wdt = wmin + (wmax - wmin) * (f ** .7) * (.75 + .25 * nz(i * .5))
        j0, j1 = pts[max(i-1, 0)], pts[min(i+1, n-1)]
        dx, dy = j1[0]-j0[0], j1[1]-j0[1]; d = math.hypot(dx, dy) or 1
        nx, ny = -dy/d, dx/d
        left.append((x + nx*wdt/2, y + ny*wdt/2)); right.append((x - nx*wdt/2, y - ny*wdt/2))
    poly = left + right[::-1]
    d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in poly) + "Z"
    return f'<path d="{d}" fill="{color}" opacity="{opacity:.2f}"/>'

def poly_d(pts):
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + "Z"

def halfw(t, w):
    return w * .82 * (math.sin(math.pi * min(max(t, 0), 1)) ** .85) * (1 - .25*t)

clip_id = [0]

def petal(L, w, ang, ox, oy, b=0.0, fill=None, hatch=12, shade_side=None, seed=0):
    r = random.Random(seed)
    fill = fill or r.choice(FILLS)
    base = petal_outline(L, w, b)
    shape = wobble(xform(base, ang, ox, oy), .35, seed)
    clip_id[0] += 1; cid = f"c{clip_id[0]}"
    bw = xform([(x*.8, y*.55) for x, y in base], ang, ox, oy)
    out = [f'<clipPath id="{cid}"><path d="{poly_d(shape)}"/></clipPath>',
           f'<g filter="url(#wash)"><path d="{poly_d(shape)}" fill="{fill}"/>',
           f'<path d="{poly_d(wobble(bw, .5, seed+3))}" fill="#2a0a0c" opacity=".3" clip-path="url(#{cid})"/></g>',
           f'<g filter="url(#dry)"><g clip-path="url(#{cid})">']
    # hatching: fan of strokes from the base toward the tip, denser on the shaded side
    side = shade_side if shade_side is not None else (1 if ang < 0 else -1)
    B = b * L
    for k in range(hatch):
        u = r.random() ** 1.5 * side if r.random() < .75 else r.uniform(-1, 1)
        t0 = .04 + r.random() * .12
        t1 = .45 + r.random() * .45
        p0 = (u * halfw(t0, w) * .5, -t0 * L)
        p3 = (u * halfw(t1, w) * .8 + B * t1, -t1 * L)
        pm = (u * halfw((t0+t1)/2, w) * 1.05 + B * (t0+t1)/2 * .9, -(t0+t1)/2 * L)
        pts = [bez(p0, pm, pm, p3, i/14) for i in range(15)]
        pts = wobble(xform(pts, ang, ox, oy), .12, seed * 31 + k)
        out.append(ink(pts, .22 + r.random()*.2, seed*17 + k, color=GOLD if r.random() < .7 else GOLD_D,
                       opacity=.55 + r.random()*.4, taper=(.15, .5)))
    out.append('</g>')
    # outline: drawn as two strokes (each side), so the line breaks naturally at the tip
    n = len(shape) // 2
    out.append(ink(shape[:n + 2], .85, seed + 5, taper=(.12, .2)))
    out.append(ink(shape[n:] + shape[:1], .7, seed + 6, taper=(.2, .12), opacity=.95))
    # a second, fainter "re-stroke" on part of the outline, as a hand would
    if r.random() < .6:
        s = r.randint(4, n - 10); seg = wobble(shape[s:s + 10], .25, seed + 9)
        out.append(ink(seg, .3, seed + 7, opacity=.6))
    out.append('</g>')
    return "\n".join(out)

def bloom(seed, scale=1.0):
    r = random.Random(seed)
    j = lambda v, a=3: v + r.uniform(-a, a)
    P = []
    spec = [  # (L, w, ang, ox, oy, b)
        (34, 12, -112, -5, 2, -.25), (34, 12, 112, 5, 2, .25),         # sepals, drooping
        (42, 15, -72, -4, 0, -.2), (42, 15, 72, 4, 0, .2),             # outer, opening
        (50, 15, -38, -3, -2, -.1), (50, 15, 38, 3, -2, .1),           # back
        (55, 14, 1, 0, -3, .03),                                       # centre back (tallest)
        (40, 16, -54, -4, 2, -.14), (40, 16, 54, 4, 2, .14),           # outer front
        (47, 17, -22, -2, 1, -.06), (47, 17, 22, 2, 1, .06),           # mid front
        (44, 18.5, -3, 0, 3, -.02),                                    # front
    ]
    for i, (L, w, a, ox, oy, b) in enumerate(spec):
        P.append(petal(L * j(1, .04), w, j(a), ox, oy, b, hatch=10 + int(L / 5), seed=seed * 100 + i))
    return "\n".join(P)

def stem(points, seed, w=1.1):
    pts = []
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        for k in range(12):
            t = k / 12
            pts.append((a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t))
    pts.append(points[-1])
    pts = wobble(pts, .35, seed)
    # two edges of the stem, plus faint hatch on one side
    o = []
    for side, wd, op in ((-1, .75, .95), (1, .6, .8)):
        edge = [(x + side * w, y) for x, y in pts]
        o.append(ink(wobble(edge, .2, seed + side * 7), wd, seed + side, opacity=op, taper=(.05, .05)))
    r = random.Random(seed)
    for i in range(0, len(pts) - 2, 3):
        x, y = pts[i]
        o.append(ink([(x - w*.9, y), (x - w*.1, y - 1.2)], .22, seed + i, opacity=.45 + r.random()*.3, taper=(.3, .3)))
    return "\n".join(o)

def leaf(cx, cy, rx, ry, ang, seed):
    r = random.Random(seed)
    pts = [(cx + rx * math.cos(t) * (1 - .18 * (math.sin(t) > 0)), cy + ry * math.sin(t))
           for t in [i / 60 * 2 * math.pi for i in range(61)]]
    pts = wobble(xform([(x - cx, y - cy) for x, y in pts], ang, cx, cy), .5, seed)
    o = [f'<path d="{poly_d(pts)}" fill="#3d1418" fill-opacity=".35"/>', ink(pts, .6, seed, opacity=.8, taper=(.05, .05))]
    for k in range(9):  # radial veins
        t = math.pi * (k / 8) * .95 + .08
        p_end = xform([(rx * .9 * math.cos(t), -ry * .85 * math.sin(t))], ang, cx, cy)[0]
        line = [(cx + (p_end[0]-cx) * s/10, cy + (p_end[1]-cy) * s/10 + math.sin(s/10*math.pi)*.8) for s in range(11)]
        o.append(ink(wobble(line, .2, seed + k), .26, seed + k, opacity=.45 + r.random()*.2, taper=(.1, .6)))
    return "\n".join(o)

FILTERS = """
<filter id="rough" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="4" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="0.55" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="wash" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.08" numOctaves="3" seed="5" result="w"/>
  <feColorMatrix in="w" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -.9 1.35" result="wa"/>
  <feComposite in="SourceGraphic" in2="wa" operator="in" result="tinted"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.45" numOctaves="2" seed="7" result="n"/>
  <feDisplacementMap in="tinted" in2="n" scale="0.6" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="dry" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves="3" seed="9" result="g"/>
  <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.2 1.85" result="mask"/>
  <feComposite in="SourceGraphic" in2="mask" operator="in" result="inked"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves="2" seed="2" result="n"/>
  <feDisplacementMap in="inked" in2="n" scale="0.5" xChannelSelector="R" yChannelSelector="G"/>
</filter>
"""

def wrap(body, vb):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><defs>{FILTERS}</defs>'
            f'{body}</svg>')

def bloom_svg(seed):
    return wrap(bloom(seed), "-62 -62 124 86")

def stems_svg():
    # two blooms on tall stems with a leaf, after the reference
    b1 = f'<g transform="translate(36,62) rotate(-6) scale(.74)">{bloom(21)}</g>'
    b2 = f'<g transform="translate(24,150) rotate(5) scale(.66)">{bloom(22)}</g>'
    s1 = stem([(36, 64), (40, 110), (42, 170), (41, 236)], 5)
    s2 = stem([(24, 152), (30, 190), (36, 236)], 6, w=1.0)
    lf = leaf(22, 214, 24, 7, -16, 8)
    return wrap(f'<g filter="url(#dry)">{lf + s2 + s1}</g>' + b2 + b1, "-14 0 92 240")

if __name__ == "__main__":
    out = sys.argv[1]
    open(f"{out}/ink-bloom-a.svg", "w").write(bloom_svg(1))
    open(f"{out}/ink-bloom-b.svg", "w").write(bloom_svg(7))
    open(f"{out}/ink-stems.svg", "w").write(stems_svg())
