"""300 dpi dark maroon linen/canvas texture with worn gold flecks (430 x 290 mm spread)."""
import numpy as np
from PIL import Image, ImageFilter
import sys

W, H = 5079, 3425
rng = np.random.default_rng(11)

def up(a, size=(W, H), resample=Image.BICUBIC):
    lo, hi = a.min(), a.max()
    im = Image.fromarray(((a - lo) / (hi - lo) * 255).astype(np.uint8)).resize(size, resample)
    return np.asarray(im, np.float32) / 255 - .5

def fbm(octs):
    return sum(up(rng.random((max(2, round(c * H / W)), c))) * a for c, a in octs)

# --- woven threads: per-row and per-column intensity, pitch ~ 4 px (0.34 mm)
pitch = 4
rows = up(rng.random((H // pitch, 1)), (1, H), Image.NEAREST)[:, 0]
cols = up(rng.random((1, W // pitch)), (W, 1), Image.NEAREST)[0, :]
slub_r = up(rng.random((H // 40, 1)), (1, H))[:, 0]   # thicker/thinner yarn runs
slub_c = up(rng.random((1, W // 40)), (W, 1))[0, :]
check = ((np.arange(H)[:, None] // pitch + np.arange(W)[None, :] // pitch) % 2).astype(np.float32)
weave = np.where(check > 0, rows[:, None] + slub_r[:, None] * .6, cols[None, :] + slub_c[None, :] * .6)
weave += rng.normal(0, .12, (H, W)).astype(np.float32)

# --- large soft mottling (burnished / patchy)
mott = fbm([(4, 1.0), (9, .7), (22, .45), (60, .25)])
mott = np.tanh(mott * 2.2)

# edge darkening + warmer maroon smudges toward outer edges
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ex = np.minimum(xx, W - 1 - xx) / W
ey = np.minimum(yy, H - 1 - yy) / H
edge = np.clip(1 - np.minimum(ex * 7, ey * 5), 0, 1)

L = .5 + mott * .28 + weave * .16 - edge * .1          # luminance-ish 0..1

base_dark = np.array([22, 8, 9], np.float32)            # near black maroon
base_mid  = np.array([58, 17, 20], np.float32)
smudge    = np.array([96, 26, 28], np.float32)
t = np.clip(L, 0, 1)[..., None]
rgb = base_dark + (base_mid - base_dark) * t
sm = np.clip(fbm([(6, 1.0), (16, .5)]) * 2 + edge * .9 - .35, 0, 1)[..., None]
rgb = rgb + (smudge - rgb) * sm * .55 * t

# --- worn gold flecks: where a mid-frequency mask is high AND the weave is raised
gmask = np.clip(fbm([(10, 1.0), (30, .7), (90, .4)]) * 2.4 + edge * .9 - .55, 0, 1)
fleck = rng.random((H, W)) < gmask * np.clip(.12 + weave * .5, 0, 1) * .5
gold = np.array([178, 140, 86], np.float32)
amt = (rng.random((H, W)) * .5 + .35)[..., None]
rgb = np.where(fleck[..., None], rgb * (1 - amt) + gold * amt, rgb)

img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.45))
img.save(sys.argv[1], quality=90, dpi=(300, 300))
