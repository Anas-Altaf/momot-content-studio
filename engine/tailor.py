"""Clothes and hair for film actors. Garments are sculpted on the actor in a relaxed fitting pose, then attached to the skeleton,
so they bend with the body. Everything here is in the rig's own metres; the front is -y."""
import re
from scipy.sparse import coo_matrix
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import assets
from actor import *
from film import strands, unit, groom

def cloth(name, tint=None, size=6.0, bump=.35, dark=0.0, sheen=.3, rough=.9, contrast=.6):
    """A scanned fabric wrapped on from three sides, fixed to the garment so it never slides."""
    key = ("cloth", name, tint, size, dark)
    from base import _mats
    if key in _mats: return _mats[key]
    F = assets.texture(name); m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; a = N.new("ShaderNodeAttribute"); a.attribute_name = "pref"; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (size,) * 3; L.new(a.outputs["Vector"], mp.inputs[0])
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(F["Diffuse"]), check_existing=True); t.projection = "BOX"; t.projection_blend = .25; L.new(mp.outputs[0], t.inputs[0]); src = t.outputs[0]; bw = N.new("ShaderNodeRGBToBW"); L.new(src, bw.inputs[0])
    if tint:
        px = np.empty(len(t.image.pixels), np.float32); t.image.pixels.foreach_get(px); mean = float((px.reshape(-1, 4)[::7, :3] ** 2.2 @ np.array([.2126, .7152, .0722])).mean()); d = N.new("ShaderNodeMath"); d.operation = "MULTIPLY"; d.inputs[1].default_value = 1 / max(mean, .01); L.new(bw.outputs[0], d.inputs[0]); w = N.new("ShaderNodeMath"); w.operation = "POWER"; w.inputs[1].default_value = contrast; L.new(d.outputs[0], w.inputs[0]); s = N.new("ShaderNodeVectorMath"); s.operation = "SCALE"; s.inputs[0].default_value = lin(tint)[:3]; L.new(w.outputs[0], s.inputs["Scale"]); src = s.outputs[0]
    L.new(src, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough; p.inputs["Sheen Weight"].default_value = sheen; p.inputs["Sheen Roughness"].default_value = .35; p.inputs["Specular IOR Level"].default_value = .25; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .004; L.new(bw.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); _mats[key] = m; return m

fold = lambda x, q=1.6: np.maximum(0, np.sin(x)) ** q
step_ = lambda x, w: np.clip(x / w + .5, 0, 1) ** 2 * (3 - 2 * np.clip(x / w + .5, 0, 1))
def shell(f, lo, hi, step, soft=.8):
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / step).astype(int) + 1; G = np.stack(np.meshgrid(*[lo[i] + step * np.arange(n[i]) for i in range(3)], indexing="ij"), -1).astype(np.float32); D = gaussian_filter(f(G), soft); v, t, _, _ = marching_cubes(D, 0, spacing=(step,) * 3, gradient_direction="ascent"); return relax(v + lo, t), t
def links(f, n): e = np.vstack([f[:, [i, (i + 1) % f.shape[1]]] for i in range(f.shape[1])]); A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); A.data[:] = 1; return A, np.maximum(1, np.asarray(A.sum(1)).ravel())[:, None]
def relax(v, t, n=30):
    """Slide points along the surface until the triangles are even. Uneven slivers fold over when cloth bends."""
    A, d = links(t, len(v)); v = v.copy()
    for i in range(n):
        q = (A @ v) / d - v; c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); N = np.zeros_like(v); [np.add.at(N, t[:, k], c) for k in range(3)]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); v = v + .55 * (q - N * (q * N).sum(1, keepdims=True)) + (.10 * N * (q * N).sum(1, keepdims=True) if i % 6 == 0 else 0)
    return v
def along(P, a, b):
    """Position along a limb (0-1), distance from its axis and angle round it."""
    a, b = np.array(a), np.array(b); ax = b - a; L = np.linalg.norm(ax); ax = ax / L; q = P - a; t = q @ ax; r = q - t[..., None] * ax; u = np.cross(ax, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(ax, u); return t / L, np.linalg.norm(r, axis=-1), np.arctan2(r @ w, r @ u)

class Tailored(Actor):
    cast_hair = "3B2215"; fit_arm = .92
    def build(self):
        self.t = 0; self.place((0, 0, 0), 0, 1); self.R.scale = (1, 1, 1); p = {**DEF, "handL": (self.fit_arm, -.40, .05), "handR": (self.fit_arm, -.40, .05)}; self.proportions(); self.pose(p, None, 0); self.R.scale = (1, 1, 1); bpy.context.view_layer.update(); bones = [b for b in self.B if b.name.startswith("DEF-")]; self.M0 = {b.name: np.array(b.matrix @ b.bone.matrix_local.inverted()) for b in bones}; self.seg = {b.name: (np.array(b.head), np.array(b.tail)) for b in bones}; J = lambda n: self.seg["DEF-" + n][0]
        self.J = {k + s: J(n + "." + s) for s in "LR" for k, n in (("sh", "UpperArm1"), ("el", "Forearm1"), ("wr", "Wrist"), ("hip", "Thigh1"), ("kn", "Knee1"), ("an", "Foot"))}; self.headO = empty("hairroot"); self.hair(); self.outfit(); [setattr(self, k, None) for k in ("M0",)]
        mt = bpy.data.materials
        for n in mt.keys():
            if n.startswith("ellie.head_hair"): self.flat(mt[n], self.cast_hair, .9)
            if n.startswith("ellie.eyebrows"): self.flat(mt[n], self.brow, .75)
        if self.brow_thick != 1:
            e = self.geo["eyebrows"].data; v = np.array([q.co[:] for q in e.vertices]); w = v.copy()
            for s in (-1, 1): i = np.where(v[:, 0] * s > 0)[0]; c = np.polyfit(v[i, 0], v[i, 2], 3); m = np.polyval(c, v[i, 0]); w[i, 2] = m + (v[i, 2] - m) * self.brow_thick
            e.vertices.foreach_set("co", w.astype(np.float32).ravel()); e.update()
    brow = "2A170E"; brow_thick = 1.0
    def flat(self, m, col, rough): N, L = m.node_tree.nodes, m.node_tree.links; o = next(n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output); b = N.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = lin(col); b.inputs["Roughness"].default_value = rough; L.new(b.outputs[0], o.inputs[0])
    def proportions(self):
        """Broader or narrower shoulders, a bigger head, a shorter neck."""
        for n, sd in (("L", 1), ("R", -1)): self.move(f"ROOT-UpperArm.{n}", (sd * self.wide_shoulders, 0, self.shoulder_drop))
        self.move("ROOT-Neck", (0, 0, -self.neck_drop)); self.B["ROOT-Head"].scale = (self.head_scale,) * 3
    shoulder_drop = 0; neck_drop = 0
    # ---- attaching
    def attach(self, name, v, f, m, bones, spread=3.2, smooth_n=12, rest=False, guard=None, like=None):
        """Bind a fitted shape to the skeleton. bones: pattern of deform bones that may carry it."""
        v = np.asarray(v, float); names = self.fit[like][2] if like else [b for b in self.seg if re.fullmatch("DEF-(" + bones + ")", b)]; assert names, bones; D = []
        for b in names: a, c = self.seg[b]; ab = c - a; t = np.clip(((v - a) @ ab) / max(ab @ ab, 1e-9), 0, 1); d = np.linalg.norm(v - a - t[:, None] * ab, axis=1); side = 1 if b.endswith(".L") else (-1 if b.endswith(".R") else 0); D.append(d + (np.maximum(0, -v[:, 0] * side - .004) * 3 if side else 0) + (guard(b, v) if guard else 0))
        W = 1 / (np.array(D).T ** spread + 1e-6); W /= W.sum(1, keepdims=True); f = np.asarray(f); e = np.vstack([f[:, [i, (i + 1) % f.shape[1]]] for i in range(f.shape[1])]); n = len(v); A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); A.data[:] = 1; deg = np.maximum(1, np.asarray(A.sum(1)).ravel())
        for _ in range(smooth_n): W = .5 * W + .5 * (A @ W) / deg[:, None]
        W = self.borrow(like, v) if like else np.maximum(0, W - .015); W = np.round(W / W.sum(1, keepdims=True) * 1000) / 1000; W /= W.sum(1, keepdims=True); self.fit = {**getattr(self, "fit", {}), name: (v, W, names)}; v0 = v
        if not rest: M = np.einsum("ij,jkl->ikl", W, np.stack([self.M0[b] for b in names])); v0 = np.linalg.solve(M, np.c_[v, np.ones(n)][..., None])[:, :3, 0]
        o = np_mesh(name, v0, f, m, self.R); at = o.data.attributes.new("pref", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", v.astype(np.float32).ravel())
        for j, b in enumerate(names):
            g = o.vertex_groups.new(name=b); w = W[:, j]; q = np.round(w * 1000).astype(int)
            for k in np.unique(q[q > 0]): g.add(np.where(q == k)[0].tolist(), float(k) / 1000, "REPLACE")
        md = o.modifiers.new("skin", "ARMATURE"); md.object = self.R; self.geo[name] = o
        if n > 6000 and not rest: q = o.modifiers.new("ease", "SMOOTH"); q.factor = .45; q.iterations = 2
        if name == "hoodie":                                         # let the cloth under the arms relax instead of pinching
            g = o.vertex_groups.new(name="armpit"); r_ = np.minimum(*[np.linalg.norm(v - (self.J["sh" + s] + np.array([np.sign(self.J["sh" + s][0]) * .020, 0, -.055])), axis=1) for s in "LR"]); w_ = np.round(np.clip(1.25 - r_ / .085, 0, 1) * 20).astype(int); [g.add(np.where(w_ == k)[0].tolist(), k / 20, "REPLACE") for k in range(1, 21) if (w_ == k).any()]; q = o.modifiers.new("armpit", "SMOOTH"); q.factor = .5; q.iterations = 26; q.vertex_group = "armpit"
        return o
    def borrow(self, like, v):
        """Move exactly as the garment underneath does."""
        d, i = cKDTree(self.fit[like][0]).query(v, k=4); q = 1 / (d + 1e-4); return (self.fit[like][1][i] * (q / q.sum(1, keepdims=True))[..., None]).sum(1)
    def tubeband(self, name, a, d, keys, m, bones, folds=None, n=22, k=260, power=2.0, turn=0, like=None):
        """A ring of cloth round a limb: keys are (distance along d, rx, ry)."""
        K = np.array(keys, float); s = np.r_[0, np.cumsum(np.hypot(np.diff(K[:, 0]), np.diff(K[:, 1])))]; R_ = PchipInterpolator(s / s[-1], K)(np.linspace(0, 1, n)); H = np.linspace(0, 2 * np.pi, k, endpoint=False); V = np.linspace(0, 1, n)[:, None] * np.ones(k); d = np.array(d) / np.linalg.norm(d); x = np.array([1., 0, 0]); x = x - d * (x @ d) if abs(d[0]) < .95 else np.array([0, 0, 1.]) - d * d[2]; x /= np.linalg.norm(x); y = np.cross(d, x); e = 2 / power; c, q = np.cos(H), np.sin(H); X, Y = np.sign(c) * abs(c) ** e, np.sign(q) * abs(q) ** e; g = folds(V, H[None] * np.ones((n, 1))) if folds else np.zeros((n, k)); P = np.array(a) + R_[:, 0, None, None] * d + ((R_[:, 1, None] + g) * X)[..., None] * x + ((R_[:, 2, None] + g) * Y)[..., None] * y; f = grid_faces(n, k, True); return self.attach(name, P.reshape(-1, 3), f, m, bones, smooth_n=2, like=like)
    # ---- garments
    def hoodie(self, fabric, ribbed, cord="F5F3EE", hood=True, pocket=True, girth=1.0, hem=.535):
        J = self.J; Z = [hem, hem + .020, hem + .07, .70, .80, .865, .900, .925, .950]; rx = PchipInterpolator(Z, np.array([.120, .136, .140, .134, .130, .124, .108, .080, .060]) * girth); ry = PchipInterpolator(Z, np.array([.096, .110, .113, .107, .102, .093, .080, .066, .056]) * girth); ph = np.random.default_rng(3).uniform(0, 6.28, 20)
        def f(P):
            x, y, z = P[..., 0], P[..., 1], P[..., 2]; zc = np.clip(z, Z[0], Z[-1]); a, b = rx(zc), ry(zc); r = ((abs(x) / a) ** 2.3 + (abs(y + .002) / b) ** 2.3) ** (1 / 2.3); H = np.arctan2(y, x); v = (zc - Z[0]) / (Z[-1] - Z[0]); g = lambda c, s: np.exp(-((v - c) / s) ** 2); fr = np.clip(-np.sin(H), 0, 1)
            w = .0060 * fold(8 * H + 1.4 * np.sin(3 * H + ph[0])) * g(.06, .06) + .0055 * fold(15 * v + 1.9 * np.sin(2 * H + ph[1]) + 1.1 * np.sin(3 * H + ph[2])) * g(.20, .12) + .0060 * fold(13 * v - 4.2 * abs(np.cos(H)) + .8 * np.sin(4 * H + ph[3])) * g(.62, .14) * abs(np.cos(H)) ** 1.5 + .003 * np.sin(3 * H + 7 * v + ph[4])
            if pocket: w = w + .0042 * step_(.092 - .040 * np.clip((z - hem - .085) / .075, 0, 1) - abs(x), .010) * step_(z - hem - .040, .006) * step_(hem + .165 - z, .006) * (y < 0)
            d = (r - 1) * np.minimum(a, b) - w; d = np.maximum(d, np.maximum(Z[0] - z, z - Z[-1]))
            for s in "LR":
                S_, E_, W_ = J["sh" + s], J["el" + s], J["wr" + s]; W2 = W_ - (W_ - E_) / np.linalg.norm(W_ - E_) * .020; In = S_ + np.array([-.030 * np.sign(S_[0]), 0, -.012]); t1, _, h1 = along(P, S_, E_); t2, _, h2 = along(P, E_, W2); q = ph[5:] if s == "L" else ph[9:]
                el = np.exp(-((t1 - 1.0) / .28) ** 2) * (t1 < 1.05) + np.exp(-(t2 / .30) ** 2) * (t2 > -.05); w1 = .0062 * fold(17 * t1 + 1.8 * np.sin(h1 + q[0]) + .9 * np.sin(2 * h1 + q[1])) * np.exp(-((t1 - .95) / .30) ** 2) + .0045 * fold(11 * t1 + 2.0 * np.sin(h1 + q[2])) * np.exp(-((t1 - .35) / .25) ** 2); w2 = .0062 * fold(16 * t2 + 1.9 * np.sin(h2 + q[3]) + 1.0 * np.sin(2 * h2 + q[4])) * np.exp(-((t2 - .12) / .22) ** 2) + .0072 * fold(19 * t2 + 1.6 * np.sin(h2 + q[1]) + 1.2 * np.sin(3 * h2 + q[2])) * np.exp(-((t2 - .84) / .16) ** 2)
                arm = smin(capsule(P, In, S_, .050, .0535), capsule(P, S_, E_, .0535, .0520) - np.clip(w1, 0, .008) * ((t1 > -.1) & (t1 < 1.1)), .01); arm = smin(arm, capsule(P, E_, W2, .0520, .0490) - np.clip(w2, 0, .009) * ((t2 > -.1) & (t2 < 1.1)), .012); d = smin(d, arm, .026)
            return d
        X = max(abs(J["wrL"][0]), .2) + .08; v, t = shell(f, (-X, -.17, hem - .02), (X, .17, 1.02), .0056, .7); self.attach("hoodie", v, t, fabric, r"Spine|Belly|Chest|Shoulder\.[LR]|UpperArm[12]\.[LR]|Forearm[12]\.[LR]", 3.0, 34, guard=lambda b, v: self.torsoish(v, rx) * (1.0 if "Forearm" in b else (.5 if "UpperArm2" in b else (.05 if "UpperArm1" in b else 0)))); rb = lambda n, a: (lambda V, H: a * abs(np.sin(H * n / 2)))
        self.tubeband("hem", (0, -.002, hem - .036), (0, 0, 1), [(0, .111 * girth, .088 * girth), (.004, .119 * girth, .095 * girth), (.040, .123 * girth, .099 * girth), (.052, .117 * girth, .093 * girth)], ribbed, "Spine", rb(110, .0024), 18, 880, 2.3, like="hoodie")
        for s in "LR": E_, W_ = J["el" + s], J["wr" + s]; d = W_ - E_; d /= np.linalg.norm(d); self.tubeband("cuff" + s, W_ - d * .030, d, [(0, .0395, .0395), (.006, .0375, .0375), (.030, .0345, .0345), (.036, .0300, .0300)], ribbed, rf"Forearm2\.{s}|Wrist\.{s}", rb(46, .0020), 14, 368)
        self.front = lambda x, z: -float(ry(z)) * max(0, 1 - (abs(x) / float(rx(z))) ** 2.3) ** (1 / 2.3) - .002
        if hood:
            zc = .950 - self.neck_drop * .4
            def h(P):
                a = rad(-17); y, z = P[..., 1] - .010, P[..., 2] - zc; Q = np.stack([P[..., 0], y * np.cos(a) + z * np.sin(a), -y * np.sin(a) + z * np.cos(a)], -1); th = np.arctan2(Q[..., 0], -Q[..., 1]); Q[..., 2] += .040 * np.exp(-(th / .55) ** 2) - .008 * np.cos(2 * th); R_ = .092 + .018 * np.cos(th); d_ = np.sqrt(((np.hypot(Q[..., 0] / 1.08, Q[..., 1]) - R_)) ** 2 + (Q[..., 2] / 1.10) ** 2) - (.0290 - .0120 * np.exp(-(th / .6) ** 2)) - .0030 * np.sin(4 * th + .5); bag = ellipsoid(P, (0, .088, zc - .050), (.112, .056, .092)) - .004 * fold(26 * P[..., 2] + 2 * np.cos(9 * P[..., 0])); d_ = smin(d_, bag, .030); d_ = smax(d_, -capsule(P, (0, -.012, zc - .05), (0, .004, zc + .20), .070, .092), .012); return smax(d_, -capsule(P, (0, .062, zc + .055), (0, .118, zc - .016), .022, .012), .022)
            v, t = shell(h, (-.17, -.16, zc - .18), (.17, .19, zc + .09), .0048, .9); self.attach("hood", v, t, fabric, r"Chest|Neck", 2.6, 25)
            for s in (-1, 1):
                pts = [(s * .034, -.112, zc - .034), (s * .040, self.front(.040, .90) - .012, .905), (s * .044, self.front(.044, .85) - .008, .85), (s * .045, self.front(.045, .79) - .007, .79), (s * .047, self.front(.047, .735) - .008, .735 - .006 * s)]; C = np.array(pts); q = np.linspace(0, 1, 40); C = PchipInterpolator(np.linspace(0, 1, 5), C)(q); self.rope("cord", C, .0046, mat(cord, .8, 0, "cloth"), "Chest|Belly|Spine"); e_ = C[-1]; self.rope("tip", np.array([e_ + [0, 0, .004], e_ - [0, 0, .008], e_ - [0, 0, .018]]), .0050, mat("C9CDD2", .25, .6), "Chest|Belly|Spine")
        else: self.tubeband("collar", (0, .000, .950 - self.neck_drop * .4), (0, .08, 1), [(-.004, .076, .068), (.006, .073, .065), (.020, .064, .057), (.025, .059, .052), (.016, .057, .050)], ribbed, "Chest", rb(64, .0022), 16, 512)
    def torsoish(self, v, rx):
        """1 on the body of the top, 0 on the sleeves: keeps the arms from dragging the chest about."""
        J = self.J; d = np.minimum(*[np.minimum(capsule(v, J["sh" + s], J["el" + s], .056), capsule(v, J["el" + s], J["wr" + s], .054)) for s in "LR"]); inside = np.clip((np.interp(v[:, 2], np.linspace(.53, .99, 30), rx(np.linspace(.53, .99, 30))) + .006 + .026 * np.clip((.80 - v[:, 2]) / .06, 0, 1) - abs(v[:, 0])) / .016, 0, 1); return inside * np.clip((.885 - v[:, 2]) / .03, 0, 1) * np.maximum(np.clip(d / .012 + .35, 0, 1), np.clip((.76 - v[:, 2]) / .05, 0, 1))
    def rope(self, name, C, r, m, bones, k=10):
        T = unit(np.gradient(C, axis=0)); x = np.cross(T, [0, 1, 0]); x = unit(np.where(np.linalg.norm(x, axis=1, keepdims=True) < .1, np.array([[1., 0, 0]]), x)); y = np.cross(T, x); h = np.linspace(0, 2 * np.pi, k, endpoint=False); rr = np.full(len(C), r); rr[0] *= .4; rr[-1] *= .4; P = C[:, None] + rr[:, None, None] * (np.cos(h)[None, :, None] * x[:, None] + np.sin(h)[None, :, None] * y[:, None]); return self.attach(name, P.reshape(-1, 3), grid_faces(len(C), k, True), m, bones, smooth_n=1, like="hoodie")
    def jeans(self, denim, turnup, leg=1.0, crotch=.512, hips=.95):
        J = self.J; ph = np.random.default_rng(9).uniform(0, 6.28, 12)
        def f(P):
            d = ellipsoid(P, (0, .002, .625), (.112 * hips, .088 * hips, .105)); Ls = []
            for i, s in enumerate("LR"):
                H_, K_, A_ = J["hip" + s].copy(), J["kn" + s], J["an" + s]; H_[0] *= .98; A2 = A_ + (K_ - A_) / np.linalg.norm(K_ - A_) * .030; t1, _, h1 = along(P, H_, K_); t2, _, h2 = along(P, K_, A2); q = ph[i * 5:]; w1 = .0050 * fold(12 * t1 + 2.0 * np.sin(h1 + q[0]) + np.sin(2 * h1 + q[1])) * np.exp(-((t1 - .92) / .20) ** 2) + .0045 * fold(14 * t1 - 2.4 * np.cos(h1) + q[2]) * np.exp(-((t1 - .15) / .16) ** 2); w2 = .0050 * fold(13 * t2 + 2.0 * np.sin(h2 + q[3]) + 1.1 * np.sin(2 * h2 + q[0])) * np.exp(-((t2 - .10) / .18) ** 2) + .0065 * fold(18 * t2 + 1.9 * np.sin(h2 + q[1]) + 1.3 * np.sin(2 * h2 + q[2])) * np.exp(-((t2 - .88) / .17) ** 2)
                Ls.append(smin(capsule(P, H_, K_, .0585 * leg, .0545 * leg) - np.clip(w1, 0, .008) * ((t1 > -.05) & (t1 < 1.05)), capsule(P, K_, A2, .0545 * leg, .0480 * leg) - np.clip(w2, 0, .008) * ((t2 > -.05) & (t2 < 1.05)), .012))
            k = .003 + .030 * step_(P[..., 2] - crotch - .02, .06); return smin(d, smin(Ls[0], Ls[1], k), .028)
        v, t = shell(f, (-.26, -.13, .07), (.26, .13, .72), .0052, .7); self.attach("jeans", v, t, denim, r"Spine|Thigh[12]\.[LR]|Knee[12]\.[LR]", 3.6, 10)
        for s in "LR": K_, A_ = J["kn" + s], J["an" + s]; d = K_ - A_; d /= np.linalg.norm(d); self.tubeband("turnup" + s, A_ + d * .018, d, [(.004, .040 * leg, .040 * leg), (0, .0500 * leg, .0500 * leg), (.006, .0545 * leg, .0545 * leg), (.030, .0545 * leg, .0545 * leg), (.037, .0510 * leg, .0510 * leg), (.034, .044 * leg, .044 * leg)], turnup, rf"Knee2\.{s}", lambda V, H: .0013 * np.sin(3 * H + 1) + .0007 * np.sin(8 * H), 20, 120)
    def sneakers(self, upper, accent, sole="FAF9F6", lace="FFFFFF", size=.455):
        U, A_, So, Lc = upper if not isinstance(upper, str) else mat(upper, .6, .05, "clay"), mat(accent, .5, .1, "clay"), mat(sole, .5, .08), mat(lace, .75, 0, "cloth"); w = lambda y: np.interp(y, [-.315, -.27, -.18, -.06, .05, .10, .13], [.034, .076, .096, .088, .080, .068, .03])
        def outline(P, z0, z1, g, r): y = np.clip(P[..., 1], -.312, .128); dx = abs(P[..., 0] - .012 * np.sin((P[..., 1] + .1) * 7)) - w(y) - g; dy = np.maximum(-.315 - g - P[..., 1], P[..., 1] - .13 - g); dz = abs(P[..., 2] - (z0 + z1) / 2) - (z1 - z0) / 2 + r; return smax(smax(dx, dy, .03) + r, dz, .012) - r * .6
        def up(P): toe = ellipsoid(P, (.004, -.205, .070), (.092, .118, .070)); m_ = ellipsoid(P, (0, -.075, .095), (.084, .150, .094)); heel = ellipsoid(P, (0, .045, .110), (.080, .088, .110)); d = smin(smin(toe, m_, .05), heel, .05); d = smin(d, capsule(P, (0, .010, .13), (0, .026, .188), .078, .078), .04); d = smax(d, -capsule(P, (0, .018, .178), (0, .034, .32), .064, .070), .012); return smax(d, -(P[..., 2] - .034), .008)
        sl = lambda P: smin(outline(P, .000, .048, .006, .014), outline(P, .040, .060, -.001, .009), .010); foxing = lambda P: smax(outline(P, .020, .030, .0085, .004), -1e9 + 0 * P[..., 0], .001); cap = lambda P: smax(up(P) - .0050, np.maximum(P[..., 1] + .238, P[..., 2] - .100), .008); tab = lambda P: smax(up(P) - .0050, np.maximum(-(P[..., 1] - .066), P[..., 2] - .165), .008); wave = lambda P: smax(up(P) - .0046, np.maximum(abs(P[..., 2] - .098 - .034 * np.sin((P[..., 1] + .06) * 15)) - .0125 * np.clip(1.25 - abs(P[..., 1] + .055) / .11, .1, 1), abs(P[..., 1] + .055) - .105), .005); tongue = lambda P: smax(ellipsoid(P, (0, -.055, .185), (.044, .030, .060)), -(P[..., 2] - .12), .01)
        lo, hi = (-.13, -.35, -.01), (.13, .17, .26); parts = [("upper", up, U, .0066), ("sole", sl, So, .0066), ("fox", foxing, A_, .0050), ("cap", cap, So, .0060), ("tab", tab, A_, .0060), ("wave", wave, So, .0052), ("tongue", tongue, A_, .0060)]; built = [(n, *shell(f, lo, hi, st, .6), m) for n, f, m, st in parts]; g = built[0]; F = Face(np_mesh("tmp", g[1], g[2], None)); vis = F.o; top = lambda x, y: np.array((F.t.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1)))[0] or Vector((x, y, .16)))[:]) + np.array([0, 0, .006]); bpy.data.objects.remove(vis); ropes = []
        for i in range(5): y = -.075 - .024 * i; hw = .040 + .002 * i; ropes.append((np.array([top(-hw, y), top(-hw * .5, y - .004) + [0, 0, .003], top(0, y - .006) + [0, 0, .004], top(hw * .5, y - .004) + [0, 0, .003], top(hw, y)]), .0074))
        for s in (-1, 1): ropes.append((np.array([top(0, -.062) + [0, 0, .006], top(s * .028, -.054) + [0, 0, .018], top(s * .054, -.072) + [0, 0, .012], top(s * .030, -.080) + [0, 0, .011], top(0, -.064) + [0, 0, .009]]), .0062))
        for s, sd in (("L", 1), ("R", -1)):
            at = np.array([sd * .047, .006, 0]); q = np.array([sd, 1, 1]) * size; bn = rf"Foot\.{s}|Toes\.{s}"; save = self.seg; self.seg = {b: (np.array(self.R.data.bones[b].head_local), np.array(self.R.data.bones[b].tail_local)) for b in save if re.fullmatch("DEF-(" + bn + ")", b)}
            for n, v, t, m in built: self.attach(n + s, v * q + at, t[:, ::-1] if sd < 0 else t, m, bn, 3, 6, True)
            for C, r in ropes: C = PchipInterpolator(np.linspace(0, 1, len(C)), C)(np.linspace(0, 1, 22)); self.rope("lace" + s, C * q + at, r * size, Lc, bn) if False else self._rope_rest("lace" + s, C * q + at, r * size, Lc, bn)
            self.seg = save
    def _rope_rest(self, name, C, r, m, bones, k=8):
        T = unit(np.gradient(C, axis=0)); x = unit(np.cross(T, [0, 0, 1.0]) + 1e-6); y = np.cross(T, x); h = np.linspace(0, 2 * np.pi, k, endpoint=False); P = C[:, None] + r * (np.cos(h)[None, :, None] * x[:, None] + np.sin(h)[None, :, None] * y[:, None]); return self.attach(name, P.reshape(-1, 3), grid_faces(len(C), k, True), m, bones, 3, 1, True)
    # ---- hair
    def scalp(self, rng, n, keep=None, extra=0.0):
        """Random roots on the part of the head that grows hair, with outward normals (head at rest)."""
        if not hasattr(self, "sc"):
            h = self.geo["head"]; me = h.data; me.calc_loop_triangles(); ids = [i for i, m in enumerate(me.materials) if m and "head_hair" in m.name]; V = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles if me.polygons[t.polygon_index].material_index in ids]); sk = cKDTree(V[np.unique(T)]); al = np.array([t.vertices[:] for t in me.loop_triangles]); q = V[al].mean(1); near = (sk.query(q)[0] < extra) & (q[:, 2] > V[T.ravel()][:, 2].min() + .10) & (q[:, 1] < 0); T = np.vstack([T, al[near]]) if extra else T; c = V[T.ravel()].mean(0); a, b, d = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; N = np.cross(b - a, d - a); ar = np.linalg.norm(N, axis=1); N = N / ar[:, None]; Nv = np.zeros_like(V); np.add.at(Nv, T.ravel(), np.repeat(N * ar[:, None], 3, 0)); self.sc = (V, T, unit(Nv), ar / ar.sum(), c)
        V, T, Nv, pr, c = self.sc; m = n * 3; i = rng.choice(len(T), m, p=pr); u, v = rng.random(m), rng.random(m); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; w = np.stack([1 - u - v, u, v], -1); P = (V[T[i]] * w[..., None]).sum(1); N = unit((Nv[T[i]] * w[..., None]).sum(1)); k = keep(P) if keep else np.ones(m, bool); return P[k][:n], N[k][:n], c
    def hair(self): ...
    def outfit(self): ...
    def extra(self, p, t, am, two):
        if self.M0 is None: b = self.B["DEF-Head"]; self.headO.matrix_world = self.R.matrix_world @ b.matrix @ b.bone.matrix_local.inverted()
    M0 = 0
