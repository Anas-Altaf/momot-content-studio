"""Film actors: performers built on a professional animation rig, driven by the same controls as every other persona.

The rig is Ellie from Sprite Fright, (CC-BY) Blender Foundation, studio.blender.org. Credit is required wherever the result is published.
A cast member subclasses Actor and changes hair, colours and clothes. See characters/milo/film.py."""
import pathlib, re
import numpy as np
import assets
from rig import *
from sculpt import *

URL = "https://studio.blender.org/download-source/files/01/01a02cb0fed8e700b38bdaf7b4ef75df/01a02cb0fed8e700b38bdaf7b4ef75df.blend"
S = 2.083                                                            # the rig is in metres; one scene unit is 48 cm
def V3(x): return Vector(x)

class Actor(Persona):
    travel = "walk"; hipZ, neck = 1.34, (0, 0, .76); shoulder = (.21, 0, .57); arm1, arm2 = .325, .331; stride = .62; eyeSpan = 1
    wide_shoulders = 0.0; head_scale = 1.0; HIDE = "earring|handkerchief|pin|fannypack|watch|jacket|trousers|boots|scrunchy|face_line"; hands = []
    def __init__(self):
        self.pos, self.heading, self.scale = Vector((0, 0, 0)), 0, 1; f = assets.CACHE / "actors/ellie.blend"
        if not f.exists(): assets._get(URL, f)
        with bpy.data.libraries.load(str(f), link=False) as (a, b): b.collections = [c for c in a.collections if c == "CH-ellie"]; b.actions = list(a.actions)
        for c in b.collections: bpy.context.scene.collection.children.link(c)
        self.R = R = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.startswith("RIG-Ellie")); self.B = R.pose.bones
        for o in bpy.data.objects:
            if o.name.startswith(("GEO", "LTC", "CUR")) and o.parent is None: o.parent = R
        self.geo = {o.name.replace("GEO-ellie_", ""): o for o in bpy.data.objects if o.name.startswith("GEO-ellie_")}; self.strip()
        for o in bpy.data.objects:
            if o.name.startswith("WGT") or (o.type == "LIGHT" and o.users_collection and "light" in o.users_collection[0].name.lower()): o.hide_render = True
        self.prop("Properties_Character_Ellie", "Particle Hair", 0); self.prop("PRP-Head", "parents_MSTR-TGT-Eyes", 4); [self.prop(f"PRP-UpperArm.{s}", f"ik_{n}_arm", 0.0) for s, n in (("L", "left"), ("R", "right"))]; self.library(); self.rest3 = {b.name: b.bone.matrix_local.to_3x3() for b in self.B}; self.restm = {b.name: b.bone.matrix_local.copy() for b in self.B}; self.face0(); self.build(); self.objs = [R] + list(self.geo.values())
    def strip(self):
        """Remove the parts of the original costume this actor does not wear."""
        gone = [k for k in self.geo if re.search(self.HIDE, k)]
        for k in gone: bpy.data.objects.remove(self.geo.pop(k), do_unlink=True)
    def prop(self, bone, key, val): self.B[bone][key] = val; self.R.update_tag()
    # ---- stored poses
    def library(self):
        """Read the rig's own poses into plain numbers so they can be blended."""
        self.lib = {}
        for a in bpy.data.actions:
            if not re.match(r"(eyemask|face|hand|mouth|Mouth)", a.name): continue
            d = {}
            for l in a.layers:
                for st in l.strips:
                    for cb in st.channelbags:
                        for f in cb.fcurves:
                            m = re.match(r'pose\.bones\["([^"]+)"\]\.(location|rotation_euler|rotation_quaternion|scale)$', f.data_path)
                            if not m or m[1] not in self.B or m[2] == "rotation_quaternion": continue
                            d.setdefault((m[1], m[2]), [None] * 3)[f.array_index] = f.evaluate(f.range()[0])
            self.lib[a.name.split(".0")[0].lower()] = {k: np.array([x if x is not None else (1.0 if k[1] == "scale" else 0.0) for x in v]) for k, v in d.items()}
    def face0(self):
        L = self.lib; base = L["face_default"]; eye = {k for k in L["eyemask_closed"]}; mouth = {k for k in L["mouth_smileclosed2"]} | {k for k in L["mouth_aa"]}; only = lambda d, ks: {k: v for k, v in d.items() if k in ks}
        self.base = dict(base); self.E = {n: L["eyemask_" + n] for n in ("content", "relaxed", "concerned", "closed", "angry", "squint")}; self.E["awe"] = only(L["face_awe"], eye); self.M = {n: L[n] for n in ("mouth_aa", "mouth_ee", "mouth_eh", "mouth_oo", "mouth_uu", "mouth_smileclosed2", "mouth_smileopen", "mouth_squeeze")}
        ident = lambda k: np.ones(3) if k[1] == "scale" else np.zeros(3); keys = sorted(set(base) | {k for d in (*self.E.values(), *self.M.values()) for k in d}); self.keys = [k for k in keys if k[0] != "PRP-Head"]; self.b0 = np.array([base.get(k, ident(k)) for k in self.keys]); D = lambda d: np.array([(d[k] - b) if k in d else np.zeros(3) for k, b in zip(self.keys, self.b0)]); self.Ed = {n: D(d) for n, d in self.E.items()}; self.Md = {n: D(d) for n, d in self.M.items()}; self.last = np.full_like(self.b0, 9e9)
        F = {}
        for g, src in dict(relax="hand_relax", open="hand_spread", fist="hand_fist").items(): F[g] = {k: v for k, v in L[src].items() if k[0].endswith(".L")}
        F["open"] = {k: .55 * F["open"].get(k, ident(k)) + .45 * F["relax"].get(k, ident(k)) for k in set(F["open"]) | set(F["relax"])}; F["point"] = {k: (F["open"].get(k, ident(k)) if "Index" in k[0] else v) for k, v in F["fist"].items()}; F["hold"] = {k: .5 * F["fist"].get(k, ident(k)) + .5 * F["relax"].get(k, ident(k)) for k in set(F["fist"]) | set(F["relax"])}; self.F = F; self.fkeys = sorted({k for d in F.values() for k in d}); self.Fa = {g: np.array([d.get(k, ident(k)) for k in self.fkeys]) for g, d in F.items()}; self.grip = {"L": self.Fa["relax"].copy(), "R": self.Fa["relax"].copy()}
    def build(self): ...
    # ---- where they stand
    def place(self, pos, heading, scale): self.pos = Vector(pos); self.heading = heading; self.scale = scale; self.R.location = self.pos; self.R.rotation_euler = (0, 0, rad(heading)); self.R.scale = (S * scale,) * 3
    def to_local(self, w): return Matrix.Rotation(-rad(self.heading), 3, "Z") @ ((Vector(w) - self.pos) / self.scale)
    def eye_height(self): return self.pos.z + 2.38 * self.scale
    # ---- acting
    def rot(self, bone, Q):
        """Turn a bone by Q, given in the rig's own axes at rest."""
        r = self.rest3[bone]; b = self.B[bone]; b.rotation_mode = "QUATERNION"; b.rotation_quaternion = (r.inverted() @ Q @ r).to_quaternion()
    def move(self, bone, d, Q=None): r = self.rest3[bone]; self.B[bone].location = r.inverted() @ Vector(d); self.rot(bone, Q) if Q else None
    def face(self, p):
        o, w, s = p["open"], p["wide"], p["smile"]; rnd = clamp((1 - w) / .42); br, bt = p["brow"], p["browTilt"]; e = {"content": .55 * max(s, 0) + .5 * p["squint"], "awe": .55 * clamp(br, 0, 1.3) + .5 * p["wideEye"], "concerned": clamp(bt / 12, 0, 1.2), "angry": clamp(-bt / 14, 0, 1), "relaxed": 0}; tot = sum(e.values()); e = {k: v / max(1, tot) for k, v in e.items()}; X = self.b0 + sum(self.Ed[k] * v for k, v in e.items() if v); b = clamp(p["blink"])
        X = X + (self.b0 + self.Ed["closed"] - X) * b * (abs(self.Ed["closed"]).sum(1, keepdims=True) > 1e-6)
        m = {"mouth_aa": o * (1 - rnd) * .85, "mouth_oo": rnd * (.35 + .5 * o), "mouth_ee": clamp((w - 1.02) / .06) * .5 * clamp(o * 3), "mouth_smileopen": max(0, s - .55) * 1.2 * clamp((o - .25) * 2) * (1 - rnd), "mouth_smileclosed2": 1.35 * s * (1 - .45 * clamp(o * 1.6)) * (1 - .6 * rnd) if s >= 0 else s * .8}; X = X + sum(self.Md[k] * v for k, v in m.items() if v); ch = np.where(np.abs(X - self.last).max(1) > 1e-5)[0]
        for i in ch: setattr(self.B[self.keys[i][0]], self.keys[i][1], X[i].tolist())
        self.last = X
        lx, ly = p["look"]; k_ = max(1, math.hypot(lx / .52, ly / .30)); lx, ly = lx / k_, ly / k_; self.move("MSTR-TGT-Eyes", (.34 * lx, 0, .26 * ly)); [self.move(f"TGT-Eye.{sd}", (k * self.gaze_out, 0, 0)) for sd, k in (("L", 1), ("R", -1))]
    gaze_out = .060
    def arms(self, p, am, two):
        for i, (n, sd, h, g) in enumerate((("R", -1, p["handL"], p["gripL"]), ("L", 1, p["handR"], p["gripR"]))):             # screen left is the actor's right
            h = (h[0] + max(0, h[1] - .5) * .25, h[1] if h[1] < .5 else .5 + (h[1] - .5) * .35, h[2] + max(0, h[1] - .5) * .5)      # arms go up and a little forward, as real shoulders do
            sw = am * .42 * cos(two + (pi if sd > 0 else 0)); h = (h[0], h[1] + abs(sw) * .12, h[2] + sw); L = self.arm1 + self.arm2; reach = Vector((sd * h[0], -h[2], h[1])) * L; j, e = ik((0, 0, 0), reach, self.arm1, self.arm2, (sd * .75, .8, -.55)); u, f = j.normalized(), (e - j).normalized(); hinge = u.cross(f)
            if hinge.length < .03: hinge = u.cross(Vector((0, -1, .2)))
            hinge.normalize(); u0 = Vector((sd, 0, 0)); h0 = Vector((0, 0, -sd)); F = lambda a, b: Matrix((a, b, a.cross(b))).transposed(); fr0 = F(u0, h0).inverted(); Qu, Qf = F(u, hinge) @ fr0, F(f, hinge) @ fr0; self.rot(f"FK-UpperArm.{n}", Qu); self.rot(f"FK-Forearm.{n}", Qu.inverted() @ Qf); wr = p.get("wrist" + ("L" if sd < 0 else "R"), (0, 0)); lift = clamp(h[1] + .1, 0, 1) * .5; self.rot(f"FK-Wrist.{n}", Matrix.Rotation(rad(wr[0]) - 0 * lift, 3, "X") @ Matrix.Rotation(rad(wr[1]) * sd, 3, "Y"))
            g = "relax" if g == "open" and h[1] < -.45 else g; G = self.grip[n]; G += (self.Fa[g] - G) * (.45 if self.t1 is not None and 0 <= self.t - self.t1 < .2 else 1.0)
            for (b, ch), v in zip(self.fkeys, G):
                if n == "R": b = b[:-1] + "R"; v = v * np.array([-1, 1, 1]) if ch == "location" else (v * np.array([1, -1, -1]) if ch == "rotation_euler" else v)
                setattr(self.B[b], ch, v.tolist())
    t1 = None; stance = .085; toe = 14
    def feet(self, ph, am, up):
        for n, sd in (("R", -1), ("L", 1)):
            k = (ph + (.5 if sd > 0 else 0)) % 1; reach = self.stride / S
            if k < .6: fwd, z = reach * (.5 - k / .6), 0; pitch = -13 * smooth(1 - k / .1) + 28 * smooth((k - .44) / .16)
            else: q = (k - .6) / .4; fwd, z = reach * (-.5 + smooth(q)), .062 * sin(pi * q); pitch = 28 * (1 - smooth(q * 1.6)) - 13 * smooth((q - .6) / .4)
            st = self.stance * (1 - am) + .050 * am; lift = max(0, up); b = f"IK-MSTR-Foot.{n}"; h = self.restm[b].translation; self.move(b, (sd * st - h.x, -fwd * am, z * am + lift + .035 * am * max(0, pitch) / 28), Matrix.Rotation(rad(sd * self.toe * (1 - .7 * am)), 3, "Z") @ Matrix.Rotation(rad(pitch * am + 26 * clamp(lift * 12)), 3, "X"))
    def pose(self, p, gait=None, t=0.0):
        ph, am, lift = gait or (0, 0, 0); two = 2 * pi * ph; up = (p["hop"] + lift) / S; self.t = t; R = Matrix.Rotation; sq = p["squash"]
        self.move("MSTR-Spine_Torso", ((p["sway"] + am * .03 * sin(two)) / S, 0, up + self.drop + sq * .5 + am * (.012 * cos(2 * two) - .020)), R(rad(am * 7 * cos(two) + p["twist"] * .4), 3, "Z") @ R(rad(1.5 * sin(t * .9) + am * 3 * sin(two)), 3, "Y") @ R(rad(p["lean"] * .5 + 3 * am), 3, "X")); br = .7 * sin(t * 2.1)
        self.rot("FK-Belly", R(rad(p["twist"] * .3 - am * 5 * cos(two)), 3, "Z") @ R(rad(p["lean"] * .3), 3, "X")); self.rot("FK-Chest", R(rad(p["twist"] * .3 - am * 6 * cos(two)), 3, "Z") @ R(rad(p["lean"] * .3 - br), 3, "X")); sh = {"R": p["handL"][1], "L": p["handR"][1]}
        for n, sd in (("L", 1), ("R", -1)): self.rot(f"FK-Shoulder.{n}", R(rad(-sd * (16 * clamp(sh[n], 0, 1) - self.slope + br)), 3, "Y"))
        y, n_, ti = p["yaw"] - p["twist"] * .6 + am * 4 * cos(two), p["nod"], p["tilt"]; self.rot("FK-Neck", R(rad(y * .35), 3, "Z") @ R(rad(ti * .35), 3, "Y") @ R(rad(n_ * .4), 3, "X")); self.rot("FK-Head", R(rad(y * .65), 3, "Z") @ R(rad(ti * .65), 3, "Y") @ R(rad(n_ * .6 - 2 * am), 3, "X")); self.arms(p, am, two); self.feet(ph, am, up); self.face(p); self.t1 = t; self.R.update_tag(); bpy.context.view_layer.update(); self.extra(p, t, am, two); bpy.context.view_layer.update()
    drop = -.004; slope = 5
    def extra(self, p, t, am, two): ...
