"""Clothes for the human cast. Tops are cut around the actor's own body and simulated as cloth; jeans and shoes come with the body."""
from person import *
from tailor import cloth, along, fold, step_, shell
from scipy.interpolate import PchipInterpolator
from drape import *

def seg_t(P, a, b): ab = b - a; return ((P - a) @ ab) / (ab @ ab)
class Dressed(Person):
    ease = .021; sleeve = .0145; puff = 1.15; arm_puff = 1.20; hem_drop = .035
    def fit(self):
        """The body standing with its arms a little out, as a tailor would ask."""
        self.t1 = None; self.Gf, self.Pf = self.joints({**DEF, "handL": (.62, -.72, .02), "handR": (.62, -.72, .02)}, None, -self.wob); return self.Gf, self.Pf
    wob = .6 / .45
    def at_fit(self, k): v, cnt, idx, mi, uv, W = self.bod.parts[k]; return self.bod.skin(v, W, self.Gf, self.Pf), tri(cnt, idx), W
    def collider(self):
        """Everything a top can touch: trunk, arms and the upper jeans."""
        v, t, W = self.at_fit("body"); ok = W.sum(1) > .5; legs = W[:, [IDX[n] for n in NAMES if n[:-1] in ("thigh", "thigh2", "shin", "shin2", "foot", "toe")]].sum(1) > .35; ok &= ~legs; t = t[ok[t].all(1)]; vj, tj, Wj = self.at_fit("jeans"); up = vj[:, 2] > self.bod.J["thighL"][2] - .12; tj = tj[up[tj].all(1)]
        V = np.r_[v, vj]; T_ = np.r_[t, tj + len(v)]; W = np.r_[W, Wj]; u, T_ = np.unique(T_, return_inverse=True); self.col = (V[u], T_.reshape(-1, 3), W[u]); return self.col
    def weights(self, v, n=30, t=None):
        bv, _, bW = self.col; d, i = cKDTree(bv).query(v, k=8); q = 1 / (d ** 2 + 1e-5); q /= q.sum(1, keepdims=True); W = np.einsum("nk,nkb->nb", q, bW[i]); A, dg = adj(edges(t), len(v))
        for _ in range(n): W = .4 * W + .6 * (A @ W) / dg
        return W / W.sum(1, keepdims=True)
    def carry(self, v, W, G, P):
        """Points that move with the skeleton, from the fitting pose to any other."""
        D = np.einsum("bij,bkj->bik", G, self.Gf); T = P - np.einsum("bij,bj->bi", D, self.Pf); R_ = np.einsum("vb,bij->vij", W, D); return np.einsum("vij,vj->vi", R_, v) + W @ T, R_
    def top(self, fabric, rib, hood=True):
        self.fit(); bv, bt, bW = self.collider(); J = {n: self.Pf[IDX[n]] for n in NAMES}; hem = J["thighL"][2] - self.hem_drop; wrist = {s: (J["fore" + s], J["hand" + s]) for s in "LR"}; nk = J["neck"]
        armd = lambda P: np.minimum(*[np.minimum(np.linalg.norm(P - J["arm" + s] - np.clip(seg_t(P, J["arm" + s], J["fore" + s]), 0, 1)[:, None] * (J["fore" + s] - J["arm" + s]), axis=1), np.linalg.norm(P - J["fore" + s] - np.clip(seg_t(P, J["fore" + s], J["hand" + s]), 0, 1.2)[:, None] * (J["hand" + s] - J["fore" + s]), axis=1)) for s in "LR"])
        ft = lambda P, s: seg_t(P, *wrist[s]); side = lambda P: np.where(P[:, 0] > 0, 1, 0)
        def off(P):
            tl = np.where(P[:, 0] > 0, ft(P, "L"), ft(P, "R")); a = armd(P) < .075; e = np.where(a, self.sleeve, self.ease); e = np.where(a & (tl > .75), self.sleeve - (self.sleeve - .006) * np.clip((tl - .75) / .15, 0, 1), e); low = np.clip((P[:, 2] - hem) / .06, 0, 1); return np.where(a, e, .010 + (e - .010) * low)
        neck_d = lambda P: np.hypot(P[:, 0], P[:, 1] - nk[1] + .002) - .062 + np.clip(nk[2] - .010 - P[:, 2], 0, 1) * 9
        keep = lambda P: (P[:, 2] > hem) & (neck_d(P) > 0) & ~((ft(P, "L") > .90) & (P[:, 0] > J["foreL"][0] - .03)) & ~((ft(P, "R") > .90) & (P[:, 0] < J["foreR"][0] + .03))
        v, t = offset_shell(bv, bt, off, keep, .0095); n = len(v); W = self.weights(v, 30, t); be = np.unique(boundary(t)); tl = np.where(v[:, 0] > 0, ft(v, "L"), ft(v, "R")); arm = armd(v) < .070; pin = np.zeros(n); pin[~arm] = np.clip((hem + .034 - v[~arm, 2]) / .020, 0, 1); pin[arm] = np.maximum(pin[arm], np.clip((tl[arm] - .80) / .07, 0, 1)); pin = np.maximum(pin, np.clip((.030 - neck_d(v)) / .014, 0, 1)); pin[be] = 1
        ax = {s: ((J["fore" + s] - J["arm" + s]) / np.linalg.norm(J["fore" + s] - J["arm" + s]), (J["hand" + s] - J["fore" + s]) / np.linalg.norm(J["hand" + s] - J["fore" + s])) for s in "LR"}
        def stretch(m, d):
            a = armd(m) < .070; q = np.where(m[:, 0] > 0, ft(m, "L"), ft(m, "R")); Ax = np.where((m[:, 0] > 0)[:, None], np.where((q > 0)[:, None], ax["L"][1], ax["L"][0]), np.where((q > 0)[:, None], ax["R"][1], ax["R"][0])); c = (d * Ax).sum(1) ** 2; sl = (self.arm_puff - 1) * np.clip((q + .75) / .5, .15, 1.25); z = d[:, 2] ** 2; dn = (self.puff - 1) * np.clip((J["chest"][2] + .05 - m[:, 2]) / .08, .1, 1.3) * np.clip((m[:, 2] - hem - .03) / .05, 0, 1); return 1.02 + np.where(a, sl * c, dn * z)
        v00 = v.copy(); low = (v[:, 2] < hem + .024) & ~arm; r_ = np.hypot(v[low, 0], v[low, 1]); v[low, :2] *= ((r_ - .009 * np.clip((hem + .024 - v[low, 2]) / .012, 0, 1)) / r_)[:, None]                 # tucked inside the hem band
        c = Cloth(v, t, W, stretch, pin); bn = normals(bv, bt); rng = np.random.default_rng(4); x = v + rng.normal(size=v.shape) * .0012 * (1 - pin)[:, None]; x = c.solve(x, v, bv, bn, 220); self.c = c; c.x = x; self.off0 = x - v; self.hem = hem; self.Jf = J
        self.add("top", x, t, fabric, W, sub=1); self.layers.pop("top"); self.cl = bpy.data.objects["top"]; self.stuck = []
        hz = v00[(v[:, 2] < hem + .014) & ~arm]; ang = np.arctan2(hz[:, 1] - hz[:, 1].mean(), hz[:, 0]); cy = hz[:, 1].mean(); self.band("hem", (0, cy, hem + .010), (0, 0, -1), ang, np.hypot(hz[:, 0], hz[:, 1] - cy), [(-.010, .93), (-.008, .985), (.000, 1.015), (.030, 1.005), (.037, .975), (.034, .93)], rib, 118, (1, 0, 0), (0, 1, 0))
        for s, sd in BD.SIDES.items():
            a, b = wrist[s]; A_ = ax[s][1]; q = seg_t(v, a, b); k = arm & (q > .84) & (v[:, 0] * sd > 0); X_ = np.cross(A_, [0, 1, 0]); X_ /= np.linalg.norm(X_); Y_ = np.cross(A_, X_); r = v[k] - a - q[k][:, None] * (b - a); L_ = np.linalg.norm(b - a); at = a + (b - a) * .885; self.band("cuff" + s, at, A_, np.arctan2(r @ Y_, r @ X_), np.hypot(r @ X_, r @ Y_), [(-.002, .985), (.000, 1.06), (.005, 1.09), (.028, 1.02), (.034, .97), (.031, .88)], rib, 46, X_, Y_, L_)
        if hood: self.hood(fabric, nk); self.pocket(fabric); self.strings()
        else: self.collar(rib, nk)
        return x
    def band(self, name, at, d, ang, r, keys, m, ribs, X_, Y_, L_=0):
        """A ribbed knit band that carries on from the edge of the cloth."""
        H = np.linspace(0, 2 * np.pi, ribs * 6, endpoint=False); o = np.argsort(ang); a = np.r_[ang[o] - 2 * np.pi, ang[o], ang[o] + 2 * np.pi]; R_ = np.array([np.average(np.tile(r[o], 3), weights=np.exp(-((a - (h if h <= np.pi else h - 2 * np.pi)) / .22) ** 2)) for h in H]); K = np.array(keys); s = np.linspace(0, len(K) - 1, 16); Z = PchipInterpolator(np.arange(len(K)), K[:, 0])(s); F = PchipInterpolator(np.arange(len(K)), K[:, 1])(s); mid = np.clip(1.4 - abs(np.linspace(-1.3, 1.3, 16)), 0, 1); rb_ = .0016 * np.cos(H * ribs)
        at, d, X_, Y_ = map(np.array, (at, d, X_, Y_)); P = at + Z[:, None, None] * d + ((R_[None] * F[:, None] + rb_[None] * mid[:, None])[..., None]) * (np.cos(H)[None, :, None] * X_ + np.sin(H)[None, :, None] * Y_); v = P.reshape(-1, 3); n, k = 16, len(H); f = np.array([(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]); _, i = cKDTree(self.c.v).query(at + (R_[:, None]) * (np.cos(H)[:, None] * X_ + np.sin(H)[:, None] * Y_), k=6); W = np.tile(self.c.W[i].mean(1), (n, 1)); self.fitted(name, v, f, m, W)
    def fitted(self, name, v, f, m, W, sub=0):
        """A shape made in the fitting pose that follows the skeleton without being simulated."""
        o = self.add(name, v, f, m, W, sub=sub); self.layers.pop(name); self.follow = getattr(self, "follow", []) + [(o, v, W)]; return o
    def hood(self, fabric, nk):
        zc = nk[2] - .012; yc = nk[1] + .004
        def h(P):
            x, y, z = P[..., 0], P[..., 1] - yc, P[..., 2] - zc; th = np.arctan2(x, -y); c = np.cos(th); bk = np.clip(.5 - .5 * c, 0, 1); z = z - .020 * bk + .030 * np.exp(-(th / .50) ** 2) + .004 * np.cos(3 * th); R_ = .066 + .010 * bk; rr = np.hypot(x, y * .96) - R_; tl = .55 - .25 * bk; u = rr * np.cos(tl) + z * np.sin(tl); w = -rr * np.sin(tl) + z * np.cos(tl); a = .0125 + .010 * bk; b = .026 + .016 * bk; d = (np.sqrt((u / a) ** 2 + (w / b) ** 2 + 1e-9) - 1) * a
            d = d + .0035 * fold(2.5 * th + 40 * w + 1.2 * np.sin(3 * th), 1.4) * (.4 + bk) - .0012; bag = ellipsoid(np.stack([x, y - .088, z + .055], -1), (0, 0, 0), (.088, .034, .078)) + .004 * fold(70 * z + 2.0 * np.cos(9 * x) + 14 * abs(x), 1.3); d = smin(d, bag, .022); return smax(d, -(np.hypot(x, y) - .046), .006)
        v, t = shell(h, (-.15, -.13 + yc, zc - .16), (.15, .17 + yc, zc + .08), .0046, .8); W = np.zeros((len(v), len(NAMES))); q = np.clip((v[:, 2] - zc + .02) / .10, 0, .35); W[:, IDX["upper"]] = 1 - q; W[:, IDX["neck"]] = q; self.fitted("hood", v, t, fabric, W, 1)
    def collar(self, m, nk):
        """A ribbed neckband that grows out of the edge of the neck opening."""
        v = self.c.v; b = np.unique(boundary(self.c.t)); b = b[(np.hypot(v[b, 0], v[b, 1] - nk[1]) < .105) & (v[b, 2] > nk[2] - .09)]; e = v[b]; cy = nk[1] + .002; an = np.arctan2(e[:, 0], -(e[:, 1] - cy)); H = np.linspace(0, 2 * np.pi, 60 * 6, endpoint=False); a = np.r_[an, an - 2 * np.pi, an + 2 * np.pi]; w = np.exp(-((a[None] - H[:, None]) / .16) ** 2); w /= w.sum(1, keepdims=True); r0 = w @ np.tile(np.hypot(e[:, 0], e[:, 1] - cy), 3); z0 = w @ np.tile(e[:, 2], 3)
        K = np.array([(.0020, -.0110), (.0050, -.0075), (.0030, .0020), (-.0035, .0105), (-.0105, .0170), (-.0145, .0165), (-.0150, .0080), (-.0130, -.0020)]); s = np.linspace(0, len(K) - 1, 20); D, Z = PchipInterpolator(np.arange(len(K)), K)(s).T; mid = np.clip(1.5 - abs(np.linspace(-1.5, 1.5, 20)), 0, 1); r = r0 + D[:, None] + .0013 * np.cos(H * 60) * mid[:, None]; P = np.stack([r * np.sin(H), cy - r * np.cos(H), z0 + Z[:, None]], -1).reshape(-1, 3); k = len(H); f = np.array([(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(19) for j in range(k)]); W = np.tile(w @ np.tile(self.c.W[b], (3, 1)), (20, 1)); self.fitted("collar", P, f, m, W)
    # ---- things sewn on: they ride on the cloth itself
    def stick(self, name, P, f, m, lift, sub=0):
        """Fix points to the front of the cloth. P gives x and z; lift is the height above the cloth."""
        v, t = self.c.x, self.c.t; N = normals(v, t); fr = t[(N[t, 1].mean(1) < -.15)]; c = v[fr].mean(1); _, i = cKDTree(c[:, [0, 2]]).query(P[:, [0, 2]], k=14); T = v[fr[i]][:, :, :, [0, 2]]; a, b, d = T[:, :, 0], T[:, :, 1], T[:, :, 2]; p = P[:, None, [0, 2]]; cr = lambda u, w: u[..., 0] * w[..., 1] - u[..., 1] * w[..., 0]; A = cr(b - a, d - a); w1, w2 = cr(p - a, d - a) / A, cr(b - a, p - a) / A; bc = np.stack([1 - w1 - w2, w1, w2], -1); j = bc.min(-1).argmax(1); n = np.arange(len(P)); bc = np.clip(bc[n, j], -.3, 1.3); bc /= bc.sum(1, keepdims=True); I = fr[i[n, j]]; o = self.add(name, P, f, m, np.zeros((len(P), len(NAMES))), sub=sub); self.layers.pop(name); self.stuck.append((o, I, bc, lift)); return o
    def pocket(self, m):
        z0, z1, w0, w1 = self.hem + .030, self.hem + .128, .074, .050; n, k = 34, 44; V, U = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, k), indexing="ij"); cut = np.clip((V - .30) / .70, 0, 1) ** .85; X = U * (w0 + (w1 - w0) * cut); Z = z0 + (z1 - z0) * V; e = np.minimum(np.minimum(1 - abs(U), 1) * 12, np.minimum(V, 1 - V) * 14); lift = .0075 * np.clip(e, 0, 1) ** .5 - .0012; P = np.stack([X, 0 * X, Z], -1).reshape(-1, 3); f = np.array([(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]); self.stick("pocket", P, f, m, lift.ravel(), 1)
    def strings(self, m=None):
        m = m or mat("F5F3EE", .8, 0, "cloth"); nk = self.Jf["neck"]
        for s in (-1, 1):
            z = np.linspace(nk[2] - .052, nk[2] - .175 - .012 * s, 60); x = s * (.024 + .006 * np.sin(np.linspace(0, 2.6, 60))); k = 8; H = np.linspace(0, 2 * np.pi, k, endpoint=False); r = np.full(60, .0030); r[-9:] = .0041; r[-1] = .001; r[0] = .001; P = np.stack([(x[:, None] + r[:, None] * np.cos(H)), 0 * z[:, None] + 0 * H, np.repeat(z[:, None], k, 1)], -1).reshape(-1, 3); lift = (.0042 + r[:, None] * np.sin(H)).ravel(); f = np.array([(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(59) for j in range(k)]); self.stick("string" + str(s), P, f, m, lift)
    def simulate(self, G, P, iters=26):
        """One frame of cloth: carried along with the body, then settled against it."""
        c = self.c; tgt, R_ = self.carry(c.v, c.W, G, P); x = tgt + np.einsum("vij,vj->vi", R_, self.state if getattr(self, "state", None) is not None else self.off0); bv, bt, bW = self.col; b, _ = self.carry(bv, bW, G, P); x = c.solve(x, tgt, b, normals(b, bt), iters); self.state = np.einsum("vji,vj->vi", R_, x - tgt); self.cl.data.vertices.foreach_set("co", x.astype(np.float32).ravel()); self.cl.data.update(); N = normals(x, c.t); put = lambda o, q: (o.data.vertices.foreach_set("co", q.astype(np.float32).ravel()), o.data.update())
        for o, v, W in getattr(self, "follow", []): put(o, self.carry(v, W, G, P)[0])
        for o, I, bc, lift in self.stuck: n_ = (N[I] * bc[..., None]).sum(1); put(o, (x[I] * bc[..., None]).sum(1) + n_ / np.linalg.norm(n_, axis=1, keepdims=True) * np.asarray(lift)[:, None])
        return x
    def pose(self, p, gait=None, t=0.0):
        live = self.t1 is not None and 0 <= t - self.t1 < .2; super().pose(p, gait, t)
        if getattr(self, "c", None): self.simulate(*self.GP, self.settle if live else 70)
    settle = 16; runup = 8                                           # cloth remembers: a single frame needs the moments before it
    # ---- what comes with the body
    def tex(self, key, tint=None, rough=None, normal=1.0, gain=1.0, keep_=0.0, sheen=0.0):
        """A material from the source character's own painted textures, recoloured if asked (keep_ keeps some of the original colour)."""
        d = assets.CACHE / "bodies"; m = bpy.data.materials.new(key); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; im = lambda f, data: (lambda n: (setattr(n, "image", bpy.data.images.load(str(d / f), check_existing=True)), data and setattr(n.image.colorspace_settings, "name", "Non-Color"), n)[-1])(N.new("ShaderNodeTexImage"))
        t = im(f"{key}_diffuse.png", False); src = t.outputs[0]
        if tint:
            px = np.empty(len(t.image.pixels), np.float32); t.image.pixels.foreach_get(px); px = px.reshape(-1, 4)[::97]; lum = px[:, :3] ** 2.2 @ np.array([.2126, .7152, .0722]); mean = float(np.median(lum[lum > .004])); bw = N.new("ShaderNodeRGBToBW"); L.new(src, bw.inputs[0]); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = gain / mean; L.new(bw.outputs[0], q.inputs[0]); pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = .8; L.new(q.outputs[0], pw.inputs[0]); w = N.new("ShaderNodeVectorMath"); w.operation = "SCALE"; w.inputs[0].default_value = lin(tint)[:3]; L.new(pw.outputs[0], w.inputs["Scale"]); src = w.outputs[0]
        L.new(src, p.inputs["Base Color"]); r = d / f"{key}_roughness.png"
        if rough is not None: p.inputs["Roughness"].default_value = rough
        elif r.exists(): L.new(im(r.name, True).outputs[0], p.inputs["Roughness"])
        if (d / f"{key}_normal.png").exists(): n = N.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = normal; L.new(im(f"{key}_normal.png", True).outputs[0], n.inputs["Color"]); L.new(n.outputs[0], p.inputs["Normal"])
        p.inputs["Sheen Weight"].default_value = sheen; return m
    def skin_mat(self):
        """Living skin: warm light under the surface, and a little redder at the knuckles and fingertips."""
        m = bpy.data.materials.new("skin"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; a = N.new("ShaderNodeAttribute"); a.attribute_name = "red"; x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs["A"].default_value = lin(self.skin); x.inputs["B"].default_value = lin(self.flush); L.new(a.outputs["Fac"], x.inputs["Factor"]); L.new(x.outputs["Result"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .48; p.inputs["Subsurface Weight"].default_value = .25; p.inputs["Subsurface Scale"].default_value = .03; p.inputs["Subsurface Radius"].default_value = (1, .35, .2); p.inputs["Specular IOR Level"].default_value = .4; return m
    flush = "E08A6C"
    def hands(self):
        ok = [i for i, n in enumerate(NAMES) if n[:4] == "hand" or n[:-2] in BD.FING or n[:5] == "fore2"]; o = self.part("body", self.skin_mat(), lambda v, W: (W[:, ok].sum(1) > .5) & (W.sum(1) > .5), "hands"); _, v, W = self.layers["hands"]; J = self.bod.J; pts = [J[f"{f}{i}{s}"] for f in BD.FING for i in (1, 2) for s in "LR"]; tips = [J[f"{f}3{s}"] + (J[f"{f}3{s}"] - J[f"{f}2{s}"]) * .9 for f in BD.FING for s in "LR"]; r = np.zeros(len(v))
        for c, q, k in [(c, .007, .45) for c in pts] + [(c, .009, .75) for c in tips]: r = np.maximum(r, k * np.exp(-(np.linalg.norm(v - c, axis=1) / q) ** 2))
        o.data.attributes.new("red", "FLOAT", "POINT").data.foreach_set("value", r.astype(np.float32))
    sole_z = .021; jean_ease = .010
    def bottoms(self, jeans="3C62A0", shoes=None, jeans_kw={}):
        self.part("jeans", self.tex("snow-pants", jeans, .92, .45, sheen=.04, **jeans_kw)); o, v, W = self.layers["jeans"]; t = tri(self.bod.parts["jeans"][1], self.bod.parts["jeans"][2]); self.layers["jeans"] = (o, v + normals(v, t) * (.0008 + self.jean_ease * np.clip((self.bod.J["thighL"][2] - self.hem_drop - .042 - v[:, 2]) / .10, 0, 1))[:, None], W)          # looser below the hem of the top
        m = self.tex("snow-shoes", shoes, None, 1.0) if shoes else self.tex("snow-shoes"); o = self.part("shoe", [m, mat("F7F5F0", .55)]); _, v, _ = self.layers["shoe"]; [setattr(f, "material_index", int(np.mean([v[i, 2] for i in f.vertices]) < self.sole_z)) for f in o.data.polygons]; self.part("sole", mat("F7F5F0", .55)); self.part("lace", mat("F7F5F0", .6))
    def backpack(self, colour, dark):
        """A soft pack on the back, with straps that lie on the cloth."""
        nk = self.Jf["neck"]; m, d = cloth("jogging_melange", colour, 20, .2), cloth("jogging_melange", dark, 20, .2); zc = nk[2] - .165; yc = float(self.c.x[:, 1].max()) + .040
        rbx = lambda P, c, h, r: (lambda q: np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r)(abs(P - np.array(c)) - np.array(h) + r)
        body_ = lambda P: rbx(P, (0, yc, zc), (.094, .046, .125), .040) + .0022 * np.sin(38 * P[..., 2] + 6 * P[..., 0]) * np.clip(P[..., 1] - yc, 0, .03) / .03; pk = lambda P: rbx(P, (0, yc + .044, zc - .045), (.066, .020, .060), .018)
        for n, f, mt, st in (("pack", body_, m, .0062), ("packpocket", pk, d, .0052)): v, t = shell(f, (-.13, yc - .08, zc - .16), (.13, yc + .10, zc + .16), st, .7); W = np.zeros((len(v), len(NAMES))); W[:, IDX["upper"]] = .6; W[:, IDX["chest"]] = .4; self.fitted(n, v, t, mt, W, 1)
        for s in (-1, 1):
            z = np.linspace(nk[2] - .030, zc - .075, 70); q = np.linspace(0, 1, 70); x = s * (.064 + .012 * q + .046 * q ** 3); k = 7; u = np.linspace(-1, 1, k); P = np.stack([x[:, None] + u * .0135, 0 * z[:, None] + 0 * u, np.repeat(z[:, None], k, 1)], -1).reshape(-1, 3); lift = np.tile(.0075 * (1 - u ** 4) - .001, (70, 1)).ravel(); f = np.array([(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(69) for j in range(k - 1)]); self.stick("strap" + str(s), P, f, m, lift, 1)
    # ---- head
    tint = None; iris = None
    def tone(self):
        """Give the face the actor's own skin tone and eye colour."""
        done = set()
        def walk(T_):
            if T_.name in done: return
            done.add(T_.name)
            for n in list(T_.nodes):
                if n.type == "GROUP" and n.node_tree: walk(n.node_tree)
                if n.type == "BSDF_PRINCIPLED":
                    for k in ("Base Color",):
                        i = n.inputs[k]; q = T_.nodes.new("ShaderNodeVectorMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = self.tint
                        if i.links: T_.links.new(i.links[0].from_socket, q.inputs[0]); T_.links.new(q.outputs[0], i)
                        else: i.default_value = [a * b for a, b in zip(i.default_value[:3], self.tint)] + [1]
        for m in self.geo["head"].data.materials:
            if m and re.search(r"head$|lips", m.name): walk(m.node_tree)
    brow = "2A170E"; brow_thick = 1.0; cast_hair = "3B2215"
    def hair_up(self):
        self.headO = empty("hairroot"); self.hair(); self.tone() if self.tint else None
        for n in bpy.data.materials.keys():
            if n.startswith("ellie.head_hair"): self.flat(bpy.data.materials[n], self.cast_hair, .9)
            if n.startswith("ellie.eyebrows"): self.flat(bpy.data.materials[n], self.brow, .75)
        if self.brow_thick != 1:
            e = self.geo["eyebrows"].data; v = np.array([q.co[:] for q in e.vertices]); w = v.copy()
            for s in (-1, 1): i = np.where(v[:, 0] * s > 0)[0]; c = np.polyfit(v[i, 0], v[i, 2], 3); m = np.polyval(c, v[i, 0]); w[i, 2] = m + (v[i, 2] - m) * self.brow_thick
            e.vertices.foreach_set("co", w.astype(np.float32).ravel()); e.update()
    def flat(self, m, col, rough): N, L = m.node_tree.nodes, m.node_tree.links; o = next(n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output); b = N.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = lin(col); b.inputs["Roughness"].default_value = rough; L.new(b.outputs[0], o.inputs[0])
    def scalp(self, rng, n, keep=None, extra=0.0):
        """Random roots on the part of the head that grows hair, with outward normals (head at rest)."""
        if not hasattr(self, "sc"):
            h = self.geo["head"]; me = h.data; me.calc_loop_triangles(); ids = [i for i, m in enumerate(me.materials) if m and "head_hair" in m.name]; V = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles if me.polygons[t.polygon_index].material_index in ids]); sk = cKDTree(V[np.unique(T)]); al = np.array([t.vertices[:] for t in me.loop_triangles]); q = V[al].mean(1); near = (sk.query(q)[0] < extra) & (q[:, 2] > V[T.ravel()][:, 2].min() + .10) & (q[:, 1] < 0); T = np.vstack([T, al[near]]) if extra else T; c = V[T.ravel()].mean(0); a, b, d = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; N = np.cross(b - a, d - a); ar = np.linalg.norm(N, axis=1); N = N / ar[:, None]; Nv = np.zeros_like(V); np.add.at(Nv, T.ravel(), np.repeat(N * ar[:, None], 3, 0)); self.sc = (V, T, unit(Nv), ar / ar.sum(), c)
        V, T, Nv, pr, c = self.sc; m = n * 3; i = rng.choice(len(T), m, p=pr); u, v = rng.random(m), rng.random(m); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; w = np.stack([1 - u - v, u, v], -1); P = (V[T[i]] * w[..., None]).sum(1); N = unit((Nv[T[i]] * w[..., None]).sum(1)); k = keep(P) if keep else np.ones(m, bool); return P[k][:n], N[k][:n], c
    def hair(self): ...
    def extra(self, p, t, am, two):
        b = self.B["DEF-Head"]; self.headO.matrix_world = self.R.matrix_world @ b.matrix @ b.bone.matrix_local.inverted()
