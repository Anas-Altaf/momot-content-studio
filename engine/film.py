"""Film-quality people: sculpted faces with real lips and lids, hair made of strands, scanned fabrics that crease, modelled hands and shoes.
Subclass Person, choose features in the class values, and write hair() and outfit(). See characters/kai/film.py."""
import assets
from rig import *
from sculpt import *

# ---------- materials
def fabric(name, tint=None, scale=1.0, bump=1.0, value=1.0, sat=1.0, sheen=.25):
    """A scanned cloth. tint recolours it but keeps the weave and shading. scale is repeats per unit of length."""
    key = ("fabric", name, tint, scale, bump, value, sat)
    from base import _mats
    if key in _mats: return _mats[key]
    F = assets.texture(name); m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; L.new(uv.outputs[0], mp.inputs[0])
    def img(k, col): t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(F[k]), check_existing=True); t.image.colorspace_settings.name = "sRGB" if col else "Non-Color"; L.new(mp.outputs[0], t.inputs[0]); return t
    d = img("Diffuse", True); src = d.outputs[0]
    if tint:
        bw = N.new("ShaderNodeRGBToBW"); L.new(src, bw.inputs[0]); px = np.empty(len(d.image.pixels), np.float32); d.image.pixels.foreach_get(px); mean = float((px.reshape(-1, 4)[::7, :3] ** 2.2 @ np.array([.2126, .7152, .0722])).mean()); mr = N.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = 1 / max(mean, .01); L.new(bw.outputs[0], mr.inputs[0]); pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = .55; L.new(mr.outputs[0], pw.inputs[0]); mx = N.new("ShaderNodeVectorMath"); mx.operation = "SCALE"; mx.inputs[0].default_value = lin(tint)[:3]; L.new(pw.outputs[0], mx.inputs["Scale"]); src = mx.outputs[0]
    elif value != 1 or sat != 1: h = N.new("ShaderNodeHueSaturation"); h.inputs["Value"].default_value = value; h.inputs["Saturation"].default_value = sat; L.new(src, h.inputs["Color"]); src = h.outputs[0]
    L.new(src, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .88; p.inputs["Sheen Weight"].default_value = sheen; p.inputs["Sheen Roughness"].default_value = .4; p.inputs["Specular IOR Level"].default_value = .25
    if "nor_gl" in F: nm = N.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nm.inputs["Strength"].default_value = bump; L.new(img("nor_gl", False).outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], p.inputs["Normal"])
    _mats[key] = m; return m

def skin_mat():
    from base import _mats
    if "skin" in _mats: return _mats["skin"]
    m = bpy.data.materials.new("skin"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; L.new(a.outputs[0], p.inputs["Base Color"]); p.inputs["Subsurface Weight"].default_value = .32; p.inputs["Subsurface Scale"].default_value = .055; p.inputs["Subsurface Radius"].default_value = (1, .32, .18); p.inputs["Roughness"].default_value = .46; p.inputs["Specular IOR Level"].default_value = .42; p.inputs["Coat Weight"].default_value = .05; p.inputs["Coat Roughness"].default_value = .35
    t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 55; t.inputs["Detail"].default_value = 3; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], t.inputs["Vector"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .05; b.inputs["Distance"].default_value = .01; L.new(t.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); _mats["skin"] = m; return m
def vcol_mat(name, rough=.3, coat=0.0):
    from base import _mats
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; L.new(a.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .03; _mats[name] = m; return m
def hair_mat(color, rough=.32, vary=.35):
    m = bpy.data.materials.new("hair"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; out = N["Material Output"]; h = N.new("ShaderNodeBsdfHairPrincipled"); h.model = "CHIANG"; h.parametrization = "COLOR"; h.inputs["Color"].default_value = lin(color); h.inputs["Roughness"].default_value = rough; h.inputs["Radial Roughness"].default_value = .45; i_ = N.new("ShaderNodeHairInfo"); mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 1 - vary; mr.inputs["To Max"].default_value = 1 + vary * .8; L.new(i_.outputs["Random"], mr.inputs["Value"]); vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs[0].default_value = lin(color)[:3]; L.new(mr.outputs[0], vm.inputs["Scale"]); L.new(vm.outputs[0], h.inputs["Color"]); L.new(h.outputs[0], out.inputs[0]); return m

# ---------- strands
def strands(name, P, r0, r1, m, parent):
    """P is (strands, points, 3). Thickness runs from r0 at the root to r1 at the tip."""
    n, k = P.shape[:2]; c = bpy.data.hair_curves.new(name); c.add_curves([k] * n); c.position_data.foreach_set("vector", P.astype(np.float32).ravel()); a = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT"); t = np.linspace(0, 1, k); a.data.foreach_set("value", np.tile((r0 + (r1 - r0) * t ** 1.6), n).astype(np.float32)); c.materials.append(m); return link(bpy.data.objects.new(name, c), parent)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def groom(rng, roots, normals, clumps, guide, density=1.0, k=11, tight=.80, frizz=.010, lift=.012):
    """Grow strands from roots. guide(i) -> (k,3) offsets for clump i. Strands gather towards their clump's path at the tips, as real hair does."""
    from scipy.spatial import cKDTree
    d, near = cKDTree(clumps[0]).query(roots, k=2); w = (rng.random(len(roots)) < .16).astype(int); i = near[np.arange(len(roots)), w]; G = np.stack([guide(j) for j in range(len(clumps[0]))]); t = np.linspace(0, 1, k)[None, :, None]; off = (roots - clumps[0][i])[:, None, :]; L = rng.uniform(.80, 1.06, (len(roots), 1, 1)); path = G[i]
    s = np.clip(t * L, 0, 1) * (k - 1); lo = np.floor(s).astype(int).clip(0, k - 2); f = s - lo; ii = np.arange(len(roots))[:, None]; path = path[ii, lo[..., 0]] * (1 - f) + path[ii, lo[..., 0] + 1] * f
    wob = np.cumsum(rng.normal(size=(len(roots), k, 3)), 1) * frizz * t; return clumps[0][i][:, None, :] + path + off * (1 - tight * t ** .8) + wob + normals[:, None, :] * lift * np.minimum(1, t * 4)

# ---------- cloth that bends
class Sleeve:
    """A cloth tube through four points, like Limb, with real fabric, gathered creases at the joint and the cuff."""
    tip = None
    def __init__(self, name, m, radii, parent, seed=0, n=60, k=44, joint=.5, cuff=.12, folds=1.0, uvs=1.0, flat=1.0, rest=1.0):
        self.n, self.k = n, k; rng = np.random.default_rng(seed); self.v = np.linspace(0, 1, n); self.R = np.interp(self.v, np.linspace(0, 1, len(radii)), radii); self.R = np.convolve(np.pad(self.R, 4, "edge"), np.ones(9) / 9, "valid"); self.th = np.linspace(0, 2 * np.pi, k, endpoint=False); self.flat = flat
        V, H = np.meshgrid(self.v, self.th, indexing="ij"); p = rng.uniform(0, 6.28, 9); w = lambda f, a, b, i: np.maximum(0, np.sin(2 * np.pi * (V * f) + a * np.sin(H + p[i]) + b * np.sin(2 * H + p[i + 1]))) ** 1.6
        g = lambda c, s: np.exp(-((V - c) / s) ** 2); part = lambda i, q: np.clip(.45 + .75 * np.sin(H * q + p[i] + 7 * V), 0, 1); self.fj = (w(5.5, 2.4, 1.1, 0) * part(2, 1) * g(joint, .13) + .55 * w(8, 2.0, 1.4, 2) * part(4, 2) * g(joint, .20)) * folds; self.fc = (w(7.5, 2.2, 1.2, 4) * part(1, 1) * g(1 - cuff * .8, cuff * .7) + .6 * w(10, 1.7, 1.5, 3) * part(5, 2) * g(1 - cuff * .5, cuff * .6)) * folds; self.soft = (.7 * w(2.6, 1.9, .9, 5) + .4 * np.sin(2 * H + p[6] + 5 * V) + .3 * np.sin(H + p[3] - 9 * V)) * folds
        uv = np.stack([H.ravel() / (2 * np.pi) * 2 * np.pi * np.mean(radii) * uvs, V.ravel() * rest * uvs], -1); v0 = np.zeros((n * k, 3)); v0[:, 2] = np.arange(n * k) * 1e-4; f = grid_faces(n, k, True)
        # a seam column is duplicated so the weave does not smear across the join
        extra = np.arange(n) * k; self.map = np.concatenate([np.arange(n * k), extra]); uv = np.concatenate([uv, uv[extra] + np.array([2 * np.pi * np.mean(radii) * uvs, 0])]); q = f.copy(); last = (q[:, 1] % k == 0) & (q[:, 0] % k == k - 1); q[last, 1] = n * k + q[last, 1] // k; q[last, 2] = n * k + q[last, 2] // k; self.o = np_mesh(name, v0[self.map], q, m, parent, uv)
    def set(self, *pts):
        P = np.array([list(p) for p in pts], float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); seg = len(pts) - 1; out = []
        T = np.linspace(0, seg, 200); i = np.minimum(T.astype(int), seg - 1); t = (T - i)[:, None]; a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]; C = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); s /= s[-1]; C = np.stack([np.interp(self.v, s, C[:, j]) for j in range(3)], -1); D = unit(np.gradient(C, axis=0)); X = np.empty_like(D); x = np.cross(D[0], [0, 1, 0]); x = np.array([1., 0, 0]) if np.linalg.norm(x) < .1 else x; x = x / np.linalg.norm(x)
        for j in range(self.n): x = x - D[j] * (x @ D[j]); x = x / np.linalg.norm(x); X[j] = x
        Y = np.cross(D, X); K = np.gradient(D, axis=0) * self.n; bend = np.clip(np.linalg.norm(K, axis=1).max() / 6, 0, 1); inner = np.clip((K[:, None, :] * (np.cos(self.th)[None, :, None] * X[:, None, :] + np.sin(self.th)[None, :, None] * Y[:, None, :])).sum(-1) / 6, -1, 1)
        r = self.R[:, None] * (1 + .10 * self.fc + .035 * self.soft + (.03 + .13 * bend) * self.fj * (1 + .8 * np.maximum(0, inner)) + .05 * bend * np.maximum(0, -inner)); V = C[:, None, :] + r[..., None] * (np.cos(self.th)[None, :, None] * X[:, None, :] + self.flat * np.sin(self.th)[None, :, None] * Y[:, None, :]); self.end = (C[-1], D[-1]); self.C, self.W = C, V; self.rad = r
        if self.tip: self.tip.location = C[-1]; self.tip.rotation_mode = "QUATERNION"; self.tip.rotation_quaternion = Vector(-D[-1]).to_track_quat("Z", "Y")
        move(self.o, V.reshape(-1, 3)[self.map]); return self

def garment(name, keys, m, parent, folds=None, uvs=1.0, n=90, k=120, power=2.2):
    """A cloth body from a few rings (z, rx, ry, dx, dy). folds(V, H) -> outward crease depth on a grid of height 0-1 and angle."""
    from scipy.interpolate import PchipInterpolator
    K = np.array([list(a) + [0] * (5 - len(a)) for a in keys], float); t = np.concatenate([[0], np.cumsum(np.hypot(np.diff(K[:, 0]), np.diff(K[:, 1])))]); t /= t[-1]; v = np.linspace(0, 1, n); R = PchipInterpolator(t, K)(v); H = np.linspace(0, 2 * np.pi, k + 1); V, A = np.meshgrid(v, H, indexing="ij"); c, s = np.cos(A), np.sin(A); e = 2 / power; X = np.sign(c) * abs(c) ** e; Y = np.sign(s) * abs(s) ** e; d = folds(V, A) if folds else 0
    P = np.stack([R[:, 3:4] + (R[:, 1:2] + d) * X, R[:, 4:5] + (R[:, 2:3] + d) * Y, np.repeat(R[:, 0:1], k + 1, 1)], -1); uv = np.stack([A * R[:, 1:2].mean() * uvs, V * np.ptp(K[:, 0]) * uvs], -1); o = np_mesh(name, P.reshape(-1, 3), grid_faces(n, k + 1), m, parent, uv.reshape(-1, 2)); return o, P

# ---------- the person
class Person(Persona):
    skin, blush, lip, iris, browc, hairc = "F1BC98", "E58A72", "C96A62", "4A2814", "2E1C12", "3B2417"
    hipZ, hipX, thigh, shin, ankle = 1.02, .122, .450, .445, .125; shoulder = (.222, 0, .742); arm1, arm2 = .395, .365; stride = .62; neck = (0, .0, .915); headS = .90; O = np.array([0, -.035, .405]); eyeX, eyeZ, eyeR = .142, .035, .108; mouthZ, mouthW = -.185, .114; lash = .0046; brow_thick = 1.0; female = False
    # ---- sculpt
    def volume(self, P):
        S = np.concatenate([P[..., None, :]], -1)[..., 0, :]; ax = S.copy(); ax[..., 0] = abs(ax[..., 0]); f = self.features
        d = ellipsoid(S, (0, .035, .10), (.360, .365, .345)); d = smin(d, ellipsoid(S, (0, -.045, -.10), (.325 * f["face"], .285, .275)), .10); d = smin(d, sphere(ax, (.165 * f["face"], -.150, -.130), .158 * f["cheek"]), .09); d = smin(d, sphere(S, (0, -.175, -.265 * f["chin"]), .108), .09); d = smin(d, ellipsoid(S, (0, -.245, -.175), (.125, .085, .075)), .06); d = smin(d, ellipsoid(ax, (.13, -.265, .165), (.12, .05, .035)), .06)
        d = smax(d, -ellipsoid(ax, (self.eyeX, -.395, self.eyeZ), (.115, .070, .100)), .07); n = f["nose"]; d = smin(d, capsule(S, (0, -.300, .045), (0, -.352, -.060), .020, .034 * n), .045); d = smin(d, sphere(S, (0, -.362, -.072), .040 * n), .022); return smin(d, sphere(ax, (.034 * n, -.337, -.083), .023 * n), .020)
    features = dict(face=1.0, cheek=1.0, chin=1.0, nose=1.0)
    def radius(self, D):
        """Distance from the head centre to the surface along each direction."""
        lo = np.zeros(D.shape[:-1]); hi = np.zeros(D.shape[:-1]); done = np.zeros(D.shape[:-1], bool); r = np.full(D.shape[:-1], .62)
        for _ in range(70): d = self.volume(D * r[..., None]); r = np.where(done, r, r - np.clip(d, -.02, .03) * .8); done |= abs(d) < 1e-5
        return r
    def surf(self, x, z):
        """The face surface at (x, z), seen from the front."""
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); y = np.full(x.shape, -.62)
        for _ in range(70): P = np.stack([x, y, z], -1); y = y + np.clip(self.volume(P), -.02, .03) * .75
        return np.stack([x, y, z], -1)
    def tone(self, P):
        """Skin colour with the warmth real faces have at the cheeks, nose, ears and lips."""
        b, c, l = rgb(self.skin), rgb(self.blush), rgb(self.lip); g = lambda x, z, s: np.exp(-(((abs(P[:, 0]) - x) / s) ** 2 + ((P[:, 2] - z) / (s * .8)) ** 2)); front = np.clip(-P[:, 1] / .25, 0, 1); w = np.clip(.62 * g(.195, -.100, .085) + .50 * g(0, -.075, .045) + .12 * g(.0, -.27, .08), 0, .8) * front; col = b + (c - b) * w[:, None]; return col
    def make_head(self):
        """One continuous face with a mouth that really opens."""
        na, ne = 176, 168; u = np.linspace(-1, 1, na, endpoint=False); az = np.pi * (u - .30 * np.sin(np.pi * u) / np.pi * 2.2 * .75); s = np.linspace(-1, 1, ne); zm = self.mouthZ; ym = float(self.surf(0, zm)[1]); em = np.arctan2(zm, -ym); el = np.pi / 2 * s; m = int(np.argmin(abs(el - em))); el = el + (em - el[m]) * np.exp(-((el - em) / .5) ** 2)
        A, Eg = np.meshgrid(az, el); hw = self.mouthW; aw = np.arctan2(hw, -ym); curve = .020 * (np.clip(abs(A) / aw, 0, 1.6) ** 2); Eg = Eg + curve * np.exp(-((Eg - em) / .16) ** 2) * (abs(A) < 1.5); D = np.stack([np.sin(A) * np.cos(Eg), -np.cos(A) * np.cos(Eg), np.sin(Eg)], -1); P = D * self.radius(D)[..., None]; self.rows, self.cols, self.m = ne, na, m
        slit = np.where(abs(P[m, :, 0]) < hw * .985)[0]; slit = slit[P[m, slit, 1] < 0]; a0, a1 = slit.min() - 1, slit.max() + 1; self.slit = np.arange(a0, a1 + 1); flat = P.reshape(-1, 3); low = flat[m * na + self.slit].copy(); base = np.vstack([flat, low]); self.lowstart = len(flat)
        f = grid_faces(ne, na, True); ring_ = f[:, 0] // na; col = f[:, 0] % na; under = (ring_ == m - 1); q = f.copy()
        lm = {m * na + c: self.lowstart + i for i, c in enumerate(self.slit) if 0 < i < len(self.slit) - 1}
        for r in np.where(under)[0]: q[r] = [lm.get(x, x) for x in q[r]]
        cen = base[q].mean(1); hole = np.zeros(len(q), bool)
        for sd in (-1, 1): dx, dz = (cen[:, 0] - sd * self.eyeX) * sd, cen[:, 2] - self.eyeZ; ex = np.where(dx < 0, self.patch["in"], self.patch["out"]); ez = np.where(dz > 0, self.patch["up"], self.patch["dn"]); hole |= ((dx / ex) ** 2 + (dz / ez) ** 2 < .80) & (cen[:, 1] < 0)
        q = q[~hole]; self.base = base; self.side = np.zeros(len(base)); d = base[:, 2] - self.lipline(base[:, 0]); self.side = np.where(d >= 0, 1.0, -1.0); self.side[m * na + self.slit] = 1; self.side[self.lowstart:] = -1; self.skull = np_mesh("face", base, q, skin_mat(), self.headO); c = self.tone(base); lp = self.lipmask(base); c = c + (rgb(self.lip) - c) * lp[:, None]; paint(self.skull, c)
        # inside of the mouth: lips roll in, then a dark cavity
        up, lo = m * na + self.slit, np.concatenate([[m * na + self.slit[0]], np.arange(self.lowstart + 1, self.lowstart + len(self.slit) - 1), [m * na + self.slit[-1]]]); self.upi, self.loi = up, lo; ns = len(self.slit); L = 7; self.sock = np_mesh("mouthin", np.zeros((2 * L * ns, 3)) + np.arange(2 * L * ns)[:, None] * 1e-5, np.vstack([grid_faces(L, ns), grid_faces(L, ns, flip=True) + L * ns]), vcol_mat("mouthin", .35), self.headO); t = np.repeat(np.arange(L), ns) / (L - 1); cc = rgb(self.lip) * (1 - np.clip(t * 3.2, 0, 1))[:, None] + rgb("3A0D12") * np.clip(t * 3.2, 0, 1)[:, None]; paint(self.sock, np.vstack([cc, cc])); self.sockL = L
        W = mat("FBF7EE", .22, .4); n = 24; tu = np.linspace(-1, 1, n); self.tooth = (tu, np.linspace(0, 1, 5)); self.teeth = np_mesh("teeth", np.random.default_rng(0).random((n * 5 * 1, 3)) * 1e-3, grid_faces(5, n), W, self.headO); self.tongue = ball("tongue", (0, 0, 0), .05, mat("tongue", .35, .3), self.headO, 28)
    def lipline(self, x): return self.mouthZ + .012 * np.clip(abs(x) / self.mouthW, 0, 1.5) ** 2
    def lipmask(self, P):
        d = P[:, 2] - self.lipline(P[:, 0]); u = np.clip(1 - (P[:, 0] / (self.mouthW * 1.02)) ** 2, 0, 1); full = np.where(d >= 0, .021, .028) * (1.25 if self.female else 1.0) * u ** .55 + 1e-4; return np.clip(1.25 - abs(d) / full, 0, 1) * (P[:, 1] < 0) * (.85 if self.female else .62)
    def deform(self, P, side, p):
        """Move skin for a mouth shape. Every facial surface goes through this, so nothing separates."""
        o, wd, sm = p["open"], p["wide"], p["smile"]; hw = self.mouthW; x, z = P[:, 0], P[:, 2]; dz = z - self.lipline(x); front = np.clip((-P[:, 1] - .02) / .16, 0, 1); u = x / hw; mid = np.clip(1 - u ** 2, 0, 1); inx = np.exp(-(np.maximum(0, abs(x) - hw * .7) / .085) ** 2); h = .098 * o; Q = P.copy()
        near = np.exp(-(dz / .11) ** 2) * inx * front; Q[:, 0] += x * ((wd - 1) * .85 + .20 * max(sm, 0) - .10 * o) * near; corner = np.exp(-(((abs(x) - hw) / .055) ** 2 + (dz / .070) ** 2)) * front; Q[:, 2] += corner * .034 * sm - mid * near * .006 * sm; Q[:, 1] += corner * .012 * max(sm, 0)
        upw = np.where(side > 0, np.exp(-(np.maximum(dz, 0) / .040) ** 2), 0) * mid ** .75 * (abs(u) < 1); Q[:, 2] += upw * front * (.27 * h + .006 * max(sm, 0) * o); jaw = np.where(side < 0, np.where(dz > -.03, 1, np.clip(1 - (-dz - .03) / .33, 0, 1) ** .8 * .82 + 0), 0) * np.exp(-(np.maximum(0, abs(x) - hw * 1.1) / .13) ** 2); lipd = np.where(side < 0, mid ** .7 * (abs(u) < 1) + (1 - mid ** .7 * (abs(u) < 1)) * np.clip(-dz / .05, 0, 1), 0); Q[:, 2] -= jaw * lipd * front * .73 * h
        L = np.where(dz >= 0, .020, .027) * (1.2 if self.female else 1); bulge = np.exp(-((abs(dz) - L * .45) / (L * .55)) ** 2) * np.clip(1 - u ** 2, 0, 1) ** .6 * front; pucker = max(0, 1 - wd); Q[:, 1] -= bulge * (.0095 + .040 * pucker); crease = np.exp(-(((abs(x) - hw * 1.30) / .034) ** 2 + ((dz - .012) / .050) ** 2)) * front; Q[:, 1] += crease * .0042 * max(sm, 0); chk = np.exp(-(((abs(x) - .185) / .085) ** 2 + ((z + .085) / .070) ** 2)) * front; Q[:, 1] -= chk * .013 * max(sm, 0); Q[:, 2] += chk * .012 * max(sm, 0); return Q
    def mouth_at(self, p):
        if abs(p["smile"]) < 1e-3 and p["open"] == 0: p = {**p, "smile": .02}
        Q = self.deform(self.base, self.side, p); move(self.skull, Q); U, Lw = Q[self.upi], Q[self.loi]; L = self.sockL; ns = len(self.slit); t = np.linspace(0, 1, L)[:, None, None]; c = (U + Lw) / 2; gap = U[:, 2] - Lw[:, 2]; ed = np.sin(np.linspace(0, np.pi, ns))[:, None]; grow = np.stack([np.zeros(ns), np.zeros(ns), np.ones(ns)], -1) * .05 * ed; back = np.array([0, .20, 0]) * ed + np.array([0, .012, 0]); top = U + back * t + grow * np.sin(np.pi * np.clip(t * 1.1, 0, 1)) * .9 * (t > 0); bot = Lw + back * t - grow * np.sin(np.pi * np.clip(t * 1.1, 0, 1)) * .8 * (t > 0); mix_ = np.clip(t * 1.4 - .4, 0, 1); top = top * (1 - mix_) + (c + back * t) * mix_; bot = bot * (1 - mix_) + (c + back * t) * mix_; move(self.sock, np.vstack([top.reshape(-1, 3), bot.reshape(-1, 3)]))
        show = gap.max() > .012; visible(self.teeth, show); visible(self.tongue, show)
        if show:
            tu, tv = self.tooth; xs = tu * np.ptp(U[:, 0]) / 2 * .90; i = np.argsort(U[:, 0]); uz = np.interp(xs, U[i, 0], U[i, 2]); uy = np.interp(xs, U[i, 0], U[i, 1]); V = np.stack([np.tile(xs, 5), np.tile(uy + .020 + .03 * tu ** 2, 5), (uz[None, :] + .012 - np.outer(tv, .040 * (1 - .35 * tu ** 4))).ravel()], -1); move(self.teeth, V[::1]); b = Lw[len(Lw) // 2]; self.tongue.location = (0, b[1] + .075, b[2] + .004 - .012); self.tongue.scale = (np.ptp(U[:, 0]) * .33, .068, .022 + .05 * max(0, gap.max() - .03))
    # ---- eyes
    patch = {"in": .118, "out": .150, "up": .150, "dn": .128}
    def make_eyes(self):
        self.lids = []; n, k = 72, 22; th = np.linspace(0, 2 * np.pi, n, endpoint=False); R = self.eyeR
        for sd in (-1, 1):
            c = self.surf(sd * self.eyeX, self.eyeZ); c = c + np.array([-sd * .004, R * .66, 0]); e = empty("eye", c, self.headO); W = mat("FAF8F4", .16, .8); ball("white", (0, 0, 0), R * .985, W, e, 48); g = empty("gaze", (0, 0, 0), e); I = .70; kk, nn = 26, 72; aa = np.linspace(0, 1, kk) * I; t2 = np.linspace(0, 2 * np.pi, nn, endpoint=False); AA, TT = np.meshgrid(aa, t2, indexing="ij"); q = AA / I; rr = R * (1.002 + .010 * np.cos(q * np.pi / 2)); V = np.stack([rr * np.sin(AA) * np.cos(TT), -rr * np.cos(AA), rr * np.sin(AA) * np.sin(TT)], -1).reshape(-1, 3); ir = np_mesh("iris", V, grid_faces(kk, nn, True), vcol_mat("iris", .30, .35), g)
            q = q.ravel(); T_ = TT.ravel(); dark, col = rgb("070505"), rgb(self.iris); fib = .72 + .28 * np.sin(T_ * 23 + 2 * np.sin(T_ * 7)) * np.sin(T_ * 11); glow = np.clip(-np.sin(T_) * .9 + .55, .25, 1.5); C = col[None, :] * (fib * glow * 1.5)[:, None]; pup = 1 / (1 + np.exp((q - .60) * 42)); lim = 1 / (1 + np.exp(-(q - .88) * 34)); C = C * (1 - pup)[:, None] + dark * pup[:, None]; C = C * (1 - lim * .88)[:, None]; paint(ir, C)
            G = mat("FFFFFF", .1, 0, None, 3.2); a, b_ = math.radians(17), math.radians(24)
            for ax, ay, s in ((-.30, .36, .155), (.24, -.26, .055)): d = np.array([math.sin(ax), -math.cos(ax) * math.cos(ay), math.sin(ay)]); d /= np.linalg.norm(d); o = ball("glint", d * R * 1.013, (R * s, R * .02, R * s), G, e, 18); o.rotation_euler = Vector(d).to_track_quat("-Y", "Z").to_euler()
            P0 = self.patch; out = np.stack([np.where(np.cos(th) * sd < 0, P0["in"], P0["out"]) * np.cos(th), np.where(np.sin(th) > 0, P0["up"], P0["dn"]) * np.sin(th)], -1); O = self.surf(sd * self.eyeX + out[:, 0], self.eyeZ + out[:, 1]); nb = np.stack([self.surf(sd * self.eyeX + out[:, 0] * s, self.eyeZ + out[:, 1] * s) for s in np.linspace(.62, 1, k)]); o = np_mesh("lids", np.random.default_rng(1).random((n * (k + 2), 3)) * 1e-3, grid_faces(k + 2, n, True), skin_mat(), self.headO); la = np_mesh("lash", np.random.default_rng(1).random((41 * 6, 3)) * 1e-3, grid_faces(41, 6, True), mat("1A100C", .6), self.headO); self.eyes.append(LidRig(self, sd, c, e, g, o, la, th, O, nb, k))
    def make_ears(self):
        def f(P):
            d = ellipsoid(P, (0, 0, 0), (.032, .070, .098)); d = smin(d, ellipsoid(P, (.004, .012, -.082), (.022, .036, .034)), .03); d = smax(d, -ellipsoid(P, (.036, -.012, .012), (.022, .042, .064)), .018); d = smin(d, ellipsoid(P, (.010, -.030, -.020), (.016, .020, .030)), .015); return smin(d, capsule(P, (.020, -.052, -.02), (.026, -.040, .066), .010, .012), .014)
        c = lambda v: rgb(self.skin) + (rgb(self.blush) - rgb(self.skin)) * np.clip(.30 + 9 * (v[:, :1] * .8 + .01), .15, .62)
        for s in (-1, 1): o = solid("ear", f, (-.05, -.09, -.13), (.06, .10, .12), skin_mat(), self.headO, .0052, .7, c); o.location = (s * .362 * self.features["face"], .020, -.030); o.scale = (s * 1.22, 1.22, 1.18); o.rotation_euler = (rad(-6), rad(s * 7), rad(s * 38))
    def make_brows(self, n=420, z=.182, w=.092):
        rng = np.random.default_rng(3); M = hair_mat(self.browc, .4, .2)
        for s in (-1, 1):
            u = rng.uniform(-1, 1, n); v = rng.uniform(-1, 1, n); arch = lambda q: .026 * (1 - (q - .18) ** 2) - .012 * np.maximum(0, q - .3); th = .0165 * self.brow_thick * np.clip(1.05 - .75 * np.maximum(0, u + .1), .2, 1) * np.clip((u + 1.06) * 7, 0, 1); X = s * (self.eyeX + .008 + u * w); Z = self.eyeZ + z - .038 + arch(u) + v * th; R0 = self.surf(X, Z); L = rng.uniform(.024, .036, n) * np.clip(1.1 - .35 * u, .5, 1); dx = s * (.86 + .14 * u) * L; dz = L * (.42 - .75 * (u + .5) - .45 * v); T = self.surf(X + dx, Z + dz); t = np.linspace(0, 1, 5)[None, :, None]; P = R0[:, None] * (1 - t) + T[:, None] * t; P[..., 1] -= .004 + .007 * np.sin(np.pi * t[..., 0]); piv = self.surf(s * self.eyeX, self.eyeZ + z); b = empty("brow", piv, self.headO); strands("b", P - piv, .0030, .0010, M, b); self.brows.append((b, Vector(piv), s))
    # ---- hands
    def make_hands(self):
        from types import SimpleNamespace; k = 1.0; F = [(-.050, 1.00), (-.0165, 1.10), (.0175, 1.04), (.050, .86)]
        def shape(curl, th, spread=1.0):
            """curl: four values, 0 straight to 1 closed. th: thumb, 0 out to 1 folded."""
            def f(P):
                d = ellipsoid(P, (0, .002, -.070), (.034, .066, .070)); d = smin(d, capsule(P, (0, 0, .03), (0, 0, -.03), .040, .036), .04); fs = []
                for (y, l), c in zip(F, curl):
                    a = np.array([0, y * .95, -.108]); s1, s2, s3 = .046 * l, .036 * l, .028 * l; q = a.copy(); ang = .12; r = [.0205, .0195, .0180, .0158]; pts = [q.copy()]
                    for s_, g in ((s1, 1.25 * c), (s2, 1.65 * c), (s3, 1.2 * c)): ang += g; q = q + s_ * np.array([-np.sin(ang), (y * .9 * spread) * (1 - c), -np.cos(ang)]); pts.append(q.copy())
                    g_ = capsule(P, pts[0], pts[1], r[0], r[1]); g_ = np.minimum(g_, capsule(P, pts[1], pts[2], r[1], r[2])); fs.append(np.minimum(g_, capsule(P, pts[2], pts[3], r[2], r[3])))
                g = fs[0]
                for q_ in fs[1:]: g = smin(g, q_, .006)
                d = smin(d, g, .016); A = np.array([-.004, -.040, -.030]); B = A + np.array([-.012 - .014 * th, -.040 + .012 * th, -.034]); C_ = B + np.array([-.010 - .024 * th, -.016 + .040 * th, -.040 + .006 * th]); t = np.minimum(capsule(P, A, B, .026, .0215), capsule(P, B, C_, .0215, .0175)); return smin(d, t, .020)
            return f
        G = {"open": ((.16, .10, .14, .24), .05), "relax": ((.42, .50, .56, .62), .35), "point": ((.02, .95, 1.0, 1.0), .95), "fist": ((1.0, 1.0, 1.0, 1.0), 1.0), "hold": ((.62, .66, .70, .74), .25)}; tip = lambda v: rgb(self.skin) + (rgb(self.blush) - rgb(self.skin)) * np.clip((-v[:, 2:3] - .10) * 3.2, .06, .42)
        proto = {g: solid("hand-" + g, shape(*a), (-.13, -.13, -.27), (.06, .10, .05), skin_mat(), None, .0058, .75, tip) for g, a in G.items()}
        for s in (-1, 1):
            e = empty("hand", (0, 0, 0), self.chest); e.rotation_mode = "QUATERNION"; S = {}
            for g, o in proto.items(): d = o if s > 0 else link(bpy.data.objects.new(o.name, o.data)); d.parent = e; d.scale = (s * 1.12, 1.12, 1.12); S[g] = [d]
            h = Hand.__new__(Hand); h.e, h.sets = e, S; self.hands.append(h)
    def build(self):
        self.headO = empty("headO", self.O, self.head); self.headO.scale = (self.headS,) * 3; self.make_head(); self.make_eyes(); self.make_ears(); self.make_brows(); self.make_hands(); S = skin_mat(); nk = garment("neck", [(-.12, .150, .14), (-.02, .125, .118), (.08, .118, .115), (.20, .125, .12)], S, self.head, None, 1, 30, 48, 2)[0]; paint(nk, np.tile(rgb(self.skin) * np.array([.93, .86, .84]), (len(nk.data.vertices), 1))); self.outfit(); self.hair()
    def scalp(self, rng, n, keep):
        """Random points on the head where keep(az, el) is true: az 0 front, 90 screen right, el 90 crown (degrees)."""
        m = n * 4; z = rng.uniform(-1, 1, m); a = rng.uniform(-np.pi, np.pi, m); q = np.sqrt(1 - z * z); D = np.stack([np.sin(a) * q, -np.cos(a) * q, z], -1); k = keep(np.degrees(a), np.degrees(np.arcsin(z))); D = D[k][:n]; P = D * self.radius(D)[:, None]; e = 1e-3; g = np.stack([self.volume(P + np.eye(3)[i] * e) - self.volume(P - np.eye(3)[i] * e) for i in range(3)], -1); return P, unit(g), np.degrees(np.arctan2(D[:, 0], -D[:, 1])), np.degrees(np.arcsin(D[:, 2]))
    def cap(self, keep, color, out=.004):
        """A dark layer under the hair so no skin shows between strands."""
        na, ne = 144, 100; a = np.linspace(-np.pi, np.pi, na, endpoint=False); e = np.linspace(-np.pi / 2, np.pi / 2, ne); E_, A = np.meshgrid(e, a, indexing="ij"); D = np.stack([np.sin(A) * np.cos(E_), -np.cos(A) * np.cos(E_), np.sin(E_)], -1); P = D * (self.radius(D) + out)[..., None]; f = grid_faces(ne, na, True); k = keep(np.degrees(A).ravel(), np.degrees(E_).ravel()); f = f[k[f].all(1)]; np_mesh("cap", P.reshape(-1, 3), f, mat(color, .9), self.headO)
    def arm_at(self, i, sd, reach, grip):
        a = Vector((sd * self.shoulder[0], self.shoulder[1], self.shoulder[2])); j, e = ik(a, a + reach, self.arm1, self.arm2, (sd * .55, .75, -.55)); self.arms[i].set(a + Vector((-sd * .085, 0, -.030)), a.lerp(j, .30), j, e); self.hands[i].set(e, (e - j), grip)
    def knit(self, P):
        """Remember the body of the top so the sleeves can grow out of it as one garment."""
        from scipy.spatial import cKDTree
        self.tP = P.reshape(-1, 3); a, b = np.gradient(P, axis=0), np.gradient(P, axis=1); n = unit(np.cross(b, a)).reshape(-1, 3); c = self.tP * np.array([1, 1, 0]); n = n * np.sign((n * c).sum(-1, keepdims=True) + 1e-9); self.tN = n; self.near_ = np.where((self.tP[:, 2] > .30) & (abs(self.tP[:, 0]) > .05))[0]; self.tree = cKDTree(self.tP[::3]); self.tNs = n[::3]
    def seam(self, k=.150):
        """Fill the crease where sleeve meets body, the way cloth does."""
        Q = self.tP.copy(); I = self.near_; P = Q[I]; add = np.zeros_like(P)
        for s in self.arms:
            C, R = s.C[:46:2], s.R[:46:2]; v = P[:, None] - C[None]; L = np.linalg.norm(v, axis=-1); j = (L - R).argmin(1); i = np.arange(len(P)); d = L[i, j] - R[j]; g = v[i, j] / np.maximum(L[i, j], 1e-6)[:, None]; add += (k / 4 * np.clip(1 - abs(d) / k, 0, 1) ** 2)[:, None] * unit(self.tN[I] + .9 * g)
            m = 44; W = s.W[:m].reshape(-1, 3); e, q = self.tree.query(W); nq = self.tNs[q]; rad_ = unit((s.W[:m] - s.C[:m, None]).reshape(-1, 3)); V = s.W.copy(); fade = np.repeat(np.clip((m - np.arange(m)) / 10, 0, 1), s.k)[:, None]; V[:m] = (W + (k / 4 * np.clip(1 - e / k, 0, 1) ** 2)[:, None] * unit(rad_ + .9 * nq) * fade).reshape(m, s.k, 3); move(s.o, V.reshape(-1, 3)[s.map])
        Q[I] = P + add; move(self.top, Q)
    def hair(self): ...
    def outfit(self): ...

class LidRig:
    """Skin that opens and closes over the eyeball, with a lid crease, a rim and a lash line."""
    def __init__(self, me, sd, c, e, g, o, la, th, O, nb, k): self.me, self.sd, self.c, self.e, self.g, self.o, self.la, self.th, self.O, self.nb, self.k = me, sd, c, e, g, o, la, th, O, nb, k; self.lift = 0; self.last = None; self.p = None
    def near(self, t): x = clamp((t - .5) / .5) * (self.k - 1); i = min(self.k - 2, int(x)); return self.nb[i] * (1 - x + i) + self.nb[i + 1] * (x - i)
    def set(self, look, blink, squint, wide):
        self.g.rotation_euler = (rad(-17 * look[1]), 0, rad(24 * look[0])); me, th, R = self.me, self.th, me_r(self.me); b = clamp(blink); s, c = np.sin(th), np.cos(th); up = (43 + 14 * wide - 13 * squint + 7 * look[1] + self.lift) * (1 - b) - 17 * b; lo = (-40 - 6 * wide + 24 * squint) * (1 - b) - 21 * b; el = np.where(s > 0, up * abs(s) ** .72, lo * abs(s) ** .80); az = 60 * np.sign(c) * abs(c) ** .92; tilt = 4 * c * self.sd; el = el + tilt * (1 - .5 * b); a, e_ = np.radians(az), np.radians(el); M = np.stack([np.sin(a) * np.cos(e_), -np.cos(a) * np.cos(e_), np.sin(e_)], -1)
        cn = np.array(self.c); O = self.O - cn; k = self.k; ro = np.linalg.norm(O, axis=1); Do = O / ro[:, None]; dot = np.clip((M * Do).sum(1), -1, 1); om = np.arccos(dot); rm = R * 1.055; V = [M * R * .985, M * R * 1.048]
        for i in range(k):
            t = i / (k - 1); w0, w1 = np.sin((1 - t) * om) / np.sin(om), np.sin(t * om) / np.sin(om); D = M * w0[:, None] + Do * w1[:, None]; q = np.clip((t - .30) / .70, 0, 1); q = q * q * (3 - 2 * q); r = rm + (ro - rm) * q; crease = -.0046 * np.exp(-((t - .33) / .10) ** 2) * (s > .15) * (1 - .8 * b) + .0025 * np.exp(-((t - .10) / .10) ** 2); r = r + crease + (.0022 * squint) * np.exp(-((t - .24) / .16) ** 2) * (s < 0); V.append(D * r[:, None]) if t < .5 else V.append((lambda b_: D * r[:, None] * (1 - b_) + (self.near(t) - cn) * b_)(smooth((t - .5) / .38)))
        V = np.stack(V) + cn; n = len(th); T_ = np.concatenate([[0, 0], np.linspace(0, 1, k)]); P = V.reshape(-1, 3); w = np.repeat(T_ ** 2, n)
        if me.pp is not None: P = P + (me.deform(P, np.ones(len(P)), me.pp) - P) * w[:, None]
        P[:, 1] -= .0012 * np.repeat(T_ > .9, n); move(self.o, P)
        if self.last is None: base = me.tone(P); rim = np.repeat(np.exp(-(T_ / .16) ** 2), n)[:, None]; paint(self.o, base * (1 - rim * np.array([.10, .22, .24]))); self.last = 1
        x = np.linspace(-.12 if False else .04, .96, 41) * np.pi; aa = np.degrees(0) ; ss, cc = np.sin(x), np.cos(x); el = up * abs(ss) ** .72 + 4 * cc * self.sd * (1 - .5 * b); az = 60 * np.sign(cc) * abs(cc) ** .92; a, e_ = np.radians(az), np.radians(el); D = np.stack([np.sin(a) * np.cos(e_), -np.cos(a) * np.cos(e_), np.sin(e_)], -1); C = D * R * 1.062 + cn; Tn = unit(np.gradient(C, axis=0)); B = np.cross(Tn, D); outer = np.clip(cc * self.sd, 0, 1); rr = me.lash * (.35 + .65 * np.sin(x) ** .5 + (.9 if me.female else .15) * outer ** 2); C = C + (D * .010 + np.array([self.sd * .012, 0, .008])) * (outer ** 4)[:, None] * (1.6 if me.female else .4); h = np.linspace(0, 2 * np.pi, 6, endpoint=False); L = C[:, None] + rr[:, None, None] * (np.cos(h)[None, :, None] * D[:, None] + np.sin(h)[None, :, None] * B[:, None]); move(self.la, L.reshape(-1, 3))
def me_r(p): return p.eyeR
Person.pp = None
_pose = Persona.pose
def _film_pose(self, p, gait=None, t=0.0): self.pp = p; p = {**p, **{"grip" + s: "relax" if p["grip" + s] == "open" and p["hand" + s][1] < -.5 else p["grip" + s] for s in "LR"}}; p["squint"] *= .55; _pose(self, p, gait, t); self.seam() if hasattr(self, "tP") else None
Person.pose = _film_pose

# ---------- clothes most people share
rib = lambda n, a: (lambda V, H: a * np.abs(np.sin(H * n / 2)))
class Wardrobe(Person):
    def hoodie(self, cloth, ribbed, cord="F4F1EA", pocket=True, hood=True, slim=1.0):
        ph = np.random.default_rng(4).uniform(0, 6.28, 9); g = lambda V, c, s: np.exp(-((V - c) / s) ** 2); fold = lambda x: np.maximum(0, np.sin(x)) ** 1.7
        def folds(V, H):
            front = np.clip(-np.sin(H), 0, 1); d = .016 * fold(9 * H + 1.2 * np.sin(3 * H + ph[0]) + 5 * V) * g(V, .10, .10) + .013 * fold(17 * V + 1.6 * np.sin(2 * H + ph[1]) + .8 * np.sin(5 * H + ph[2])) * g(V, .30, .20) * (.35 + .65 * abs(np.cos(H))) + .012 * fold(15 * V - 3.0 * abs(np.cos(H)) + ph[3]) * g(V, .72, .12) * abs(np.cos(H)) ** 2 + .006 * np.sin(3 * H + 6 * V + ph[4])
            if pocket: x = np.cos(H); inside = smooth_step(.66 - .30 * np.clip((V - .20) / .26, 0, 1) - abs(x), .05) * smooth_step(V - .09, .012) * smooth_step(.45 - V, .012) * (np.sin(H) < 0); d = d * (1 - .4 * inside) + .0085 * inside
            return d
        keys = [(-.005, .232, .172), (.03, .280, .210), (.10, .300, .230), (.28, .290, .222), (.50, .272, .208), (.67, .250, .194), (.775, .222, .180), (.86, .186, .160), (.93, .140, .135)]; keys = [(z, x * slim, y * slim) for z, x, y in keys]; self.top, _P = garment("hoodie", keys, cloth, self.chest, folds, 1, 170, 260, 2.25); self.topface = Face(self.top); self.knit(_P); garment("hem", [(-.080, .232, .172), (-.066, .242, .181), (-.01, .244, .183), (.012, .232, .172)], ribbed, self.chest, rib(96, .0055), 1, 24, 700, 2.25)
        def hooded(P):
            a = rad(-15); y = P[..., 1] - .020; z = P[..., 2] - .935; Q = np.stack([P[..., 0], y * np.cos(a) + z * np.sin(a), -y * np.sin(a) + z * np.cos(a)], -1); th = np.arctan2(Q[..., 0], -Q[..., 1]); Q[..., 2] -= .012 * np.cos(2 * th); d = torus(Q, (0, 0, 0), .160, .058, 1.06, 1.0, 1.05) - .006 * np.sin(5 * th + .6) ; bag = ellipsoid(P, (0, .160, .840), (.195, .115, .180)); d = smin(d, bag, .07); d = smax(d, -capsule(P, (0, -.03, .86), (0, .02, 1.3), .112, .170), .03); slot = capsule(P, (0, .10, 1.06), (0, .20, .93), .05, .03); return smax(d, -slot, .05)
        if hood: solid("hood", hooded, (-.30, -.26, .60), (.30, .34, 1.12), cloth, self.chest, .0095, 1.0, None, 1)
        if not hood: garment("collar", [(.880, .150, .142), (.895, .160, .150), (.935, .150, .142), (.962, .140, .133), (.968, .128, .122), (.94, .126, .120)], ribbed, self.chest, rib(60, .0035), 1, 26, 480, 2)
        for s in (-1, 1) if hood else ():
            L = [Vector((s * .062, -.214, .900))]; [L.append(self.topface.at(s * x, z, .013)[0]) for x, z in ((.074, .80), (.080, .70), (.078, .60), (.083, .50 + .02 * s))]; tube("cord", L, .0095, mat(cord, .8, 0, "cloth"), self.chest); q = L[-1]; cyl("aglet", (q.x, q.y, q.z - .018), .0088, .042, mat("B8BCC2", .25, .5), self.chest, n=16)
        for s in (-1, 1): self.arms.append(Sleeve("sleeve", cloth, [.05, .098, .110, .109, .104, .100, .099, .099, .098, .095, .062], self.chest, 3 + s, 84, 64, .52, .16, 1.25, 1, 1.0, .74)); h = self.arms[-1].tip = empty("cufftip", (0, 0, 0), self.chest); garment("cuff", [(-.040, .042, .048), (-.034, .052, .058), (.030, .060, .064), (.060, .062, .064)], ribbed, h, rib(40, .0042), 1, 18, 330, 2)
    def jeans(self, denim, uv=1.0, turn=None):
        ph = np.random.default_rng(8).uniform(0, 6.28, 5); garment("seat", [(-.205, .06, .06), (-.175, .17, .12), (-.10, .234, .168), (.02, .236, .172), (.10, .225, .165)], denim, self.chest, lambda V, H: .008 * np.maximum(0, np.sin(14 * V + 2 * np.sin(2 * H + ph[0]))) ** 2, 1, 40, 90, 2.3)
        for s in (-1, 1): self.legs.append(Sleeve("leg", denim, [.110, .130, .131, .126, .119, .112, .106, .102, .099, .098, .099, .094], self.root, 11 + s, 92, 64, .52, .17, 1.15, uv, 1.02, .92)); q = self.legs[-1].tip = empty("legtip", (0, 0, 0), self.root); garment("rollup", [(.098, .086, .090), (.092, .102, .106), (.112, .110, .114), (.158, .110, .114), (.180, .106, .110), (.184, .092, .096)], turn or fabric("denim_fabric_04", None, 3.2, 1.2, 1.5, .62), q, lambda V, H: .004 * np.sin(3 * H + ph[1]) + .002 * np.sin(7 * H), 1, 26, 90, 2); self.feet.append(empty("foot", (s * self.hipX, 0, 0), self.root))
    def sneakers(self, upper, accent, sole="F7F5F0", lace="FFFFFF"):
        U, A, S, Lc = mat(upper, .62, .05, "clay"), mat(accent, .5, .1, "clay"), mat(sole, .55, .05), mat(lace, .75, 0, "cloth")
        w = lambda y: np.interp(y, [-.315, -.27, -.18, -.06, .05, .10, .13], [.030, .072, .093, .086, .078, .066, .03])
        def outline(P, z0, z1, g, r):
            y = np.clip(P[..., 1], -.312, .128); dx = abs(P[..., 0] - .010 * np.sin((P[..., 1] + .1) * 7)) - w(y) - g; dy = np.maximum(-.315 - g - P[..., 1], P[..., 1] - .13 - g); dz = abs(P[..., 2] - (z0 + z1) / 2) - (z1 - z0) / 2 + r; return smax(smax(dx, dy, .03) + r, dz, .012) - r * .6
        def up(P):
            toe = ellipsoid(P, (.004, -.205, .062), (.090, .118, .066)); mid_ = ellipsoid(P, (0, -.075, .085), (.082, .150, .088)); heel = ellipsoid(P, (0, .045, .100), (.076, .088, .105)); d = smin(smin(toe, mid_, .05), heel, .05); d = smin(d, capsule(P, (0, .012, .12), (0, .030, .185), .072, .070), .04); d = smax(d, -capsule(P, (0, .02, .172), (0, .04, .30), .058, .062), .012); return smax(d, -(P[..., 2] - .030), .008)
        def sole_(P): return smin(outline(P, .000, .040, .004, .012), outline(P, .034, .052, -.002, .008), .010)
        def capf(P): return smax(up(P) - .0045, np.maximum(P[..., 1] + .232, P[..., 2] - .092), .008)
        def heelf(P): return smax(up(P) - .0045, np.maximum(-(P[..., 1] - .062), P[..., 2] - .150), .008)
        def swoosh(P): c = .088 + .055 * np.clip((P[..., 1] + .16) / .22, 0, 1) ** 1.6; return smax(up(P) - .0042, np.maximum(abs(P[..., 2] - c) - .0135 * np.clip(1.2 - abs(P[..., 1] + .055) / .11, .1, 1), abs(P[..., 1] + .055) - .105), .005)
        lo, hi = (-.12, -.34, -.01), (.12, .16, .23); parts = [(up, U, .0068), (sole_, S, .0065), (capf, S, .0062), (heelf, A, .0062), (swoosh, A, .0052)]; made = [solid("shoe", f, lo, hi, m, self.feet[0], st, .6) for f, m, st in parts]
        for o in made: o.scale = (1.20, 1.20, 1.20)
        for o in made: d = link(bpy.data.objects.new(o.name, o.data), self.feet[1]); d.scale = (-1.20, 1.20, 1.20)
        F = Face(made[0])
        def top(x, y): h, n, _, _ = F.t.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1))); return (h or Vector((x, y, .14))) + Vector((0, 0, .006))
        self.feet = [empty("laces", (0, 0, 0), f) for f in self.feet[:2]] + self.feet; [setattr(e, "scale", (1.2,) * 3) for e in self.feet[:2]]
        for f in self.feet[:2]:
            for i in range(5): y = -.055 - .026 * i; hw = .036 + .002 * i; tube("lace", [top(-hw, y), top(-hw * .4, y - .006) + Vector((0, 0, .003)), top(hw * .4, y - .006) + Vector((0, 0, .003)), top(hw, y)], .0068, Lc, f)
            for s in (-1, 1): tube("bow", [top(0, -.045) + Vector((0, 0, .004)), top(s * .030, -.040) + Vector((0, 0, .012)), top(s * .052, -.060) + Vector((0, 0, .010)), top(s * .026, -.062) + Vector((0, 0, .010)), top(0, -.047) + Vector((0, 0, .006))], .0055, Lc, f)
            ball("knot", top(0, -.046) + Vector((0, 0, .004)), .0105, Lc, f, 14)
        self.feet = self.feet[2:]
def smooth_step(x, w): return np.clip(x / w + .5, 0, 1)
