"""Generate a 300 dpi mottled plaster texture (maroon) for the full 430x290 mm spread."""
import numpy as np
from PIL import Image, ImageFilter
import sys

W, H = 5079, 3425          # 430 x 290 mm @ 300 dpi
rng = np.random.default_rng(7)

def octave(cells_x, amp):
    cy = max(2, round(cells_x * H / W))
    g = (rng.random((cy, cells_x)) * 255).astype(np.uint8)
    im = Image.fromarray(g).resize((W, H), Image.BICUBIC)
    return (np.asarray(im, dtype=np.float32) / 255 - .5) * amp

n = sum(octave(c, a) for c, a in [(5, 1.0), (12, .8), (30, .6), (70, .45), (160, .32), (420, .2)])
n = np.tanh(n * 1.8)
# ridged layer: thin pale veins like trowelled lime plaster
r = octave(55, 1.0) + octave(140, .5)
veins = (1 - np.abs(r) / np.abs(r).max()) ** 6
n += veins * .35
n += rng.normal(0, .06, (H, W)).astype(np.float32)
n = n / np.abs(n).max()

# colour ramp: deep shadow -> base maroon -> dusty highlight
dark = np.array([52, 14, 17], np.float32)
base = np.array([92, 28, 32], np.float32)
light = np.array([128, 52, 52], np.float32)
t = np.clip(n * 1.1, -1, 1)[..., None]
rgb = np.where(t < 0, base + (base - dark) * t, base + (light - base) * t)
# pale chalky specks, like worn lime plaster
specks = (rng.random((H, W)) > .9965)[..., None]
rgb = np.where(specks, rgb * .7 + np.array([160, 110, 100]) * .3, rgb)
img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.5))
img.save(sys.argv[1], quality=88, dpi=(300, 300))
