"""Canopy theme: Momo the motmot, the forest stage, lights, camera and poses. Import from a render script."""
import bpy, json, math, pathlib, random
from mathutils import Vector

THEME = json.loads((pathlib.Path(__file__).parents[1] / "theme.json").read_text())
C = THEME["color"]
sin, cos, pi = math.sin, math.cos, math.pi


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


_mats = {}
def mat(name, rough=.55, coat=0.0):
    k = (name, rough, coat)
    if k not in _mats:
        m = bpy.data.materials.new(name); m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = lin(C.get(name, name))
        p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat
        _mats[k] = m
    return _mats[k]


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o); o.parent = parent; return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None), parent); o.location = loc; return o

def ball(name, loc, scale, m, parent=None, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1)
    o = bpy.context.object; o.name = name; o.location = loc; o.scale = scale; o.parent = parent
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def tube(name, pts, r, m, parent=None, radii=None):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = True
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for i, (p, q) in enumerate(zip(s.bezier_points, pts)):
        p.co = q; p.handle_left_type = p.handle_right_type = "AUTO"; p.radius = radii[i] if radii else 1
    c.materials.append(m); return link(bpy.data.objects.new(name, c), parent)

def mesh(name, v, f, m, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return link(bpy.data.objects.new(name, me), parent)

def leaf(name, length, width, bend, m, parent=None, n=14):
    """A leaf blade growing along +Z, folded at the midrib and bending towards -Y."""
    v, f = [], []
    for i in range(n + 1):
        t = i / n; w = width * sin(pi * t ** .75) * (1 - .25 * t) + .004; a = bend * t
        y, z = -length * (1 - cos(a)) / max(bend, .01), length * sin(a) / max(bend, .01)
        v += [(-w, y - w * .28, z), (0, y, z), (w, y - w * .28, z)]
    for i in range(n):
        for k in (0, 1): a = 3 * i + k; f.append((a, a + 1, a + 4, a + 3))
    o = mesh(name, v, f, m, parent); o.modifiers.new("t", "SOLIDIFY").thickness = .025; return o


class Momo:
    """The host. Every control is a plain number, so a performance is a function of time."""
    HR = (.70, .62, .62)

    def __init__(self, loc=(0, 0, 0), yaw=-18):
        self.root = empty("momo", loc); self.yaw = yaw
        T, Q, K = mat("teal"), mat("turquoise"), mat("ink", .35)
        self.body = empty("body", (0, 0, .34), self.root)
        ball("torso", (0, 0, .62), (.62, .55, .70), T, self.body, 64)
        ball("chest", (0, -.13, .60), (.51, .475, .59), mat("cinnamon", .7), self.body, 64)
        for x, z, s in ((-.045, .93, .055), (.045, .90, .05)):      # the motmot's black chest spot
            ball("spot", (x, -.13 - .475 * math.sqrt(1 - ((z - .6) / .59) ** 2) + .015, z), (s, .03, s * 1.5), K, self.body, 24)
        self.legs = empty("legs", (0, 0, 0), self.root)
        for s in (-1, 1):
            tube("leg", [(s * .24, -.02, .42), (s * .25, -.04, .05)], .045, mat("ink", .6), self.legs)
            for a in (-.55, 0, .55): tube("toe", [(s * .25, -.04, .05), (s * .25 + .24 * sin(a), -.04 - .24 * cos(a), .035)], .04, mat("ink", .6), self.legs)
        # head
        self.head = empty("head", (0, -.02, 1.52), self.body); hx, hy, hz = self.HR
        ball("skull", (0, 0, 0), self.HR, T, self.head, 160)
        ball("crown", (0, .035, .10), (.70, .628, .56), Q, self.head, 160)
        for i, (x, l) in enumerate(((-.07, .26), (0, .36), (.08, .24))):
            o = leaf("tuft", l, .065, .9, Q, self.head); o.location = (x, .08, .60); o.rotation_euler = (-.55, x * 4, 0)
        self.eyes, self.pupils, self.brows = [], [], []
        for s in (-1, 1):
            p, n = self._on_head(s * .30, .03)
            e = empty("mask", p, self.head); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = n.to_track_quat("-Y", "Z")
            m = ball("maskpatch", (s * .07, .03, -.01), (.30, .06, .205), K, e); m.rotation_euler[1] = s * .28
            eye = empty("eye", (0, -.03, .01), e)
            ball("white", (0, 0, 0), (.165, .075, .175), mat("FFFFFF", .15, 1.0), eye); pu = empty("pupil", (0, -.06, 0), eye)
            ball("iris", (0, 0, 0), (.098, .032, .108), mat("0B0F14", .1, 1.0), pu); ball("glint", (.035, -.03, .042), (.028, .012, .028), mat("FFFFFF", .15, 1.0), pu, 16)
            self.eyes.append(eye); self.pupils.append(pu)
            b = empty("brow", (0, -.045, .235), e); tube("browtube", [(-.2, .035, -.045), (0, 0, .015), (.2, .035, -.045)], .042, mat("brow", .5), b, [.55, 1, .55]); self.brows.append(b)
        # beak: upper and lower halves hinge at the jaw
        self.upper = empty("upper", (0, -.52, -.13), self.head); self.lower = empty("lower", (0, -.52, -.14), self.head)
        self._beak(self.upper, .58, .17, .15, 1); self._beak(self.lower, .47, .15, .09, -1)
        self.gape = ball("gape", (0, -.50, -.14), (.145, .14, .09), mat("mouth"), self.head, 32)
        self.tongue = ball("tongue", (0, -.2, .012), (.07, .19, .022), mat("tongue", .4), self.lower, 24)
        # wings act as arms
        self.wings = []
        for s in (-1, 1):
            w = empty("wing", (s * .55, -.02, 1.0), self.body)
            ball("w", (s * .06, 0, -.30), (.105, .23, .40), mat("teal"), w)
            for i, (y, l) in enumerate(((-.13, .24), (.0, .29), (.13, .24))):
                f = ball("feather", (s * .075, y, -.60 - (l - .24)), (.06, .085, l), (mat("turquoise"), mat("leafDeep"), mat("turquoise"))[i], w, 24)
            self.wings.append(w)
        # racket tail: the signature
        self.tail = empty("tail", (.1, .42, .55), self.body)
        for pts, r in (([(0, 0, 0), (.55, .12, -.02), (1.02, .15, .45), (1.16, .15, 1.05)], .2), ([(0, 0, -.05), (.62, .16, -.12), (1.28, .2, .22), (1.55, .2, .74)], .5)):
            tube("shaft", pts, .032, mat("teal"), self.tail, [1.6, 1.2, .8, .7]); x, y, z = pts[-1]
            e = empty("racket", (x, y, z), self.tail); e.rotation_euler[1] = r
            ball("vane", (0, 0, .17), (.15, .035, .25), Q, e, 32); ball("tip", (0, -.012, .29), (.118, .034, .14), K, e, 32)

    def _on_head(self, x, z):
        a, b, c = self.HR; y = -b * math.sqrt(max(0, 1 - (x / a) ** 2 - (z / c) ** 2))
        return (x, y, z), Vector((x / a ** 2, y / b ** 2, z / c ** 2)).normalized()

    def _beak(self, par, L, w, h, side, n=14, k=12):
        v, f = [], []
        for i in range(n + 1):
            t = i / n; r = (1 - t ** 1.9) ** .8 + .012; droop = -.13 * t ** 2.2
            for j in range(k + 1): a = pi * j / k; v.append((w * r * cos(a), -L * t, droop + side * h * r * sin(a)))
        for i in range(n):
            for j in range(k): a = i * (k + 1) + j; f.append((a, a + 1, a + k + 2, a + k + 1))
            f.append((i * (k + 1), (i + 1) * (k + 1), (i + 1) * (k + 1) + k, i * (k + 1) + k))
        return mesh("beak", v, f, mat("marigold", .35, .3), par)

    def pose(self, frame=None, open=0, wide=1, blink=0, look=(0, 0), brow=0, browTilt=0, squint=0, yaw=0, tilt=0, nod=0,
             lean=0, hop=0, squash=0, wingL=0, wingR=0, wingFwd=0, tail=0):
        """open 0-1 beak; wide 0.6 (oo) to 1.15 (ee); blink 0-1; angles in degrees. wingL is screen left."""
        r = math.radians
        def put(o, prop, val):
            setattr(o, prop, val)
            if frame is not None: o.keyframe_insert(prop, frame=frame)
        put(self.root, "rotation_euler", (0, 0, r(self.yaw))); s = 1 + squash; q = 1 / math.sqrt(s)
        put(self.body, "scale", (q, q, s)); put(self.body, "location", (0, 0, .34 + hop)); put(self.legs, "location", (0, 0, hop)); put(self.body, "rotation_euler", (r(lean), 0, 0))
        put(self.head, "rotation_euler", (r(nod), r(tilt), r(yaw)))
        put(self.lower, "rotation_euler", (r(30 * open), 0, 0)); put(self.upper, "rotation_euler", (r(-7 * open), 0, 0))
        put(self.lower, "scale", (wide, 1.08 - .08 * wide, 1)); put(self.upper, "scale", (.5 + .5 * wide, 1, 1)); put(self.gape, "scale", (.14 * wide, .13, .03 + .10 * open))
        z = max(.06, (1 - .95 * blink) * (1 - .45 * squint))
        for e in self.eyes: put(e, "scale", (1, 1, z))
        for p in self.pupils: put(p, "location", (.05 * look[0], -.06, .05 * look[1]))
        for d, b in zip((-1, 1), self.brows): put(b, "location", (0, -.045, .235 + .075 * brow - .03 * squint)); put(b, "rotation_euler", (0, r(d * (browTilt + 7)), 0))
        put(self.wings[0], "rotation_euler", (r(-wingFwd), r(8 + wingL), 0)); put(self.wings[1], "rotation_euler", (r(-wingFwd), r(-8 - wingR), 0))
        put(self.tail, "rotation_euler", (0, r(tail), 0))


def forest(seed=3, stage_x=1.35, clear_left=True):
    """Warm golden backdrop, soft hills, framing leaves and the tree-stump stage."""
    rnd = random.Random(seed)
    pr = [(-9, 0), (4, 0)] + [(4 + 3 * sin(a), 3 - 3 * cos(a)) for a in [i * pi / 2 / 14 for i in range(1, 15)]] + [(7, 20)]
    v = [(x, y, z - .62) for y, z in pr for x in (-40, 40)]
    mesh("backdrop", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)], mat("sand", .9))
    for x, y, r, h, c in ((-5.2, 5.2, 3.6, 1.25, "leafLight"), (5.6, 4.9, 3.8, 1.9, "leafLight"), (1.2, 5.6, 3.6, .75, "leafLight")):
        ball("hill", (x, y, -.62), (r, 1.0, h), mat(c, .9))
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.3, depth=.6, location=(stage_x, 0, -.32)); st = bpy.context.object
    st.data.materials.append(mat("bark", .85)); b = st.modifiers.new("b", "BEVEL"); b.width = .07; b.segments = 4; bpy.ops.object.shade_smooth_by_angle()
    ball("top", (stage_x, 0, -.03), (1.2, 1.2, .035), mat("F0CE98", .75), None, 64)
    for r in (.45, .75, 1.0):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.012, major_segments=80, location=(stage_x, 0, .0)); bpy.context.object.data.materials.append(mat("C98F55", .8))
    def plant(x, y, n, L, cols, spread=.9):
        for i in range(n):
            o = leaf("leaf", L * rnd.uniform(.75, 1.1), L * .17, rnd.uniform(.7, 1.3), mat(cols[i % len(cols)], .5)); o.location = (x, y, -.62)
            u = (i / (n - 1) - .5) * 2 if n > 1 else 0; o.rotation_euler = (rnd.uniform(-.1, .15), u * spread, u * -.5 + rnd.uniform(-.2, .2))
    G = ["leaf", "leafDeep", "leaf", "leafLight"]
    plant(stage_x + 2.35, 1.5, 7, 2.9, G); plant(stage_x + 1.6, .2, 5, .95, ["leaf", "leafLight"]); plant(stage_x - 1.55, .75, 5, .85, ["leafLight", "leaf"])
    plant(-4.9, 1.9, 6, 2.3 if clear_left else 3.0, G)
    for x, y, s in ((stage_x - 1.75, -.5, .13), (stage_x - 1.95, -.3, .08), (stage_x + 1.75, -.7, .11)): ball("pebble", (x, y, -.60), (s, s * .8, s * .6), mat("cream", .8), None, 24)


def light(target=(1.2, 0, 1.2)):
    def area(loc, e, size, col):
        l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = size; l.color = col; o = link(bpy.data.objects.new("l", l))
        o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    area((-4, -5.5, 6), 900, 2.2, (1, .90, .76)); area((6, -5, 2.5), 200, 5, (.80, .92, 1)); area((4.2, 3.0, 5.2), 520, 1.6, (1, .82, .55)); area((-3, 2.5, 6.5), 420, 3, (1, .86, .62))
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.95, .80, .62, 1); bg.inputs[1].default_value = .55


def camera(fmt="landscape"):
    F = THEME["formats"][fmt]; cam = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
    cam.location = F["camera"]; cam.data.lens = F["lens"]; cam.data.sensor_fit = "HORIZONTAL" if F["size"][0] >= F["size"][1] else "VERTICAL"
    cam.rotation_euler = (math.radians(86.3), 0, 0); bpy.context.scene.camera = cam; return cam


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear(); return bpy.context.scene


def quality(fmt="landscape", scale=.6667, samples=10):
    sc = bpy.context.scene; r = sc.render; c = sc.cycles; W, H = THEME["formats"][fmt]["size"]
    r.engine = "CYCLES"; c.samples = samples; c.use_denoising = True; c.use_adaptive_sampling = True; c.adaptive_threshold = .1
    c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.caustics_reflective = c.caustics_refractive = False
    r.use_persistent_data = True; r.resolution_x = round(W * scale / 2) * 2; r.resolution_y = round(H * scale / 2) * 2; r.fps = THEME["motion"]["fps"]
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = .6


# Named moods: start from one of these, then add movement on top.
MOODS = {
    "neutral":   dict(),
    "happy":     dict(squint=.45, brow=.4, open=.35, wingL=35, wingR=35, tail=-6),
    "curious":   dict(tilt=14, brow=.7, browTilt=8, look=(-.5, .5), wingL=8, tail=8),
    "surprised": dict(open=.9, wide=.8, brow=1.3, squash=.06, wingL=75, wingR=75, tail=-14),
    "thinking":  dict(tilt=-9, nod=-5, look=(.8, .9), browTilt=-9, brow=.2, wingL=95, wingFwd=25, tail=4),
    "explain":   dict(open=.45, brow=.5, wingL=82, yaw=-10, look=(-.7, 0), tail=5),
}
