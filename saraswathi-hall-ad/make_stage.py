"""Illustrated proscenium stage with light beams, drawn in the same gold-ink style as the lotus.
Coordinates are mm in the left page box (0-215 wide incl. bleed), top 172 mm of the page."""
import math, random, sys
from make_lotus_ink import ink, wobble, poly_d, FILTERS, GOLD, GOLD_D

R = random.Random(42)
W, H = 215, 172
CX = 110                     # trim centre of the left page
OX0, OX1, OY0, OY1 = 22, 198, 12, 148   # proscenium opening
FLOOR_BACK_Y, FLOOR_FRONT_Y = 120, 148

def line(p, q, n=24):
    return [(p[0] + (q[0]-p[0])*i/n, p[1] + (q[1]-p[1])*i/n) for i in range(n + 1)]

def quad(p, c, q, n=30):
    return [((1-t)**2*p[0] + 2*(1-t)*t*c[0] + t*t*q[0], (1-t)**2*p[1] + 2*(1-t)*t*c[1] + t*t*q[1])
            for t in [i/n for i in range(n + 1)]]

out = []
seed = [100]
def s():
    seed[0] += 1; return seed[0]

defs = ['''
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#ffe2b0" stop-opacity=".42"/>
  <stop offset=".55" stop-color="#f3c98a" stop-opacity=".16"/>
  <stop offset="1" stop-color="#f3c98a" stop-opacity=".04"/>
</linearGradient>
<radialGradient id="pool" cx=".5" cy=".5" r=".5">
  <stop offset="0" stop-color="#ffd9a0" stop-opacity=".45"/>
  <stop offset="1" stop-color="#ffd9a0" stop-opacity="0"/>
</radialGradient>
<radialGradient id="backglow" cx=".5" cy=".62" r=".6">
  <stop offset="0" stop-color="#5a1d1f" stop-opacity=".9"/>
  <stop offset="1" stop-color="#120405" stop-opacity="0"/>
</radialGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#1b0809"/><stop offset="1" stop-color="#3a1414"/>
</linearGradient>
<filter id="soft" x="-20%" y="-5%" width="140%" height="110%"><feGaussianBlur stdDeviation="1.6"/></filter>
<filter id="softer" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>
''']

# --- depth of the stage: dark opening + soft back glow
out.append(f'<rect x="{OX0}" y="{OY0}" width="{OX1-OX0}" height="{OY1-OY0}" fill="#0f0405" opacity=".82"/>')
out.append(f'<rect x="{OX0}" y="{OY0}" width="{OX1-OX0}" height="{OY1-OY0}" fill="url(#backglow)"/>')

# --- floor with boards converging to a vanishing point
fb0, fb1 = 50, 170
out.append(f'<path d="M{OX0},{FLOOR_FRONT_Y} L{fb0},{FLOOR_BACK_Y} L{fb1},{FLOOR_BACK_Y} L{OX1},{FLOOR_FRONT_Y} Z" fill="url(#floor)"/>')
ink_floor = []
vp = (CX, 40)
for k in range(-9, 10):
    xf = CX + k * 9.5
    t = (FLOOR_BACK_Y - FLOOR_FRONT_Y) / (vp[1] - FLOOR_FRONT_Y)
    xb = xf + (vp[0] - xf) * t
    if OX0 + 2 < xf < OX1 - 2:
        ink_floor.append(ink(wobble(line((xb, FLOOR_BACK_Y), (xf, FLOOR_FRONT_Y)), .15, s()), .22, s(), color=GOLD_D, opacity=.35, taper=(.2, .05)))
ink_floor.append(ink(wobble(line((fb0, FLOOR_BACK_Y), (fb1, FLOOR_BACK_Y), 40), .2, s()), .35, s(), color=GOLD_D, opacity=.5))

# --- light pools on the floor and beams from the truss
lamps = [66, 88, CX, 132, 154]
targets = [(70, 136), (92, 133), (CX, 138), (128, 133), (150, 136)]
for (lx, (tx, ty)) in zip(lamps, targets):
    out.append(f'<ellipse cx="{tx}" cy="{ty}" rx="17" ry="5.5" fill="url(#pool)"/>')
beams = []
for (lx, (tx, ty)) in zip(lamps, targets):
    ly = 41
    beams.append(f'<path d="M{lx-1.6},{ly} L{lx+1.6},{ly} L{tx+15},{ty} L{tx-15},{ty} Z" fill="url(#beam)" filter="url(#soft)"/>')
out.append('<g style="mix-blend-mode:screen">' + "".join(beams) + '</g>')
out.append(f'<ellipse cx="{CX}" cy="{FLOOR_FRONT_Y-8}" rx="30" ry="6" fill="url(#pool)" filter="url(#softer)"/>')

# --- truss and lamps (ink)
ink_truss = [ink(wobble(line((54, 38), (166, 38), 60), .15, s()), .5, s(), taper=(.03, .03)),
             ink(wobble(line((54, 36.4), (166, 36.4), 60), .15, s()), .3, s(), opacity=.7, taper=(.03, .03))]
for lx in lamps:
    body = [(lx-2.2, 38.6), (lx+2.2, 38.6), (lx+1.6, 42.2), (lx-1.6, 42.2), (lx-2.2, 38.6)]
    out.append(f'<path d="{poly_d(body)}" fill="#1a0809"/>')
    ink_truss.append(ink(wobble(body, .05, s()), .35, s(), taper=(.02, .02)))

# --- side curtains: maroon wash + gold ink folds
def curtain(side):
    # side=-1 left, +1 right; build in left-curtain coords then mirror around CX
    outer, top_in = OX0 - 1, 54
    tie = (37, 96)
    shape = [(outer, OY0)] + quad((top_in, OY0), (46, 60), tie, 24)[0:] + quad(tie, (38, 120), (47, OY1 + 1), 18)[1:] + [(outer, OY1 + 1)]
    folds = []
    for k in range(1, 8):
        f = k / 8
        x_top = outer + (top_in - outer) * f
        x_tie = outer + (tie[0] - outer) * (.25 + .75 * f)
        x_bot = outer + (47 - outer) * f * .95
        pts = quad((x_top, OY0 + 2), (x_top - 1 + f * 3, 60), (x_tie, tie[1]), 22) + quad((x_tie, tie[1]), (x_tie - 2, 122), (x_bot, OY1), 14)[1:]
        folds.append(pts)
    tieband = quad((outer, tie[1] - 3), (outer + 10, tie[1] + 3), (tie[0] + 1, tie[1] - 1), 16)
    if side > 0:
        mirror = lambda pts: [(2 * CX + 0.0 - x + (OX0 + OX1 - 2 * CX), y) for x, y in pts]
        shape, folds, tieband = mirror(shape), [mirror(f) for f in folds], mirror(tieband)
    fill = f'<path d="{poly_d(wobble(shape, .3, s()))}" fill="#5e181c"/>'
    shade = f'<path d="{poly_d(wobble(shape, .3, s()))}" fill="#1a0607" opacity=".25"/>'
    inks = [ink(wobble(f, .25, s()), .28 + R.random() * .12, s(), opacity=.55 + R.random() * .3, taper=(.1, .2)) for f in folds]
    inks.append(ink(wobble(shape[:-1], .2, s()), .7, s(), taper=(.02, .02)))
    inks.append(ink(wobble(tieband, .2, s()), 1.1, s(), taper=(.15, .15)))
    return fill + shade, "".join(inks)

cl_fill, cl_ink = curtain(-1)
cr_fill, cr_ink = curtain(1)
out.append(cl_fill + cr_fill)

# --- valance: scalloped swags across the top with ink folds and small jabots
val_fill, val_ink = [], []
n_sw = 5
sw = (OX1 - OX0) / n_sw
for i in range(n_sw):
    x0 = OX0 + i * sw; x1 = x0 + sw
    bottom = quad((x0, OY0 + 6), ((x0 + x1) / 2, OY0 + 30), (x1, OY0 + 6), 26)
    shape = [(x0, OY0 - 1)] + bottom + [(x1, OY0 - 1)]
    val_fill.append(f'<path d="{poly_d(wobble(shape, .25, s()))}" fill="#6a1c21"/>')
    for k in range(1, 4):
        dy = 30 - k * 6.5
        f = quad((x0 + 1.5 * k, OY0 + 5), ((x0 + x1) / 2, OY0 + dy), (x1 - 1.5 * k, OY0 + 5), 22)
        val_ink.append(ink(wobble(f, .2, s()), .3, s(), opacity=.7, taper=(.2, .2)))
    val_ink.append(ink(wobble(bottom, .2, s()), .7, s(), taper=(.05, .05)))
for i in range(n_sw + 1):
    x = OX0 + i * sw
    jab = [(x - 2.4, OY0 - 1), (x + 2.4, OY0 - 1), (x + 1.6, OY0 + 13), (x, OY0 + 16), (x - 1.6, OY0 + 13), (x - 2.4, OY0 - 1)]
    val_fill.append(f'<path d="{poly_d(jab)}" fill="#511418"/>')
    val_ink.append(ink(wobble(jab, .1, s()), .4, s(), taper=(.02, .02)))
out.append("".join(val_fill))

# --- proscenium frame after the Shivanjali border: double line with concave corners
def frame(ins, r):
    x0, y0, x1, y1 = OX0 - ins, OY0 - ins, OX1 + ins, OY1 + ins
    pts = []
    pts += line((x0 + r, y0), (x1 - r, y0), 60)
    pts += [(x1 - r + r * math.sin(a), y0 + r - r * math.cos(a)) for a in [i / 12 * math.pi / 2 for i in range(13)]][::-1][::-1]
    return pts
def concave_rect(ins, r):
    x0, y0, x1, y1 = OX0 - ins, OY0 - ins, OX1 + ins, OY1 + ins
    segs = []
    segs.append(line((x0 + r, y0), (x1 - r, y0), 70))
    segs.append([(x1 - r * math.cos(a), y0 + r * math.sin(a)) for a in [i / 14 * math.pi / 2 for i in range(15)]][::-1])
    segs.append(line((x1, y0 + r), (x1, y1), 60))
    segs.append(line((x0, y1), (x0, y0 + r), 60))
    segs.append([(x0 + r * math.cos(a), y0 + r * math.sin(a)) for a in [i / 14 * math.pi / 2 for i in range(15)]])
    return segs
ink_frame = []
def open_frame(ins):
    x0, y0, x1, y1 = OX0 - ins, OY0 - ins, OX1 + ins, OY1 + 4
    return [line((x0, y1), (x0, y0), 70), line((x0, y0), (x1, y0), 90), line((x1, y0), (x1, y1), 70)]
for ins, wd, op in ((3.5, .8, 1), (6, .4, .7)):
    for seg in open_frame(ins):
        ink_frame.append(ink(wobble(seg, .18, s()), wd, s(), opacity=op, taper=(.02, .02)))
# fill of the proscenium wall around the opening is the page texture itself (left transparent)

body = "".join(out)
inks = "".join(ink_floor + ink_truss) + cl_ink + cr_ink + "".join(val_ink) + "".join(ink_frame)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><defs>{FILTERS}{"".join(defs)}</defs>'
       f'<g filter="url(#wash)">{body}</g><g filter="url(#dry)">{inks}</g></svg>')
open(sys.argv[1], "w").write(svg)
