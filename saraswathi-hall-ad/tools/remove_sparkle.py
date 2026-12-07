"""Remove the semi-transparent white sparkle (Gemini's visible mark) from the photos at full resolution.

The mark is white blended over the photo: observed = a*255 + (1-a)*original.
Its alpha map is measured on stage-lights.webp, where it sits on near-black, then every copy in
each photo is located by template matching and the blend is reversed:
original = (observed - a*255) / (1 - a). A light inpaint cleans the anti-aliased rim."""
import sys, glob, os
import numpy as np, cv2
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
R = 64                                   # half window around the sparkle centre
NAMES = {"dining-hall": "DiningHall", "kitchen": "Kitchen", "main-hall": "MainHall",
         "open-hall": "OpenHall-TopFloor", "stage-houselights": "Stage-HouseLights",
         "stage-lights": "Stage-StageLights"}

ref = np.asarray(Image.open(f"{SRC}/stage-lights.webp").convert("RGB")).astype(np.float32)
h, w, _ = ref.shape
cy, cx = h - 75, w - 75
win = ref[cy - R:cy + R, cx - R:cx + R].mean(-1)
bg = np.median(np.concatenate([win[:8].ravel(), win[-8:].ravel(), win[:, :8].ravel(), win[:, -8:].ravel()]))
alpha = np.clip((win - bg) / (255 - bg), 0, 1)
alpha[alpha < .012] = 0
alpha = cv2.GaussianBlur(alpha, (3, 3), .6)

tmpl = (alpha - alpha.mean()).astype(np.float32)

def find(img):
    """Return centres of sparkle copies in the bottom-right 420 px region."""
    g = img.mean(-1).astype(np.float32)
    H, W = g.shape
    y0, x0 = H - 420, W - 420
    reg = g[y0:, x0:]
    # high-pass so the match keys on the sparkle's shape, not on overall brightness
    hp = reg - cv2.GaussianBlur(reg, (0, 0), 12)
    res = cv2.matchTemplate(hp, tmpl, cv2.TM_CCOEFF_NORMED)
    found = []
    for _ in range(3):
        _, mx, _, loc = cv2.minMaxLoc(res)
        if mx < (.45 if not found else .30): break   # later copies can sit on busy texture
        found.append((y0 + loc[1] + R, x0 + loc[0] + R, round(mx, 2)))
        cv2.rectangle(res, (loc[0] - R, loc[1] - R), (loc[0] + R, loc[1] + R), -1, -1)
    return found

for f in sorted(glob.glob(f"{SRC}/*.webp")):
    name = os.path.splitext(os.path.basename(f))[0]
    img = np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
    hits = find(img)
    rim = np.zeros(img.shape[:2], np.uint8)
    for (y, x, score) in hits:
        sl = (slice(y - R, y + R), slice(x - R, x + R))
        patch = img[sl].copy()
        # each copy can be a little fainter or stronger: pick the strength that makes the
        # inside of the star match the photo just around it
        inner = alpha > .25
        k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        k13 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
        base = (alpha > .012).astype(np.uint8)
        ring = (cv2.dilate(base, k13) > 0) & ~(cv2.dilate(base, k5) > 0)
        target = np.median(patch[ring], axis=0)
        best = None
        for k in np.linspace(.3, 1.4, 56):
            a = np.clip(alpha * k, 0, .9)[..., None]
            rev = (patch - a * 255) / (1 - a)
            err = np.abs(np.median(rev[inner], axis=0) - target).sum()
            if best is None or err < best[0]: best = (err, k, rev)
        img[sl] = best[2]
        print(f"   copy at {(y, x)}: strength x{best[1]:.2f}")
        # anti-aliased rim: thin band; the four thin tips: small discs
        edge = ((alpha > .03) & (alpha < .30)).astype(np.uint8)
        edge = cv2.dilate(edge, np.ones((3, 3), np.uint8))
        ys, xs = np.where(alpha > .012)
        for ty, tx in [(ys.min(), xs[ys.argmin()]), (ys.max(), xs[ys.argmax()]),
                       (ys[xs.argmin()], xs.min()), (ys[xs.argmax()], xs.max())]:
            cv2.circle(edge, (int(tx), int(ty)), 6, 1, -1)
        rim[sl] |= edge
    out = np.clip(img, 0, 255).astype(np.uint8)
    if hits:
        out = cv2.inpaint(out, rim, 3, cv2.INPAINT_TELEA)
        # the source's compressed colour channels leave faint coloured speckles once the blend is
        # reversed: smooth only the colour (not the detail) inside the old star area
        area = np.zeros(out.shape[:2], np.uint8)
        for (y, x, _) in hits:
            area[y - R:y + R, x - R:x + R] = cv2.dilate((alpha > .012).astype(np.uint8),
                                                        cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        ycc = cv2.cvtColor(out, cv2.COLOR_RGB2YCrCb)
        smooth = cv2.medianBlur(ycc, 7)
        soft = cv2.GaussianBlur(area.astype(np.float32), (0, 0), 2)[..., None]
        ycc[..., 1:] = (ycc[..., 1:] * (1 - soft) + smooth[..., 1:] * soft).astype(np.uint8)
        out = cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB)
    Image.fromarray(out).save(f"{OUT}/SaraswathiHall-{NAMES.get(name, name)}.png", optimize=True)
    print(name, out.shape[1], "x", out.shape[0], "sparkles at", hits)
