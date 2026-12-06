"""Crop each photo to its slot (keeping the editing-app watermark in the bottom-right corner
out of frame) and apply a gentle warm grade so they sit with the maroon/gold theme."""
from PIL import Image, ImageEnhance
import numpy as np

# name: (source, target aspect w/h, crop box x0,y0,x1 (y1 derived from aspect), warmth)
SLOTS = {
    "hero":       ("stage-lights.webp",      215 / 135, (613, 105, 1387), .4),
    "hero-houselights": ("stage-houselights.webp", 215 / 130, (271, 0, 1819), 1.0),
    "main-hall":  ("main-hall.webp",          186 / 68,  (330, 70, 1730), 1.0),
    "dining-hall":("dining-hall.webp",        59.33 / 47, (600, 110, 1600), .6),
    "kitchen":    ("kitchen.webp",            59.33 / 47, (750, 70, 1750), 1.4),
    "open-hall":  ("open-hall.webp",          59.33 / 47, (500, 100, 1500), 1.0),
}
CAP_FADE = {"main-hall", "dining-hall", "kitchen", "open-hall"}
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
    # bake the caption shade into the pixels (a CSS alpha gradient renders pink in some PDF viewers)
    if name in CAP_FADE:
        slot_h_mm = 215 / aspect if name == "hero" else {"main-hall": 68}.get(name, 47)
        a = np.asarray(c, np.float32)
        fade = round(c.height * 17 / slot_h_mm)
        t = np.zeros(c.height, np.float32)
        t[-fade:] = np.linspace(0, 1, fade) ** 1.3 * .85
        t = t[:, None, None]
        a = a * (1 - t) + np.array([20, 6, 7], np.float32) * t
        c = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if name == "hero":
        # bake the maroon lift and edge shading that used to be CSS overlays
        a = np.maximum(np.asarray(c, np.float32), np.array([36, 16, 18], np.float32))
        H, W = a.shape[:2]
        def ramp(n, stops):
            xs, ys = zip(*stops); return np.interp(np.linspace(0, 1, n), xs, ys)
        up = ramp(H, [(0, .35), (.12, 0), (.44, 0), (.58, .3), (.78, .72), (1, .9)])
        side = ramp(W, [(0, .75), (.16, 0), (.86, 0), (1, .7)])
        keep = (1 - up)[:, None] * (1 - side)[None, :]
        t = (1 - keep)[..., None]
        a = a * (1 - t) + np.array([26, 7, 9], np.float32) * t
        c = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    c.save(f"photos/{name}.jpg", quality=93)
    print(name, c.size)
