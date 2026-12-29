"""Real places. A photographed 360-degree location is projected on to a ground plane and a surrounding dome, then seen through the
film camera, so walking, camera moves and shadows sit on real ground. Lens blur follows distance, and leaves stir in the wind."""
import cv2, numpy as np
import assets
cv2.setNumThreads(4)

class Place:
    """yaw: which way the camera looks into the photo, degrees. height: how high the photo was taken, in scene units (1 unit is about 45 cm).
    radius: distance to the walls or horizon. at: where the photographer stood. wind: 0 for indoors."""
    def __init__(self, name, yaw=0, height=3.5, radius=60, at=(0, -7.5), wind=0.0, gain=1.0, span=150):
        self.name, self.yaw, self.h, self.R, self.wind = name, np.radians(yaw), height, radius, wind
        self.at = np.array([*at, height], float); f = assets.CACHE / "places" / f"{name}_crop_{int(yaw)}_{span}.jpg"
        if not f.exists():
            im = cv2.imread(str(assets.photo(name)), cv2.IMREAD_COLOR); H, W = im.shape[:2]; c = int((yaw / 360 + .5) * W); half = int(span / 720 * W); im = np.take(im, np.arange(c - half, c + half) % W, 1); im = im[int(H * .10):int(H * .92)]; s = 9000 / im.shape[1]; im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else im; cv2.imwrite(str(f), im, [cv2.IMWRITE_JPEG_QUALITY, 94])
        self.im = cv2.imread(str(f)); self.im = np.clip(self.im.astype(np.float32) * gain, 0, 255).astype(np.uint8) if gain != 1 else self.im; self.span = np.radians(span)
        if wind:
            sm = cv2.resize(self.im, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA).astype(np.float32); b, g, r = cv2.split(sm); leafy = np.clip((g - b - 8) / 30, 0, 1); rows = np.linspace(.10, .92, sm.shape[0])[:, None]; leafy = leafy * np.clip((.515 - rows) / .03, 0, 1); self.mask = cv2.GaussianBlur(leafy, (0, 0), 7)
    def rays(self, M, fx, W, H):
        """World direction of every pixel. M is the camera's 3x3 rotation; fx is focal length in pixels."""
        x, y = np.meshgrid(np.arange(W, dtype=np.float32) + .5 - W / 2, H / 2 - np.arange(H, dtype=np.float32) - .5); d = np.stack([x, y, np.full_like(x, -fx)], -1) @ np.asarray(M, np.float32).T; return d / np.linalg.norm(d, axis=-1, keepdims=True)
    def view(self, pos, M, fx, W, H, focus=8.0, fstop=0.0, t=0.0):
        """The picture this camera sees, BGR uint8. fstop is blur strength: 0 is sharp throughout."""
        d = self.rays(M, fx, W, H); p = np.asarray(pos, np.float32); c = self.at.astype(np.float32); o = p - c; b = (d * o).sum(-1); s = -b + np.sqrt(np.maximum(b * b - (o @ o) + self.R ** 2, 0)); g = np.where(d[..., 2] < -1e-4, -p[2] / np.minimum(d[..., 2], -1e-4), 1e9); hit = np.minimum(s, g); q = p + d * hit[..., None] - c; r = np.linalg.norm(q, axis=-1); az = np.arctan2(q[..., 0], q[..., 1]); el = np.arcsin(np.clip(q[..., 2] / r, -1, 1)); h, w = self.im.shape[:2]; u = (az / self.span + .5) * w; v = ((.5 - el / np.pi) - .10) / .82 * h
        if self.wind:
            m = cv2.remap(self.mask, (u / 8).astype(np.float32), (v / 8).astype(np.float32), cv2.INTER_LINEAR); a = self.wind * w / 2600; ph = az * 38 + el * 21; u = u + m * a * (np.sin(t * 1.6 + ph) + .6 * np.sin(t * 2.7 + ph * 2.3 + 1)); v = v + m * a * .6 * (np.sin(t * 1.3 + ph * 1.4 + 2) + .5 * np.sin(t * 3.1 + ph * 3.1))
        im = cv2.remap(self.im, u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if fstop: coc = fstop * fx * .055 * np.abs(1 / focus - 1 / np.maximum(hit * np.abs(d @ np.asarray(M, np.float32)[:, 2]), .3)); im = blur(im, np.clip(coc, 0, 34 * H / 1080))
        return im

def soft_light(name, limit=60.0, res="2k"):
    """The place's own light with its fiercest spots held back, the way a film crew hangs a silk in front of the sun."""
    f = assets.CACHE / "places" / f"{name}_{res}_soft{int(limit)}.hdr"
    if not f.exists(): im = cv2.imread(str(assets.light(name, res)), cv2.IMREAD_UNCHANGED).astype(np.float32); hot = np.maximum(im - limit, 0); lost = cv2.GaussianBlur(np.minimum(hot, 20000), (0, 0), 26); im = np.minimum(im, limit) + np.minimum(lost, limit * .55); cv2.imwrite(str(f), im)
    return f

def contact(bg, soles, dark=.62):
    """The thin dark line of shadow where a shoe presses on the ground. soles: [(points on screen, closeness 0-1)]."""
    if not soles: return bg
    H, W = bg.shape[:2]; k = np.zeros((H, W), np.float32)
    for p, near in soles:
        w = max(4.0, float(np.ptp(p[:, 0]))); m = np.zeros((H, W), np.float32); cv2.fillConvexPoly(m, cv2.convexHull(np.round(p).astype(np.int32)), 1.0, cv2.LINE_AA); a = cv2.GaussianBlur(m, (0, 0), w * .045 + (1 - near) * w * .2); b = cv2.GaussianBlur(m, (0, 0), w * .16); k = np.maximum(k, near * np.clip(.75 * a + .45 * b, 0, 1))
    return np.clip(bg.astype(np.float32) * (1 - dark * k[..., None]), 0, 255).astype(np.uint8)

def merge(cg, bg, shadow=.72, wrap=.22, seed=0, grain=1.6, haze=(0, 0, 0), warm=0.0):
    """Put a rendered layer (BGRA, straight alpha) into the photo: softened shadow, light wrapping round the edges, one shared film grain."""
    c = cg.astype(np.float32); a = c[..., 3:] / 255; rgb = c[..., :3]; dark = np.clip(1 - rgb.max(-1, keepdims=True) / 14, 0, 1) * np.clip((.985 - a) / .06, 0, 1); a = a * (1 - dark) + dark * np.clip(a * 1.9, 0, shadow); b = bg.astype(np.float32); body = np.clip((a - .5) * 2, 0, 1) * (1 - dark); H = bg.shape[0]
    small = cv2.resize(b, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); glow = cv2.resize(cv2.GaussianBlur(small, (0, 0), H / 90), (bg.shape[1], H)); m = cv2.GaussianBlur(cv2.resize(body[..., 0], None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), H / 260); edge = (1 - cv2.resize(m, (bg.shape[1], H)))[..., None] * body; rgb = 255 - (255 - rgb) * (1 - glow / 255 * edge * wrap * 2)
    out = rgb * a + b * (1 - a); rng = np.random.default_rng(seed); n = rng.normal(size=(H // 2, bg.shape[1] // 2)).astype(np.float32); n = cv2.resize(n, (bg.shape[1], H), interpolation=cv2.INTER_LINEAR)[..., None]; l = out.mean(-1, keepdims=True) / 255; out = out + n * grain * (1.3 - .8 * l); y, x = np.mgrid[-1:1:H * 1j, -1:1:bg.shape[1] * 1j]; out = out * (1 - .13 * np.clip((x * x + y * y) / 2, 0, 1) ** 1.5)[..., None]; return np.clip(out, 0, 255).astype(np.uint8)

def disc(r): n = int(np.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype(np.float32); return k / k.sum()
def blur(im, coc):
    """Lens blur by distance, worked out in linear light so bright spots bloom into discs."""
    L = (im.astype(np.float32) / 255) ** 2.2; L = L * (1 + 2.2 * np.clip(L.max(-1, keepdims=True) - .72, 0, 1) ** 1.5 * 3); top = float(coc.max()); lv = [0.0]; r = 1.6
    while lv[-1] < top and r < 60: lv.append(r); r *= 1.75
    out = L.copy(); prev = L
    for a, b in zip(lv, lv[1:]):
        f = 1 if b < 5 else (.5 if b < 12 else .25); s = L if f == 1 else cv2.resize(L, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); s = cv2.filter2D(s, -1, disc(b * f), borderType=cv2.BORDER_REFLECT); cur = s if f == 1 else cv2.resize(s, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR); w = np.clip((coc - a) / (b - a), 0, 1)[..., None]; out = np.where(coc[..., None] > a, prev * (1 - w) + cur * w, out); prev = cur
    return (np.clip(out, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
