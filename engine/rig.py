"""The performance rig. Every persona answers to the same controls, so any persona can play any script.

Controls (all plain numbers):
  open wide smile        mouth: 0-1 open, .6 (oo) to 1.15 (ee), -1 to 1 smile
  blink squint wideEye look brow browTilt        eyes and brows; look is (-1..1, -1..1); browTilt + is worried, - is stern
  yaw tilt nod           head, degrees
  lean twist sway        torso, degrees and units
  hop squash             whole body
  handL handR            where each hand reaches from its shoulder, in arm lengths: (out, up, forward). L is screen left.
  gripL gripR            open, point or fist
"""
from base import *

DEF = dict(open=0, wide=1, smile=.5, blink=0, squint=0, wideEye=0, look=(0, 0), brow=0, browTilt=0, yaw=0, tilt=0, nod=0, lean=0, twist=0, sway=0, hop=0, squash=0,
           handL=(.2, -.95, .06), handR=(.2, -.95, .06), gripL="open", gripR="open")

MOODS = {
    "neutral":   dict(),
    "happy":     dict(smile=.95, squint=.5, brow=.35, handL=(.5, -.42, .5), handR=(.5, -.42, .5)),
    "wave":      dict(smile=1, squint=.3, brow=.5, tilt=5, handL=(.55, .72, .2), handR=(.22, -.9, .1)),
    "curious":   dict(smile=.2, tilt=11, brow=.6, browTilt=3, wideEye=.3, look=(-.4, .25), handL=(.3, -.75, .35), lean=5),
    "surprised": dict(smile=.1, wideEye=1, brow=1.2, lean=-5, squash=.03, handL=(.62, -.22, .55), handR=(.62, -.22, .55)),
    "thinking":  dict(smile=-.1, tilt=-8, nod=-5, look=(.7, .9), brow=.3, browTilt=-3, handL=(-.42, .10, .62), gripL="fist", handR=(-.55, -.55, .45)),
    "explain":   dict(smile=.35, brow=.4, yaw=-8, handL=(.72, -.12, .5), handR=(.35, -.55, .5)),
    "present":   dict(smile=.6, brow=.4, handL=(.95, .06, .25), handR=(.3, -.7, .4)),
    "proud":     dict(smile=.9, squint=.35, nod=-4, lean=-4, handL=(.18, -.62, .02), handR=(.18, -.62, .02), gripL="fist", gripR="fist"),
    "worried":   dict(smile=-.6, brow=.5, browTilt=12, lean=4, handL=(-.2, -.35, .7), handR=(-.2, -.35, .7)),
    "cheer":     dict(smile=1, open=.5, squint=.45, brow=.8, handL=(.45, .88, .1), handR=(.45, .88, .1), gripL="fist", gripR="fist"),
}


class Hand:
    """Palm, thumb and fingers in three grips: open, point and fist."""
    def __init__(self, parent, m, s=1.0, fingers=4, side=1):
        self.e = empty("hand", (0, 0, 0), parent); self.e.rotation_mode = "QUATERNION"; self.sets = {}; k = s
        ball("palm", (0, 0, -.055 * k), (.042 * k, .078 * k, .085 * k), m, self.e, 24)
        ys = [(i / (fingers - 1) - .5) * .115 * k for i in range(fingers)]; ln = [.95, 1.08, 1.02, .82][:fingers]
        def fing(y, l, curl): return tube("f", [(0, y * .85, -.10 * k), (-side * .012 * k * curl, y * 1.05, -(.10 + .055 * l) * k), (-side * .05 * k * curl, y * 1.12, -(.10 + .10 * l * (1 - .55 * curl)) * k)], .0215 * k, m, self.e, [1.05, 1, .82])
        fist = lambda ys_: [ball("k", (-side * .012 * k, y * .9, -.125 * k), (.034 * k, .021 * k, .036 * k), m, self.e, 16) for y in ys_]
        thumb = lambda c: tube("th", [(0, -.055 * k, -.035 * k), (-side * .02 * k, -.098 * k, -.07 * k), (-side * (.03 + .03 * c) * k, (-.112 + .05 * c) * k, -.112 * k)], .024 * k, m, self.e, [1.1, 1, .85])
        self.sets["open"] = [fing(y, l, .35) for y, l in zip(ys, ln)] + [thumb(0)]
        self.sets["point"] = [fing(ys[0], 1.25, 0)] + fist(ys[1:]) + [thumb(1)]; self.sets["fist"] = fist(ys) + [thumb(1)]
    def set(self, at, d, grip):
        z = -Vector(d).normalized(); y = Vector((0, 1, .35)); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed(); self.e.location = at; self.e.rotation_quaternion = M.to_quaternion()
        if not hasattr(self, "holders"):
            self.holders = {}
            for g, os in self.sets.items():
                h = empty("grip", (0, 0, 0), self.e); self.holders[g] = h
                for o in os: o.parent = h
        for g, h in self.holders.items(): h.scale = (1, 1, 1) if g == grip else (1e-4,) * 3      # shrunk, never hidden: the renderer loses the size of parts it unhides


class Persona:
    """Base for every character. A model fills in the parts; this class makes them act."""
    travel = "walk"; hipZ, hipX, thigh, shin, ankle = 1.0, .15, .5, .5, .07; shoulder = (.36, 0, .78); arm1, arm2 = .40, .38; stride = .62; neck = (0, 0, .95); eyeSpan = 1.0; lagTail = None
    def __init__(self):
        self.root = empty(type(self).__name__); self.pelvis = empty("pelvis", (0, 0, self.hipZ), self.root); self.chest = empty("chest", (0, 0, 0), self.pelvis); self.head = empty("head", self.neck, self.chest)
        self.eyes, self.brows, self.arms, self.legs, self.hands, self.feet = [], [], [], [], [], []; self.mouth = None; self.pos = Vector((0, 0, 0)); self.heading = 0; self.scale = 1; self.build(); self.objs = self._all()
    def _all(self):
        out, todo = [], [self.root]
        while todo: o = todo.pop(); out.append(o); todo += list(o.children)
        return out
    def build(self): raise NotImplementedError

    # ---- parts most personas share
    def add_arms(self, m, r=.085, radii=(1.15, 1, .82), hand=None, hs=1.0, fingers=4, cuff=None):
        for s in (-1, 1):
            ball("shoulder", (s * self.shoulder[0], self.shoulder[1], self.shoulder[2]), r * radii[0] * 1.02, m, self.chest, 28)
            self.arms.append(Limb("arm", 4, r, m, self.chest, [radii[0], (radii[0] + radii[1]) / 2, radii[1], radii[2]]))
            self.hands.append(Hand(self.chest, hand, hs, fingers, s)); 
            if cuff: ring("cuff", (0, 0, -.004), r * radii[2] * .92, r * .30, cuff, self.hands[-1].e, (0, 0, 0), 28, 8)
    def add_legs(self, m, r=.10, radii=(1.2, 1, .85), foot=None):
        for s in (-1, 1): self.legs.append(Limb("leg", 4, r, m, self.root, [radii[0], (radii[0] + radii[1]) / 2, radii[1], radii[2]])); f = empty("foot", (s * self.hipX, 0, 0), self.root); foot(f, s); self.feet.append(f)
    def add_brows(self, face, x, z, w, r, m, arch=.03, out=.012):
        for s in (-1, 1):
            p, n = face.at(s * x, z, out); b = empty("brow", p, self.head); pts = []
            for u in (-1, -.35, .35, 1): q, _ = face.at(s * x + u * w, z + arch * (1 - u * u), out); pts.append(q - p)
            tube("b", pts, r, m, b, [.5, 1, 1, .5]); self.brows.append((b, p.copy(), s))

    # ---- acting
    def place(self, pos, heading, scale):
        self.pos = Vector(pos); self.heading = heading; self.scale = scale; self.root.location = self.pos; self.root.rotation_euler = (0, 0, rad(heading)); self.root.scale = (scale,) * 3
    def to_local(self, w): return Matrix.Rotation(-rad(self.heading), 3, "Z") @ ((Vector(w) - self.pos) / self.scale)
    def aim(self, target, side):
        """The hand vector that points at a place in the world."""
        s = -1 if side == "L" else 1; d = self.to_local(target) - Vector((s * self.shoulder[0], self.shoulder[1], self.hipZ + self.shoulder[2])); d = d.normalized() * .97; return (s * d.x, d.z, -d.y)
    def pose(self, p, gait=None, t=0.0):
        """gait: (phase 0-1, amount 0-1, lift). Phase comes from distance travelled, so planted feet do not slide."""
        ph, am, lift = gait or (0, 0, 0); two = 2 * pi * ph; bob = am * (.024 * cos(2 * two) - .055); s = 1 + p["squash"] + .006 * sin(t * 2.1); q = 1 / math.sqrt(s); air = p["hop"] + lift
        self.pelvis.location = (p["sway"] + am * .022 * sin(two), 0, self.hipZ * (1 + .35 * p["squash"]) + bob + air); self.pelvis.scale = (q, q, s)
        self.pelvis.rotation_euler = (rad(p["lean"] + 4 * am), rad(1.6 * sin(t * .9) + am * 2.5 * sin(two)), rad(p["twist"] + am * 7 * cos(two)))
        self.head.rotation_euler = (rad(p["nod"] - 3 * am), rad(p["tilt"]), rad(p["yaw"] - p["twist"] - am * 6 * cos(two)))
        self.legs_at(ph, am, bob + air, p); hands = []
        for i, (sd, h, g) in enumerate(((-1, p["handL"], p["gripL"]), (1, p["handR"], p["gripR"]))):
            sw = am * .42 * cos(two + (pi if sd > 0 else 0)); L = self.arm1 + self.arm2; hands.append((sd, (h[0], h[1] + abs(sw) * .12, h[2] + sw), g, L))
        for i, (sd, h, g, L) in enumerate(hands): self.arm_at(i, sd, Vector((sd * h[0], -h[2], h[1])) * L, g)
        for e in self.eyes: e.set(p["look"], p["blink"], p["squint"], p["wideEye"])
        for b, at, sd in self.brows: b.location = at + Vector((0, 0, .055 * p["brow"] - .02 * p["squint"])) * self.eyeSpan; b.rotation_euler = (0, rad(sd * p["browTilt"]), 0)
        self.mouth_at(p); self.extra(p, t, am, two)
    def mouth_at(self, p):
        if self.mouth: self.mouth.set(p["open"], p["wide"], p["smile"])
    def arm_at(self, i, sd, reach, grip):
        a = Vector((sd * self.shoulder[0], self.shoulder[1], self.shoulder[2])); j, e = ik(a, a + reach, self.arm1, self.arm2, (sd * .55, .75, -.55))
        self.arms[i].set(a, a.lerp(j, .55) + Vector((sd * .01, 0, .012)), j, e); self.hands[i].set(e, (e - j), grip)
    def legs_at(self, ph, am, up, p):
        reach = self.stride
        for i, sd in enumerate((-1, 1)):
            k = (ph + (.5 if sd > 0 else 0)) % 1; pitch = 0
            if k < .6: fwd, z = reach * (.5 - k / .6), 0; pitch = -14 * smooth(1 - k / .1) + 26 * smooth((k - .46) / .14)
            else: u = (k - .6) / .4; fwd, z = reach * (-.5 + smooth(u)), .16 * sin(pi * u); pitch = 26 * (1 - smooth(u * 1.6)) - 14 * smooth((u - .6) / .4)
            f = Vector((sd * self.hipX * (1 + .12 * (1 - am)), -fwd * am, z * am + max(0, up if am < .5 or up > .05 else 0))); air = clamp(up * 5)
            hip = Vector((sd * self.hipX, 0, self.pelvis.location.z - .02)); ank = f + Vector((0, .02 + .10 * am * smooth(pitch / 26), self.ankle + .06 * am * max(0, pitch) / 26)); j, e = ik(hip, ank, self.thigh, self.shin, (sd * .12, -1, 0))
            self.legs[i].set(hip, hip.lerp(j, .55), j, e); self.feet[i].location = (e.x, e.y - .02, e.z - self.ankle); self.feet[i].rotation_euler = (rad(pitch * am + 24 * air), 0, rad(sd * 11 * (1 - am)))
    def extra(self, p, t, am, two): pass
    def eye_height(self): return self.pos.z + (self.hipZ + self.neck[2] + .42) * self.scale
