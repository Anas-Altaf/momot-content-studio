"""Things that explain. Each prop has one progress value k (0 to 1): the sprout grows, the bars rise, the rocket leaves.
A prop stands on the ground at its own origin, about 1 to 2 units tall, and `focus` is the point a character looks at."""
import random
from base import *

pop = lambda x: 0 if x <= 0 else (1 if x >= 1 else 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2)      # small overshoot
seg = lambda k, a, b: clamp((k - a) / (b - a))

class Prop:
    focus = (0, 0, 1.0); top = 1.8
    def __init__(self, **o):
        before = set(bpy.data.objects); self.o = o; self.root = empty(type(self).__name__); self.inner = empty("in", (0, 0, 0), self.root); self.build(self.inner, **o); self.objs = [x for x in bpy.data.objects if x not in before]; self.place((0, 0, 0), 1); self.show(False)
    def place(self, pos, scale, turn=0): self.pos, self.scale = Vector(pos), scale; self.root.location = pos; self.root.rotation_euler = (0, 0, rad(turn)); self.base = scale
    def show(self, on):
        for x in self.objs: visible(x, on)
    def size(self, s): s = max(.001, s * self.base); self.root.scale = (s, s, s)
    def point(self, p=None): p = Vector(p or self.focus); return self.pos + p * self.scale
    def build(self, r): ...
    def update(self, k, t): ...

def limb_grow(l, pts, k):
    """Draw a tube through pts only as far as k."""
    n = len(pts) - 1; out = []
    for i in range(n + 1): u = k * i; j = min(n - 1, int(u)); out.append(Vector(pts[j]).lerp(Vector(pts[j + 1]), u - j))
    l.set(*out)

class Sprout(Prop):
    """Seed to flower."""
    focus = (0, 0, 1.15); top = 2.1
    def build(self, r, color="F07A7F"):
        cyl("pot", (0, 0, .26), .27, .50, mat("cinnamon", .8, 0, "clay"), r, .37, 56); ring("lip", (0, 0, .50), .37, .045, mat("cinnamon", .8, 0, "clay"), r); ball("soil", (0, 0, .47), (.345, .345, .07), mat("5B3A26", .95, 0, "ground"), r); self.seed = ball("seed", (0, -.06, .56), (.07, .055, .09), mat("E2B66B", .5, .3), r, 20, (0, .3, 0))
        self.P = [(0, 0, .48), (.05, -.01, .78), (-.04, 0, 1.10), (.03, -.02, 1.42), (0, -.04, 1.68)]; self.stem = Limb("stem", 5, .034, mat("leaf", .6), r, [1.5, 1.25, 1, .85, .7]); self.lv = []
        for z, s, l in ((.72, 1, .42), (.86, -1, .48), (1.08, 1, .44), (1.24, -1, .36)): e = empty("lf", (0, 0, z), r); o = leaf("leaf", l, l * .27, .9, mat("leaf" if s > 0 else "leafLight", .5), e); o.rotation_euler = (.25, s * 1.0, 0); self.lv.append(e)
        self.fl = empty("flower", self.P[-1], r); self.fl.rotation_euler[0] = .95
        for i in range(9): a = i * 2 * pi / 9; ball("petal", (.155 * cos(a), .155 * sin(a), 0), (.12, .066, .024), mat(color, .55, 0, None, 0, .1), self.fl, 20, (0, -.25, a))
        ball("eye", (0, 0, .02), (.092, .092, .05), mat("marigold", .7, 0, "clay"), self.fl, 24)
    def update(self, k, t):
        g = smooth(seg(k, .08, .72)); w = .03 * sin(t * 1.8); P = [Vector(p) + Vector((w * i * g, 0, 0)) for i, p in enumerate(self.P)]; limb_grow(self.stem, P, max(.01, g)); visible(self.stem.o, k >= .06 and not self.root.hide_render)
        self.seed.scale = Vector((.07, .055, .09)) * (1 - smooth(seg(k, .05, .25))) + Vector((.0001,) * 3)
        for i, (e, z) in enumerate(zip(self.lv, (.2, .33, .52, .66))): s = pop(seg(k, .08 + .64 * z, .08 + .64 * z + .20)); e.scale = (max(.001, s),) * 3; e.location.x = P[min(4, int(z * 5) + 1)].x * .8; e.rotation_euler[1] = .06 * sin(t * 2 + i)
        self.fl.location = P[-1] if g > .98 else self.stem.s.bezier_points[-1].co; self.fl.scale = (max(.001, pop(seg(k, .74, .98))),) * 3; self.fl.rotation_euler[2] = .12 * sin(t * 1.3)

class Bulb(Prop):
    """An idea: k lights it up."""
    focus = (0, 0, 1.45); top = 2.2
    def build(self, r):
        self.e = empty("b", (0, 0, 1.45), r); m = mat("FFF3C9", .12, .8).copy(); self.p = m.node_tree.nodes["Principled BSDF"]; self.p.inputs["Emission Color"].default_value = lin("FFD04A")
        loft("glass", smooth_rings([(-.42, .16, .16), (-.34, .19, .19), (-.08, .36, .36), (.16, .44, .44), (.38, .34, .34), (.50, .10, .10)]), m, self.e, 56); D = mat("8E99A3", .3, .4); cyl("neck", (0, 0, -.50), .165, .20, D, self.e); [ring("thr", (0, 0, z), .168, .021, D, self.e) for z in (-.45, -.51, -.57)]; ball("tip", (0, 0, -.62), (.10, .10, .06), mat("ink", .4), self.e)
        self.rays = []
        for i in range(9): a = -.55 + i * (pi + 1.1) / 8; e = empty("ray", (.66 * cos(a), 0, .10 + .66 * sin(a)), self.e); e.rotation_euler[1] = pi / 2 - a; ball("r", (0, 0, .09), (.026, .026, .10), mat("marigold", .5, 0, None, 1.5), e, 14); self.rays.append(e)
    def update(self, k, t):
        self.p.inputs["Emission Strength"].default_value = 3.2 * smooth(seg(k, .2, .6)) * (1 + .05 * sin(t * 9)); self.e.location.z = 1.45 + .06 * sin(t * 1.6); self.e.rotation_euler = (0, .05 * sin(t * 1.2), 0)
        for i, e in enumerate(self.rays): s = pop(seg(k, .35 + .04 * i, .55 + .04 * i)) * (1 + .15 * sin(t * 4 + i)); e.scale = (max(.001, s),) * 3

class Bars(Prop):
    """A bar chart. values are 0 to 1."""
    top = 2.2
    def build(self, r, values=(.3, .5, .7, 1), colors=("teal", "turquoise", "marigold", "cinnamon")):
        n = len(values); self.v = values; W = .40; box("base", (0, 0, .05), (n * (W + .10) + .22, .72, .10), mat("cream", .7), r, .04); self.b = []; self.x = [(i - (n - 1) / 2) * (W + .10) for i in range(n)]
        for i, x in enumerate(self.x): e = empty("bar", (x, 0, .10), r); box("b", (0, 0, .5), (W, .42, 1), mat(colors[i % len(colors)], .45, .3, "clay"), e, .045); self.b.append(e)
        self.focus = (0, 0, .95)
    def update(self, k, t):
        for i, e in enumerate(self.b): e.scale = (1, 1, max(.02, 1.75 * self.v[i] * pop(seg(k, i * .14, i * .14 + .5))))

class Gears(Prop):
    """Parts that drive each other. They turn faster as k rises."""
    focus = (0, 0, 1.2); top = 2.2
    def build(self, r):
        self.g = []
        for x, z, R, n, c, d in ((-.42, 1.02, .56, 12, "teal", 1), (.52, 1.42, .42, 9, "marigold", -12 / 9), (.60, .56, .34, 7, "cinnamon", -12 / 7)):
            e = empty("gear", (x, 0, z), r); m = mat(c, .4, .35, "clay"); v, f = [], []; N = n * 8
            for y in (-.10, .10):
                for i in range(N): a = 2 * pi * i / N; q = R + .072 * clamp(1.9 * cos(n * a), -1, 1); v.append((q * cos(a), y, q * sin(a)))
            f = [tuple(range(N)), tuple(range(N, 2 * N))[::-1]] + [(i, i + N, (i + 1) % N + N, (i + 1) % N) for i in range(N)]; o = mesh("g", v, f, m, e, False); b = o.modifiers.new("b", "BEVEL"); b.width = .018; b.segments = 2; b.limit_method = "ANGLE"
            cyl("hub", (0, -.12, 0), R * .34, .10, mat("cream", .6), e, rot=(pi / 2, 0, 0)); [cyl("hole", (R * .62 * cos(a), -.101, R * .62 * sin(a)), R * .13, .012, mat("ink", .8), e, rot=(pi / 2, 0, 0), n=20, bevel=.002) for a in [j * 2 * pi / 5 for j in range(5)]]; self.g.append((e, d))
        self.a = 0; self.t = None
    def update(self, k, t):
        for e, d in self.g: e.rotation_euler = (0, d * (k * 5 + t * .55), 0)

class Clock(Prop):
    """Time passing: k sweeps the hands through `hours`."""
    focus = (0, 0, 1.3); top = 2.2
    def build(self, r, hours=3):
        self.h = hours; e = empty("c", (0, 0, 1.3), r); cyl("rim", (0, 0, 0), .82, .22, mat("cinnamon", .4, .4), e, rot=(pi / 2, 0, 0), n=72, bevel=.05); cyl("face", (0, -.09, 0), .71, .08, mat("FFFBF0", .6), e, rot=(pi / 2, 0, 0), n=72)
        for i in range(12): a = i * pi / 6; box("tick", (.59 * sin(a), -.135, .59 * cos(a)), (.035 if i % 3 else .055, .02, .07 if i % 3 else .13), mat("ink", .5), e, .008, (0, a, 0))
        self.a, self.b = empty("hr", (0, -.16, 0), e), empty("mn", (0, -.19, 0), e); box("h", (0, 0, .17), (.065, .025, .40), mat("ink", .5), self.a, .015); box("m", (0, 0, .25), (.045, .025, .58), mat("teal", .5), self.b, .012); ball("pin", (0, -.21, 0), .05, mat("marigold", .4), e, 20)
        for s in (-1, 1): ball("bell", (s * .46, 0, .82), (.22, .16, .17), mat("marigold", .3, .5), e, 28, (0, s * .5, 0)); tube("leg", [(s * .42, 0, -.66), (s * .58, 0, -1.26)], .05, mat("bark", .6), e)
    def update(self, k, t): x = 10 + self.h * smooth(k); self.a.rotation_euler = (0, x * pi / 6, 0); self.b.rotation_euler = (0, x * 2 * pi, 0)

class Coins(Prop):
    """Saving up: coins drop on to `stacks` piles."""
    top = 1.9
    def build(self, r, stacks=(3, 5, 8)):
        self.c = []; n = len(stacks); G, E = mat("F6B52B", .25, .6), mat("FFD867", .3, .5); T = sum(stacks); i = 0
        for s, h in enumerate(stacks):
            for j in range(h): e = empty("coin", (0, 0, 0), r); cyl("c", (0, 0, 0), .27, .115, G, e, n=44, bevel=.02); ring("r", (0, 0, .06), .19, .012, E, e, n=36, k=6); self.c.append((e, Vector(((s - (n - 1) / 2) * .66 + .02 * sin(j * 5), .015 * cos(j * 3), .06 + j * .118)), i / T)); i += 1
        self.focus = (0, 0, .7)
    def update(self, k, t):
        for e, p, a in self.c: q = seg(k, a * .82, a * .82 + .18); y = 1 - q; b = 1.7 * y * y if q < .7 else .10 * sin((q - .7) / .3 * pi); e.location = p + Vector((0, 0, b)); e.scale = (1, 1, 1) if q > 0 else (.001,) * 3; e.rotation_euler = (1.6 * y, 0, 0)

class Steps(Prop):
    """A staircase to a flag: progress, one step at a time."""
    top = 2.6
    def build(self, r, steps=4):
        self.n = steps; self.s = []; cs = ("teal", "turquoise", "marigold", "cinnamon")
        for i in range(steps): h = .28 * (i + 1); e = empty("st", ((i - (steps - 1) / 2) * .50, 0, 0), r); box("b", (0, 0, h / 2), (.49, .85, h), mat(cs[i % 4], .55, .2, "clay"), e, .035); self.s.append(e)
        x = ((steps - 1) / 2) * .50; self.f = empty("flag", (x, 0, .28 * steps), r); cyl("pole", (0, 0, .48), .022, .96, mat("cream", .5), self.f); self.cloth = mesh("cloth", [(0, 0, 0)] * 24, [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(5) for j in range(3)], mat("D9622B", .7, 0, "cloth"), self.f); self.focus = (x, 0, .28 * steps + .7)
    def update(self, k, t):
        for i, e in enumerate(self.s): e.scale = (1, 1, max(.001, pop(seg(k, i * .75 / self.n, i * .75 / self.n + .26))))
        self.f.scale = (max(.001, pop(seg(k, .78, 1))),) * 3; co = []
        for i in range(6):
            for j in range(4): u = i / 5; co += [.02 + .50 * u, .07 * u * sin(6 * u - t * 6), .60 + .11 * j + .02 * sin(5 * u - t * 6)]
        self.cloth.data.vertices.foreach_set("co", co); self.cloth.data.update()

class Rocket(Prop):
    """Launch: it shakes, then leaves the frame."""
    focus = (0, 0, 1.1); top = 2.4
    def build(self, r):
        W, R_ = mat("FBF6EA", .3, .6), mat("D9622B", .4, .5); self.e = e = empty("r", (0, 0, .42), r); loft("hull", smooth_rings([(0, .20, .20), (.15, .28, .28), (.65, .34, .34), (1.10, .27, .27), (1.18, .245, .245)]), W, e, 56); loft("nose", smooth_rings([(1.18, .245, .245), (1.45, .14, .14), (1.66, .015, .015)]), R_, e, 56)
        cyl("win", (0, -.32, .78), .135, .06, mat("19C3C0", .1, 1), e, rot=(pi / 2, 0, 0)); ring("wr", (0, -.345, .78), .14, .028, R_, e, (pi / 2, 0, 0)); ring("band", (0, 0, .32), .312, .022, mat("teal", .4, .5), e); cyl("noz", (0, 0, -.06), .15, .14, mat("55616C", .4, .3), e, .12)
        for a in (-pi / 2, pi / 6, 5 * pi / 6): f = empty("fin", (0, 0, 0), e); f.rotation_euler[2] = a; mesh("fin", [(.22, -.03, .02), (.22, -.03, .50), (.54, -.03, -.22), (.52, -.03, .06), (.22, .03, .02), (.22, .03, .50), (.54, .03, -.22), (.52, .03, .06)], [(0, 1, 3, 2), (4, 6, 7, 5), (1, 5, 7, 3), (0, 2, 6, 4), (2, 3, 7, 6)], R_, f, False)
        self.fl = [ball("fire", (0, 0, z), (q, q, q * 2.2), mat(c, .5, 0, None, g), e, 20) for z, q, c, g in ((-.36, .13, "FF7A22", 7), (-.28, .08, "FFE07A", 12))]; R = random.Random(3); self.sm = [(ball("smoke", (0, 0, 0), .1, mat("FFFFFF", .95, 0, None, .15), r, 16), R.uniform(0, 6.28), R.uniform(.25, .8), R.uniform(.12, .26)) for _ in range(16)]
    def update(self, k, t):
        go = seg(k, .35, 1); z = 9 * go ** 2.4; sh = .012 * seg(k, .05, .3) * (go < .6); self.e.location = (sh * sin(t * 47), 0, .42 + z + sh * cos(t * 53)); on = k > .12; self.focus = (0, 0, min(4.2, 1.1 + z))
        for i, f in enumerate(self.fl): f.scale = Vector((.13, .13, .30) if i == 0 else (.08, .08, .18)) * (max(.001, seg(k, .12, .3)) * (1 + .2 * sin(t * 31 + i)) * (1 + 1.4 * go))
        for o, a, d, q in self.sm: s = seg(k, .14, .6); o.location = (d * 1.5 * s * cos(a), d * .8 * s * sin(a), .12 + .22 * s * q * 4); o.scale = (max(.001, q * smooth(s) * (1 - smooth(seg(k, .75, 1))) * 1.3),) * 3

class Globe(Prop):
    """The world, turning, with something travelling round it."""
    focus = (0, 0, 1.25); top = 2.2
    def build(self, r):
        e = empty("g", (0, 0, 1.25), r); self.g = empty("spin", (0, 0, 0), e); e.rotation_euler = (0, .35, 0); ball("sea", (0, 0, 0), .72, mat("3E9BD8", .25, .6), self.g, 64); R = random.Random(12); L = [mat(c, .75, 0, "clay") for c in ("leaf", "leafLight")]
        for a, b, n in ((.2, .45, 6), (.9, -.35, 5), (2.3, .5, 7), (3.0, -.1, 5), (4.0, .3, 6), (5.0, -.5, 4), (5.6, .7, 4)):
            for i in range(n): p, q = a + R.uniform(-.38, .38), b + R.uniform(-.28, .28); s = R.uniform(.12, .21); o = ball("land", (.665 * cos(p) * cos(q), .665 * sin(p) * cos(q), .665 * sin(q)), (s, s, .085), L[i % 2], self.g, 20); o.rotation_euler = Vector(o.location).to_track_quat("Z", "Y").to_euler()
        for z in (-.68, .68): ball("ice", (0, 0, z), (.24, .24, .07), mat("FFFFFF", .7), self.g, 24)
        self.orb = empty("orb", (0, 0, 0), e); ring("path", (0, 0, 0), 1.0, .010, mat("marigold", .5, 0, None, .6), self.orb, n=90); self.p = empty("plane", (1, 0, 0), self.orb); ball("b", (0, 0, 0), (.045, .13, .045), mat("FFFFFF", .4), self.p, 16); box("w", (0, 0, 0), (.26, .06, .015), mat("cinnamon", .5), self.p, .005); self.orb.rotation_euler = (.35, .1, 0); cyl("stand", (0, 0, .20), .30, .10, mat("bark", .6, .2, "wood"), r, .24); cyl("post", (0, 0, .38), .05, .30, mat("bark", .6), r)
    def update(self, k, t): self.g.rotation_euler = (0, 0, t * .45 + k * 2); a = -2.4 + k * 2 * pi; self.p.location = (cos(a), sin(a), 0); self.p.rotation_euler = (0, 0, a)

class Blocks(Prop):
    """Foundations: blocks drop into a tower, one idea on another."""
    top = 2.3
    def build(self, r, count=4):
        cs = ("teal", "marigold", "cinnamon", "turquoise", "leaf"); self.b = []
        for i in range(count): s = .56 - .04 * i; e = empty("bl", (0, 0, 0), r); box("b", (0, 0, 0), (s,) * 3, mat(cs[i % 5], .5, .25, "clay"), e, .05); ball("dot", (0, -s / 2, 0), (s * .22, .015, s * .22), mat("cream", .6), e, 24); self.b.append((e, sum(.56 - .04 * j for j in range(i)) + s / 2, (-1) ** i * .035, (-1) ** i * .16))
        self.focus = (0, 0, 1.0); self.n = count
    def update(self, k, t):
        for i, (e, z, x, a) in enumerate(self.b): q = seg(k, i / self.n * .85, i / self.n * .85 + .24); y = (1 - q / .6) if q < .6 else 0; b = 2.6 * y * y + (.10 * sin((q - .6) / .4 * pi) if q > .6 else 0); e.location = (x, 0, z + b); e.rotation_euler = (0, .5 * y, a); e.scale = (1, 1, 1) if q > 0 else (.001,) * 3

class Lever(Prop):
    """A heavy rock, then a long plank over a small stone. k: .1 to .35 the plank arrives, .4 to 1 the long end goes down and the rock comes up."""
    focus = (.95, 0, .8); top = 1.7; H, A, B_, UP, END = .62, 2.85, .98, 28.0, 3.0
    def build(self, r, **o):
        import bmesh, mathutils
        G, W = mat("8E9490", .95, 0, "ground"), mat("B9824E", .7, 0, "wood"); R = random.Random(5); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=1)
        for v in b.verts:
            n = v.co.normalized(); d = 1 + .16 * mathutils.noise.noise(n * 1.4 + Vector((3, 1, 7))) + .06 * mathutils.noise.noise(n * 4.0)
            for a, h in ((Vector((.7, -.6, .4)), .84), (Vector((-.8, -.45, .4)), .86), (Vector((.1, -.5, .86)), .85), (Vector((.2, .3, -1)), .74), (Vector((-.3, .9, .3)), .85)): d = min(d, h / max(.05, n.dot(a.normalized())) * (1 + .03 * mathutils.noise.noise(n * 7)))
            v.co = Vector((n.x * .78, n.y * .66, n.z * .72)) * d
        me = bpy.data.meshes.new("rock"); b.to_mesh(me); b.free(); me.materials.append(G); me.shade_smooth(); self.rock = empty("rockAt", (self.B_, 0, .5), r); k = link(bpy.data.objects.new("rock", me), self.rock); q = k.modifiers.new("b", "SUBSURF"); q.levels = q.render_levels = 0
        for x, y, z, s in ((-.18, -.34, .47, .17), (.12, -.20, .55, .15), (-.40, -.10, .44, .13), (.34, -.40, .30, .10)): ball("moss", (x, y, z), (s, s * .8, s * .34), mat("6FA04A", .95, 0, "ground"), self.rock, 24, (.5, x * .8, 0))
        self.stone = empty("stoneAt", (0, 0, 0), r); ball("pivot", (0, 0, .22), (.33, .33, .40), mat("A79C8C", .9, 0, "ground"), self.stone, 40); self.bar = empty("bar", (0, 0, self.H), r); L = self.A + self.B_ + .30; box("plank", ((self.B_ + .30 - self.A) / 2, 0, .04), (L, .46, .085), W, self.bar, .03, seg=3)
        for x in (-self.A + .16, self.B_ + .12): box("batten", (x, 0, .088), (.10, .47, .03), mat("8F5F36", .7, 0, "wood"), self.bar, .012)
        self.k = 0
    def angle(self): return self.END + (self.UP - self.END) * (1 - smooth(seg(self.k, .42, 1)))
    def point(self, p=None):
        if p or self.k < .36: return super().point(p)
        a = rad(self.angle()); return self.pos + Vector((-self.A * cos(a) + .14, 0, self.H + self.A * sin(a) + .10)) * self.scale
    def rock_(self, x=0, z=0): return self.pos + Vector((self.rock.location.x + x, 0, self.rock.location.z + z)) * self.scale
    parts = dict(rock=lambda s: s.rock_(), push=lambda s: s.rock_(-.70, .22), pull=lambda s: s.rock_(.68, .20))
    def update(self, k, t):
        self.k = k; q = seg(k, .10, .30); a = rad(self.angle()); fall = (1 - q / .62) ** 1 if q < .62 else 0; hop = .16 * sin(pi * (q - .62) / .38) if q > .62 else 0; self.bar.location = (0, 0, self.H + 3.6 * fall * fall * (1 if q > 0 else 0) + hop); self.bar.rotation_euler = (0, a + .25 * fall, 0); on = q > 0; self.bar.scale = (1, 1, 1) if on else (1e-4,) * 3
        s = pop(seg(k, .06, .2)); self.stone.scale = (max(1e-4, s),) * 3; lift = smooth(seg(q, .55, .75)); z0 = .53; z1 = self.H - self.B_ * sin(a) + .09 + .50; x1 = self.B_ * cos(a); self.rock.location = (self.B_ + (x1 - self.B_) * lift, 0, z0 + (z1 - z0) * lift); w = seg(k, .42, .6) * (1 - seg(k, .85, 1)); self.rock.rotation_euler = (.012 * sin(t * 31) * w, a * .9 * lift + .015 * sin(t * 27) * w, 0)

class Sweep(Prop):
    """Two arrows that show how far each end of a Lever travels. Stand it at the same place as the Lever."""
    top = 1.6; focus = (0, -.4, .9)
    def build(self, r):
        self.arc = []
        for a0, L, col, w in ((-1, Lever.A - .42, "marigold", .040), (1, Lever.B_ + .62, "cinnamon", .040)):
            u0, u1 = (Lever.UP, Lever.END + 2) if a0 < 0 else (-Lever.UP, -Lever.END - 2); P = [(a0 * L * cos(rad(u0 + (u1 - u0) * i / 11)), -.52, Lever.H + L * sin(rad(u0 + (u1 - u0) * i / 11)) + .06) for i in range(12)]; m = mat(col, .45, .2); l = Limb("arc", 12, w, m, r); h = empty("tip", P[0], r); c = cyl("cone", (0, 0, 0), .115, .20, m, h, .012, 28); self.arc.append((l, P, h, a0))
    def update(self, k, t):
        for i, (l, P, h, s) in enumerate(self.arc): q = clamp(smooth(seg(k, i * .5, i * .5 + .45)), .001, 1); limb_grow(l, P, q); e = l.s.bezier_points[-1].co; j = min(10, int(q * 11)); d = (Vector(P[j + 1]) - Vector(P[j])).normalized(); h.location = e; h.rotation_mode = "QUATERNION"; h.rotation_quaternion = d.to_track_quat("Z", "Y"); on = q > .01; h.scale = (1, 1, 1) if on else (1e-4,) * 3; visible(l.o, on and not self.root.hide_render)

KINDS = {c.__name__.lower(): c for c in (Lever, Sweep, Sprout, Bulb, Bars, Gears, Clock, Coins, Steps, Rocket, Globe, Blocks)}
def make(kind, **o): return KINDS[kind](**o)
