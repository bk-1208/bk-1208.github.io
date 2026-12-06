"""Crop each photo to its slot (keeping the editing-app watermark in the bottom-right corner
out of frame) and apply a gentle warm grade so they sit with the maroon/gold theme."""
from PIL import Image, ImageEnhance
import numpy as np

# name: (source, target aspect w/h, crop box x0,y0,x1 (y1 derived from aspect), warmth)
SLOTS = {
    "hero":       ("stage-lights.webp",      215 / 145, (585, 30, 1415), .4),
    "hero-houselights": ("stage-houselights.webp", 215 / 130, (271, 0, 1819), 1.0),
    "main-hall":  ("main-hall.webp",          186 / 64,  (330, 80, 1730), 1.0),
    "dining-hall":("dining-hall.webp",        59.33 / 45, (600, 120, 1600), .6),
    "kitchen":    ("kitchen.webp",            59.33 / 45, (750, 80, 1750), 1.4),
    "open-hall":  ("open-hall.webp",          59.33 / 45, (500, 100, 1500), 1.0),
}
WM = (1840, 780)   # anything right of x and below y in the source may contain the watermark

for name, (src, aspect, (x0, y0, x1), warm) in SLOTS.items():
    im = Image.open(f"photos-src/{src}").convert("RGB")
    w = x1 - x0
    h = round(w / aspect)
    y1 = y0 + h
    assert y1 <= im.height, (name, y1, im.height)
    assert x1 <= WM[0] or y1 <= WM[1], f"{name}: crop would include the watermark corner"
    c = im.crop((x0, y0, x1, y1))
    a = np.asarray(c, np.float32)
    a[..., 0] *= 1 + .035 * warm
    a[..., 1] *= 1 + .01 * warm
    a[..., 2] *= 1 - .06 * warm
    c = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    c = ImageEnhance.Contrast(c).enhance(1.06)
    c = ImageEnhance.Color(c).enhance(.95)
    c.save(f"photos/{name}.jpg", quality=93)
    print(name, c.size)
