"""The human cast: an expressive film face on a real body.

The face is Ellie's rig, the body is Snow's, both (CC-BY) Blender Foundation | studio.blender.org.
A cast member subclasses Person and sets proportions, colours, hair and clothes. See characters/milo/film.py."""
from actor import *
import body as BD
from body import Body, Rm, NAMES, IDX

_np = lambda M: np.array([r[:] for r in M])
class Person(Actor):
    who = "snow"; shape = {}; head_size = 1.0; head_up = 0.0; head_fwd = 0.0; skin = "EBAF96"; HIDE = Actor.HIDE + "|hair|scarf|shirt|sock"
    BODY = "body|hand|nail|arm|leg"
    def build(self):
        self.t = 0; self.bod = Body(self.who, **self.shape); J = self.bod.J; f = lambda a, b: float(np.linalg.norm(J[a] - J[b])); self.arm1, self.arm2 = f("armL", "foreL"), f("foreL", "handL"); self.leg1, self.leg2 = f("thighL", "shinL"), f("shinL", "footL")
        for k in [k for k in self.geo if re.search(self.BODY, k)]: bpy.data.objects.remove(self.geo.pop(k), do_unlink=True)
        self.shoulder = (J["armL"][0], J["armL"][1], J["armL"][2] - 0); self.hipZ = float(J["thighL"][2]) * S; self.neck = (0, 0, (float(J["neck"][2]) + .185 * self.head_size + self.head_up * .5) * S - self.hipZ - .40); self.rootO = empty("person"); self.layers = {}; self.neck0 = np.array(self.restm["FK-Neck"].translation); self.stand(); self.dress(); self.hair_up()
    def stand(self): self.grips()
    # ---- meshes that follow the body
    def add(self, name, v, faces, m, W, uv=None, mi=None, smooth=True, sub=1):
        """faces: (counts, indices) or an (n, k) array. Vertices are rewritten every frame."""
        if isinstance(faces, np.ndarray): cnt = np.full(len(faces), faces.shape[1]); idx = faces.ravel()
        else: cnt, idx = faces
        me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.loops.add(len(idx)); me.loops.foreach_set("vertex_index", np.asarray(idx, np.int32)); me.polygons.add(len(cnt)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(cnt)[:-1]].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(cnt), bool)); 
        if uv is not None: u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
        for q in (m if isinstance(m, list) else [m]): me.materials.append(q)
        if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
        me.update(calc_edges=True); me.validate(); o = link(bpy.data.objects.new(name, me)); o.parent = self.rootO; at = me.attributes.new("pref", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", v.astype(np.float32).ravel())
        if sub: q = o.modifiers.new("s", "SUBSURF"); q.levels = 0; q.render_levels = sub
        self.layers[name] = (o, np.asarray(v, float), np.asarray(W, float)); return o
    def part(self, k, m, keep=None, name=None, **kw):
        """A part of the source body, optionally only the faces whose vertices pass keep(v, W)."""
        v, cnt, idx, mi, uv, W = self.bod.parts[k]
        if keep is not None:
            ok = keep(v, W); st = np.r_[0, np.cumsum(cnt)[:-1]]; fk = np.logical_and.reduceat(ok[idx], st); lk = np.repeat(fk, cnt); used = np.unique(idx[lk]); re_ = np.zeros(len(v), int); re_[used] = np.arange(len(used)); v, W, idx, uv, cnt, mi = v[used], W[used], re_[idx[lk]], uv[lk], cnt[fk], mi[fk]
        return self.add(name or k, v, (cnt, idx), m, W, uv, mi, **kw)
    # ---- pose
    def place(self, pos, heading, scale):
        self.pos = Vector(pos); self.heading = heading; self.scale = scale; self.rootO.location = self.pos; self.rootO.rotation_euler = (0, 0, rad(heading)); self.rootO.scale = (S * scale,) * 3
    def eye_height(self): return self.pos.z + (float(self.bod.J["neck"][2]) + .185 * self.head_size + self.head_up * .5) * S * self.scale
    def aim(self, target, side):
        s = -1 if side == "L" else 1; a = self.bod.J["armL"]; d = np.array(self.to_local(target)) / S - np.array([s * a[0], a[1], a[2]]); L = np.linalg.norm(d); d = d * min(.97 / L, 1 / (self.arm1 + self.arm2)); return (s * d[0], d[2], -d[1])
    def grips(self):
        """Finger bends in degrees: (knuckle, middle, tip) for index, middle, ring, little finger, then the thumb."""
        self.G = {"relax": ([(14, 22, 12), (20, 28, 15), (26, 32, 18), (30, 34, 20)], (12, 14, 14), 3), "open": ([(4, 8, 5), (6, 10, 6), (8, 12, 7), (11, 15, 9)], (0, 4, 6), 7), "point": ([(2, 4, 2), (72, 88, 45), (76, 88, 45), (78, 86, 45)], (34, 30, 38), 0), "fist": ([(74, 92, 48), (78, 92, 48), (80, 90, 48), (80, 88, 46)], (62, 34, 50), 0), "hold": ([(34, 42, 22), (38, 44, 24), (42, 46, 25), (46, 48, 26)], (24, 22, 22), 2)}
        self.gr = {s: self.gvec("relax") for s in "LR"}
    def gvec(self, g): f, th, sp = self.G[g]; return np.array([x for q in f for x in q] + list(th) + [sp], float)
    def fingers(self, Q, s, g, up):
        sd = BD.SIDES[s]; g = "relax" if g == "open" and up < -.45 else g; k = .4 if self.t1 is not None and 0 <= self.t - self.t1 < .2 else 1.0; self.gr[s] = self.gr[s] + (self.gvec(g) - self.gr[s]) * k; a = self.gr[s]
        for i, f in enumerate(BD.FING[:4]):
            for j in range(3): Q[f"{f}{j+1}{s}"] = Rm((0, 1, 0), sd * a[i * 3 + j]) if j else Rm((0, 0, 1), sd * a[15] * (-1.2, -.2, .7, 1.7)[i] ) @ Rm((0, 1, 0), sd * a[0 + i * 3])
        ax = np.array([.55 * sd, .55, -.62]) * [1, 1, 1]; Q[f"Thumb1{s}"] = Rm((0, sd * .35, 1), sd * a[12] * .8) @ Rm((1, 0, 0), a[12] * .55); Q[f"Thumb2{s}"] = Rm((.25, sd * .55, sd * .8), a[13]); Q[f"Thumb3{s}"] = Rm((.25, sd * .55, sd * .8), a[14])
    def joints(self, p, gait, t):
        ph, am, lift = gait or (0, 0, 0); two = 2 * pi * ph; up = (p["hop"] + lift) / S; J = self.bod.J; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); Q = {}; br = .8 * sin(t * 2.1); sq = p["squash"]; w = 1 - am
        sway = (p["sway"] + .10 * w * self.lean_on * sin(t * .45 + .6)) / S + am * .012 * sin(two); drop = -sq * .5 * 0 - abs(sq) * .5 - am * .018 + am * .010 * cos(2 * two) - .006
        root = np.array([sway, 0, up + drop]); Q["pelvis"] = Rm(Z, am * 7 * cos(two) + p["twist"] * .3) @ Rm(Y, am * 4 * sin(two) + w * 2.2 * self.lean_on * sin(t * .45 + .6)) @ Rm(X, p["lean"] * .35 + 2 * am)
        Q["belly"] = Rm(Z, p["twist"] * .25 - am * 5 * cos(two)) @ Rm(Y, -w * 1.6 * self.lean_on * sin(t * .45 + .6) - am * 2 * sin(two)) @ Rm(X, p["lean"] * .25 + 1.5); Q["chest"] = Rm(Z, p["twist"] * .25 - am * 5 * cos(two)) @ Rm(Y, -am * 2 * sin(two)) @ Rm(X, p["lean"] * .2 - br * .5); Q["upper"] = Rm(Z, p["twist"] * .2) @ Rm(X, p["lean"] * .2 - br * .5)
        G, P = self.bod.solve(Q, root); C = G[IDX["upper"]]
        for s, sd, h, g in (("R", -1, p["handL"], p["gripL"]), ("L", 1, p["handR"], p["gripR"])):
            h = (h[0] + max(0, h[1] - .5) * .25, h[1] if h[1] < .5 else .5 + (h[1] - .5) * .5, h[2] + max(0, h[1] - .5) * .45); cross = clamp((-.05 - h[0]) / .25); h = (h[0] + cross * .10, h[1], h[2] + cross * max(0, .74 - h[2])) if h[1] < 0 and p.get("_hold", 0) < .5 else h          # an arm crossing the body goes round it, not through
            sw = am * .40 * cos(two + (pi if sd > 0 else 0)); h = (h[0], h[1] + abs(sw) * .10, h[2] + sw)
            raise_ = clamp((h[1] + .55) / 1.3); Qc = Rm(Y, -sd * (20 * raise_ ** 1.5 - self.slope + br * .6)) @ Rm(Z, -sd * (10 * clamp(h[2] - .2) + 26 * clamp((.30 - h[0]) / .7) * clamp(h[2] / .4))); Q["clav" + s] = Qc; Gc = C @ Qc; ps = P[IDX["clav" + s]] + Gc @ (self.bod.rest[IDX["arm" + s]] - self.bod.rest[IDX["clav" + s]])
            L = self.arm1 + self.arm2; tgt = self.bod.rest[IDX["arm" + s]] + root * [1, 1, 1] + np.array([sd * h[0], -h[2], h[1]]) * L; reach = Vector(Gc.T @ (tgt - ps)); m = reach.length; reach = reach * (min(m, L * .992) / max(m, 1e-6)); pole = Vector(Gc.T @ np.array([sd * .42, .95, -.55])); j, e = ik((0, 0, 0), reach, self.arm1, self.arm2, pole)
            u, f = j.normalized(), (e - j).normalized(); hinge = u.cross(f); flat = Vector((0, -.6, 1.0)) * 0 + Vector(u).cross(Vector((0, -1, .15))); q = clamp(hinge.length / .12); hinge = (hinge.normalized() if hinge.length > 1e-4 else flat.normalized()) * q + flat.normalized() * (1 - q) * (1 if hinge.dot(flat) >= 0 else -1); hinge = (hinge - u * hinge.dot(u)).normalized(); hf = (hinge - f * hinge.dot(f)).normalized()
            F = lambda a, b: np.array([a[:], b[:], a.cross(b)[:]]).T; f0 = F(Vector((sd, 0, 0)), Vector((0, 0, -sd))).T; Qu, Qf = F(u, hinge) @ f0, F(f, hf) @ f0; tw = self.palm(s, h) ; X_ = (1, 0, 0)
            Q["arm" + s] = Qu @ Rm(X_, 0); Q["arm2" + s] = np.eye(3); Q["fore" + s] = Qu.T @ Qf @ Rm(X_, tw * .25); Q["fore2" + s] = Rm(X_, tw * .5); wr = p.get("wrist" + ("L" if sd < 0 else "R"), (0, 0)); Q["hand" + s] = Rm(X_, tw * .25) @ Rm(Y, sd * (wr[0] + 6)) @ Rm(Z, wr[1]); self.fingers(Q, s, g, h[1])
        self.legs(Q, G, P, ph, am, up); y, n_, ti = p["yaw"] - p["twist"] * .7 + am * 4 * cos(two), p["nod"], p["tilt"]; Q["neck"] = Rm(Z, y * .3) @ Rm(Y, ti * .3) @ Rm(X, n_ * .35 - p["lean"] * .25); self.hd = (y * .7, n_ * .65 - 2 * am - p["lean"] * .15, ti * .7); return self.bod.solve(Q, root)
    def bod_ix(self, n): return IDX[n]
    lean_on = 1.0; slope = 4; stance = .012; toe = 13
    def palm(self, s, h):
        """Turns the forearm so palms face the body at rest, and forward or up in gestures. Degrees."""
        ges = smooth((h[1] + .80) / .35); return self.turn_ * ges - 12 * (1 - ges)
    turn_ = -75
    def legs(self, Q, G, P, ph, am, up):
        J = self.bod.J; Gp = G[0]
        for s, sd in BD.SIDES.items():
            k = (ph + (.5 if sd > 0 else 0)) % 1; reach = self.stride / S
            if k < .6: fwd, z = reach * (.5 - k / .6), 0; pitch = -16 * smooth(1 - k / .1) + 32 * smooth((k - .42) / .18)
            else: q = (k - .6) / .4; fwd, z = reach * (-.5 + smooth(q)), .055 * sin(pi * q); pitch = 32 * (1 - smooth(q * 1.6)) - 16 * smooth((q - .6) / .4)
            A0 = J["foot" + s]; T0 = J["toe" + s]; st = self.stance * (1 - am) - .010 * am; turn = Rm((0, 0, 1), sd * self.toe * (1 - .75 * am)); air = 30 * clamp(up * 12); pit = pitch * am + air; Qf = turn @ Rm((1, 0, 0), pit); piv = T0 if pit > 0 and air < 1 else A0 * [1, 1, 0]; off = piv - A0; ank = A0 + np.array([sd * st, -fwd * am, z * am + max(0, up)]) + (off - Qf @ off if pit > 0 and air < 1 else 0)
            hip = P[IDX["thigh" + s]]; d = Gp.T @ (ank - hip); L = (self.leg1 + self.leg2) * .9985; m = np.linalg.norm(d); d = d * min(1, L / m); j, e = ik((0, 0, 0), Vector(d), self.leg1, self.leg2, (sd * .16, -1, 0)); a0 = J["shin" + s] - J["thigh" + s]; b0 = J["foot" + s] - J["shin" + s]
            def fr(a, o): a = a / np.linalg.norm(a); o = o - a * (o @ a); o = o / np.linalg.norm(o); return np.array([a, o, np.cross(a, o)]).T
            fwdv = np.array([sd * .16, -1, 0]); Qt = fr(np.array(j), fwdv) @ fr(a0, np.array([0, -1., 0])).T; Qs = fr(np.array(e - j), fwdv) @ fr(b0, np.array([0, -1., 0])).T; Q["thigh" + s] = Qt; Q["shin" + s] = Qt.T @ Qs; Gs = Gp @ Qs; Q["foot" + s] = Gs.T @ Qf; Q["toe" + s] = Rm((1, 0, 0), -max(0, pit) * .85 if air < 1 else 0)
    def pose(self, p, gait=None, t=0.0):
        self.t = t; G, P = self.joints(p, gait, t); self.GP = (G, P)
        for n, (o, v, W) in self.layers.items():
            q = self.bod.skin(v, W, G, P); o.data.vertices.foreach_set("co", q.astype(np.float32).ravel()); o.data.update()
        i = IDX["neck"]; h = self.head_size; M = np.eye(4); M[:3, :3] = G[i] * h; M[:3, 3] = P[i] + G[i] @ np.array([0, self.head_fwd, self.head_up]) - G[i] @ self.neck0 * h; self.R.parent = self.rootO; self.R.matrix_parent_inverse = Matrix(); self.R.matrix_basis = Matrix(M.tolist()); y, n_, ti = self.hd; R = Matrix.Rotation; self.rot("FK-Head", R(rad(y), 3, "Z") @ R(rad(ti), 3, "Y") @ R(rad(n_), 3, "X"))
        self.face(p); self.t1 = t; self.R.update_tag(); bpy.context.view_layer.update(); self.extra(p, t, (gait or (0, 0, 0))[1], 0); bpy.context.view_layer.update()
    def dress(self): ...
    def hair_up(self): ...
