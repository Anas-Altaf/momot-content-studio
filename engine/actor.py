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
        m = {"mouth_aa": o * (1 - rnd) * .85, "mouth_oo": rnd * (.35 + .5 * o), "mouth_ee": clamp((w - 1.02) / .06) * .5 * clamp(o * 3), "mouth_smileopen": max(0, s - .55) * 1.2 * clamp((o - .25) * 2) * (1 - rnd), "mouth_smileclosed2": 1.85 * s * (1 - .45 * clamp(o * 1.6)) * (1 - .6 * rnd) if s >= 0 else s * .8}; X = X + sum(self.Md[k] * v for k, v in m.items() if v); ch = np.where(np.abs(X - self.last).max(1) > 1e-5)[0]
        for i in ch: setattr(self.B[self.keys[i][0]], self.keys[i][1], X[i].tolist())
        self.last = X
        lx, ly = p["look"]; k_ = max(1, math.hypot(lx / .52, ly / .30)); lx, ly = lx / k_, ly / k_; self.move("MSTR-TGT-Eyes", (.34 * lx, 0, .26 * ly)); [self.move(f"TGT-Eye.{sd}", (k * self.gaze_out, 0, 0)) for sd, k in (("L", 1), ("R", -1))]
    gaze_out = .060
    def extra(self, p, t, am, two): ...
