"""Remap the reference watercolour wash into the maroon palette (dark ground, pigment blooms
as richer maroon, warm-yellow areas as a faint gold glow), cropped to the 430x290 mm spread."""
import sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
bg = Image.new("RGBA", im.size, (240, 225, 205, 255)); bg.alpha_composite(im)
a = np.asarray(bg.convert("RGB"), np.float32) / 255
W, H = 5079, 3425
h0, w0 = a.shape[:2]
x0 = (w0 - W) // 2; y0 = (h0 - H) // 2
a = a[y0:y0 + H, x0:x0 + W]

L = a @ np.array([.3, .55, .15], np.float32)
v = (L.max() - L) / (L.max() - L.min())          # 0 = paper, 1 = densest pigment
v = np.clip((v - .05) / .8, 0, 1) ** 1.15
warm = np.clip((a[..., 1] - a[..., 2]) * 4 - .25, 0, 1) * (1 - v)   # yellowish, light areas

deep = np.array([24, 7, 9], np.float32)
mid = np.array([92, 26, 31], np.float32)
rich = np.array([128, 38, 42], np.float32)
gold = np.array([120, 84, 44], np.float32)
t = v[..., None]
rgb = np.where(t < .55, deep + (mid - deep) * (t / .55), mid + (rich - mid) * ((t - .55) / .45))
rgb = rgb + (gold - rgb) * (warm[..., None] * .28)
# fine paper grain so it prints with tooth
rng = np.random.default_rng(3)
rgb += rng.normal(0, 2.2, rgb.shape[:2])[..., None]
img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.4))
img.save(out, quality=90, dpi=(300, 300))
