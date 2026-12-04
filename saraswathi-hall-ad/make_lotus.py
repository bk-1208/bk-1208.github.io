"""Draw the lotus artwork as vector SVG, in the style of the Shivanjali reference:
dark maroon petals, brass outline, stippled shading; plus a taupe lotus vine with buds."""
import math, random

BRASS = "#b48e58"
PETAL = "#3b0f13"
PETAL_HI = "#4d151a"
INK = "#1d0a0b"
TAUPE = "#7d6753"
TAUPE_D = "#4a2a22"

def petal_path(L, w, b=0.0):
    # b bends the tip sideways (fraction of length) so outer petals curl outward
    B = b * L
    return (f"M0,0 C{w + .15*B:.2f},{-.22*L:.2f} {w*.6 + .7*B:.2f},{-.72*L:.2f} {B:.2f},{-L:.2f} "
            f"C{-w*.6 + .8*B:.2f},{-.78*L:.2f} {-w + .1*B:.2f},{-.26*L:.2f} 0,0 Z")

def halfwidth(t, w):
    # approximate half-width of the petal at fraction t of its length
    return w * .74 * (math.sin(math.pi * min(max(t, 0), 1)) ** .85) * (1 - .25 * t)

def petal(L, w, ang, ox=0, oy=0, seed=0, fill=PETAL, dots=70, b=0.0, cid=[0]):
    rnd = random.Random(seed)
    cid[0] += 1
    pid = f"p{seed}_{cid[0]}"
    d = petal_path(L, w, b)
    out = [f'<g transform="translate({ox:.2f},{oy:.2f}) rotate({ang:.2f})">',
           f'<clipPath id="{pid}"><path d="{d}"/></clipPath>',
           f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round" opacity=".55"/>',
           f'<path d="{d}" fill="{fill}"/>',
           f'<g clip-path="url(#{pid})">']
    # stipple: dense near the base and along the edges
    for _ in range(dots):
        if rnd.random() < .75:   # dense shading at the base
            t = .04 + rnd.random() ** 1.8 * .5
            edge = rnd.random()
        else:                     # sparse dots along the edges
            t = rnd.random()
            edge = 1 - rnd.random() ** 3 * .35
        side = rnd.choice((-1, 1))
        hw = halfwidth(t, w)
        x = side * hw * edge + b * L * t
        y = -t * L
        r = .22 + rnd.random() * .28
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{BRASS}" opacity="{.45 + rnd.random()*.45:.2f}"/>')
    out.append('</g>')
    # veins
    out.append(f'<path d="M0,{-.12*L:.2f} Q{w*.05 + .4*b*L:.2f},{-.5*L:.2f} {.8*b*L:.2f},{-.82*L:.2f}" fill="none" stroke="{BRASS}" stroke-width=".45" opacity=".75"/>')
    for s in (-1, 1):
        out.append(f'<path d="M0,{-.18*L:.2f} Q{s*w*.42:.2f},{-.45*L:.2f} {s*w*.2:.2f},{-.72*L:.2f}" fill="none" stroke="{BRASS}" stroke-width=".35" opacity=".55"/>')
    out.append(f'<path d="{d}" fill="none" stroke="{BRASS}" stroke-width=".6" stroke-linejoin="round"/>')
    out.append('</g>')
    return "\n".join(out)

def bloom(seed=1):
    parts = []
    r = random.Random(seed)
    j = lambda v: v + (r.random() - .5) * 3   # slight hand-drawn irregularity in angle
    # outer sepals curling down
    for s_ in (-1, 1):
        parts.append(petal(44, 13, j(s_ * 100), ox=s_ * 5, oy=2, b=s_ * .14, seed=seed + 10 + s_, dots=90))
    # back row
    for i, (a, ox) in enumerate(((-74, -7), (74, 7), (-42, -4), (42, 4), (-12, -1), (12, 1))):
        parts.append(petal(54 if abs(a) < 50 else 50, 14, j(a), ox=ox, oy=-2, b=(.1 if a > 0 else -.1) * abs(a) / 74,
                           seed=seed + 20 + i, dots=110))
    # middle row
    for i, (a, ox) in enumerate(((-58, -5), (58, 5), (-26, -2), (26, 2))):
        parts.append(petal(46, 15, j(a), ox=ox, oy=0, b=(.08 if a > 0 else -.08) * abs(a) / 58,
                           seed=seed + 30 + i, fill=PETAL_HI, dots=100))
    # front row: shorter, broader, cupping the centre
    for i, (a, ox) in enumerate(((-36, -3), (36, 3), (0, 0))):
        parts.append(petal(38 if a else 42, 16 if a else 15, j(a) if a else 0, ox=ox, oy=3, b=(.05 if a > 0 else -.05) if a else 0,
                           seed=seed + 40 + i, dots=90))
    body = "\n".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-66 -60 132 78">\n'
            f'<g transform="translate(0,0)">{body}</g></svg>')

def bud_path(L, w):
    return (f"M0,0 C{w:.2f},{-.3*L:.2f} {w*.7:.2f},{-.8*L:.2f} 0,{-L:.2f} "
            f"C{-w*.7:.2f},{-.8*L:.2f} {-w:.2f},{-.3*L:.2f} 0,0 Z")

def mini_flower(x, y, ang, s=1):
    # simplified taupe lotus as in the reference vine
    g = [f'<g transform="translate({x},{y}) rotate({ang}) scale({s})">']
    for a, L, w in ((-60, 15, 6), (60, 15, 6), (-28, 17, 6.5), (28, 17, 6.5), (0, 19, 7)):
        d = petal_path(L, w)
        g.append(f'<path d="{d}" transform="rotate({a})" fill="{TAUPE}" stroke="{TAUPE_D}" stroke-width=".7" stroke-linejoin="round"/>')
    g.append('</g>')
    return "".join(g)

def bud(x, y, ang, s=1):
    s *= 1.25
    d = bud_path(12, 5.2)
    return (f'<g transform="translate({x},{y}) rotate({ang}) scale({s})">'
            f'<path d="{d}" fill="{TAUPE}" stroke="{TAUPE_D}" stroke-width=".7"/>'
            f'<path d="M0,-1.5 Q1.2,-6 0,-10" fill="none" stroke="{TAUPE_D}" stroke-width=".4" opacity=".7"/></g>')

def stem(d):
    return (f'<path d="{d}" fill="none" stroke="{TAUPE_D}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#6e4034" stroke-width="1.7" stroke-linecap="round"/>')

def vine():
    # one tall sprig; origin at bottom-left, grows up and to the right (viewBox 0 0 70 240)
    p = []
    main = "M2,240 C10,200 4,170 14,140 C22,115 18,90 26,62 C30,48 30,40 30,30"
    p.append(stem(main))
    p.append(stem("M14,140 C26,128 40,128 48,140 C52,147 52,152 50,156"))
    p.append(stem("M9,172 C2,160 0,150 2,138"))
    p.append(stem("M21,98 C34,86 50,84 58,92 C62,96 63,100 62,104"))
    p.append(stem("M24,74 C16,66 13,58 14,48"))
    p.append(stem("M5,214 C18,204 30,204 38,212"))
    p.append(mini_flower(30, 30, 0, 1.6))
    p.append(mini_flower(50, 158, 172, 1.05))
    p.append(bud(2, 138, -6, 1.0))
    p.append(bud(62, 105, 168, 1.0))
    p.append(bud(14, 48, -10, .95))
    p.append(bud(38, 212, 60, .9))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 0 80 244">{"".join(p)}</svg>'

open("assets/lotus-bloom.svg", "w").write(bloom(1))
open("assets/lotus-bloom-b.svg", "w").write(bloom(7))
open("assets/lotus-vine.svg", "w").write(vine())
