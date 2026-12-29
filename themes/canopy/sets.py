"""Canopy's five places. Each has its own light, sky and moving parts; a video can cut between them."""
import random
from base import *

class Set:
    """Collects everything a builder creates so the whole place can be switched on or off."""
    def __init__(self, name):
        before = set(bpy.data.objects); self.moves = []; self.blur = True; self.root = empty(f"set-{name}"); self.world = None; self.fog = None; BUILD[name](self)
        self.objs = [o for o in bpy.data.objects if o not in before]
        for o in self.objs:
            if o.parent is None and o is not self.root: o.parent = self.root
        self.show(False)
    def show(self, on):
        for o in self.objs: visible(o, on)
        if on: bpy.context.scene.world = self.world
    def update(self, t):
        for f in self.moves: f(t)

def sky(s, stops, strength, seen=None):
    """stops: (height, colour); .5 is the horizon and 1 is straight up. seen: brightness of the sky itself, when it should differ from the light it gives."""
    w = bpy.data.worlds.new("sky"); w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc, sp, r = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Generated"], sp.inputs[0]); half = N.new("ShaderNodeMath"); half.operation = "MULTIPLY_ADD"; half.inputs[1].default_value = half.inputs[2].default_value = .5; L.new(sp.outputs[2], half.inputs[0]); L.new(half.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength; e = r.color_ramp.elements
    if seen: lp, mx = N.new("ShaderNodeLightPath"), N.new("ShaderNodeMix"); mx.inputs[2].default_value, mx.inputs[3].default_value = strength, seen; L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(mx.outputs[0], bg.inputs[1])
    while len(e) < len(stops): e.new(.5)
    for x, (p, c) in zip(e, stops): x.position = p
    for x, (p, c) in zip(e, stops): x.color = lin(C.get(c, c))
    s.world = w
def sun(rot, e, col, soft=6):
    l = bpy.data.lights.new("sun", "SUN"); l.energy = e; l.color = col; l.angle = rad(soft); o = link(bpy.data.objects.new("sun", l)); o.rotation_euler = [rad(a) for a in rot]; return o
def area(loc, tgt, e, size, col):
    l = bpy.data.lights.new("area", "AREA"); l.energy = e; l.size = size; l.color = col; o = link(bpy.data.objects.new("area", l)); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def lamp(loc, e, col, r=.15): l = bpy.data.lights.new("lamp", "POINT"); l.energy = e; l.color = col; l.shadow_soft_size = r; o = link(bpy.data.objects.new("lamp", l)); o.location = loc; return o

def ground(m, amp=.5, size=(46, 40), y0=-14, n=70, seed=1, flat=6.0):
    """Rolling ground, level where the characters walk."""
    R = random.Random(seed); ph = [R.uniform(0, 6) for _ in range(6)]; v, f = [], []
    def h(x, y): d = math.hypot(x * .8, (y - .5)); k = smooth((d - flat) / 6); return amp * k * (.6 + .6 * sin(x * .32 + ph[0]) * cos(y * .27 + ph[1]) + .35 * sin(x * .7 + ph[2]) + .3 * cos(y * .6 + ph[3])) - .002
    for i in range(n + 1):
        for j in range(n + 1): x, y = (i / n - .5) * size[0], y0 + j / n * size[1]; v.append((x, y, h(x, y)))
    for i in range(n): f += [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for j in range(n)]
    mesh("ground", v, f, m); return h
def cluster(name, loc, r, cols, n, R, parent=None, flat=.8, tex="clay", seg=20):
    e = empty(name, loc, parent)
    for i in range(n): z = 1 - 2 * (i + .5) / n; a = i * 2.39996; q = math.sqrt(1 - z * z); k = R.uniform(.38, .62); ball("puff", (r * .72 * q * cos(a), r * .72 * q * sin(a), r * flat * .7 * z), r * k, mat(cols[i % len(cols)], .85, 0, tex), e, seg)
    return e
def tree(x, y, h, r, cols, R, trunk="bark", crown=2.0, s=None):
    b = R.uniform(-.4, .4); tube("trunk", [(x, y, -.2), (x + b * .3, y, h * .35), (x + b, y + .1, h * .75), (x + b * 1.3, y, h)], r, mat(trunk, .9, 0, "bark"), None, [1.7, 1, .8, .55])
    for a in (0, 2.1, 4.2): a += R.uniform(0, 1); tube("root", [(x, y, .35), (x + r * 1.6 * cos(a), y + r * 1.6 * sin(a), .10), (x + r * 3.2 * cos(a), y + r * 3.2 * sin(a), -.08)], r * .5, mat(trunk, .9, 0, "bark"), None, [1, .8, .4])
    e = cluster("crown", (x + b * 1.3, y, h + crown * .25), crown, cols, 14, R)
    if s: q = R.uniform(0, 6); s.moves.append(lambda t: setattr(e, "rotation_euler", (.018 * sin(t * .9 + q), .025 * sin(t * .7 + q), 0)))
    return e
def plant(x, y, n, L, cols, R, s=None, spread=.9, z=0):
    ls = []
    for i in range(n):
        o = leaf("leaf", L * R.uniform(.75, 1.1), L * .16, R.uniform(.7, 1.3), mat(cols[i % len(cols)], .5)); o.location = (x, y, z - .02); u = (i / max(1, n - 1) - .5) * 2; o.rotation_euler = (R.uniform(-.15, .2), u * spread, u * -.5 + R.uniform(-.25, .25)); ls.append((o, Vector(o.rotation_euler), R.uniform(0, 6)))
    if s: s.moves.append(lambda t: [setattr(o, "rotation_euler", (b.x + .05 * sin(t * 1.3 + q), b.y + .04 * sin(t * 1.7 + q), b.z)) for o, b, q in ls])
def motes(s, n, box_, r, m, R, speed=.25):
    P = [(ball("mote", (0, 0, 0), r * R.uniform(.6, 1.3), m, None, 8), [R.uniform(a, b) for a, b in box_], R.uniform(0, 6)) for _ in range(n)]
    def f(t):
        for o, (x, y, z), q in P: o.location = (x + .5 * sin(t * speed * 1.7 + q), y + .3 * cos(t * speed + q * 2), z + .35 * sin(t * speed * 1.2 + q * 3))
    s.moves.append(f)
def cloud(s, x, y, z, k, R, sp):
    e = empty("cloud", (x, y, z)); W = mat("FFFFFF", .95, 0, None, .25)
    for i, (a, b, c) in enumerate(((-1.1, -.05, .55), (-.45, .18, .78), (.35, .25, .85), (1.05, -.02, .6), (0, -.18, .7), (1.6, -.15, .38), (-1.65, -.15, .36))): ball("p", (a * k, R.uniform(-.2, .2) * k, b * k), (c * k, c * k * .8, c * k * .78), W, e, 24)
    s.moves.append(lambda t: setattr(e, "location", (x + sp * t, y, z)))
def flower(x, y, h, col, R, s):
    e = empty("flower", (x, y, 0)); tube("stem", [(0, 0, 0), (.02, 0, h * .5), (0, -.02, h)], .013, mat("leaf", .7), e); hd = empty("hd", (0, -.02, h), e); hd.rotation_euler[0] = .5
    for i in range(6): a = i * pi / 3; ball("petal", (.062 * cos(a), .062 * sin(a), 0), (.052, .036, .014), mat(col, .6), hd, 12, (0, 0, a))
    ball("eye", (0, 0, .012), (.036, .036, .022), mat("marigold", .6), hd, 12); q = R.uniform(0, 6); s.moves.append(lambda t: setattr(e, "rotation_euler", (.05 * sin(t * 1.4 + q), .08 * sin(t * 1.1 + q), 0)))
def butterfly(s, c, R, col):
    e = empty("fly", c); ball("b", (0, 0, 0), (.012, .05, .012), mat("ink"), e, 10); W = [empty("w", (0, 0, 0), e) for _ in (0, 1)]; [ball("wing", ((1, -1)[i] * .07, 0, 0), (.07, .062, .005), mat(col, .6), w, 14) for i, w in enumerate(W)]; q = R.uniform(0, 6)
    def f(t): e.location = (c[0] + 1.3 * sin(t * .6 + q), c[1] + .5 * cos(t * .5 + q), c[2] + .35 * sin(t * 1.3 + q)); e.rotation_euler = (.3, 0, t * .5 + q); k = .9 * sin(t * 16 + q); W[0].rotation_euler[1] = -k; W[1].rotation_euler[1] = k
    s.moves.append(f)


def grove(s):
    """Golden forest: soft sun, tall trunks, drifting pollen."""
    R = random.Random(4); sky(s, [(0, "F6D79A"), (.50, "FFD98C"), (.60, "FFEBB8"), (.75, "FFF6DC"), (1, "D9EFD8")], .85, 1.35); sun((52, 8, -38), 4.0, (1, .86, .62), 7); area((4, -9, 3.5), (0, 0, 1.5), 420, 5, (1, .92, .84)); area((3, 6, 7), (0, 0, 1.5), 420, 3, (1, .85, .55))
    h = ground(mat("9DBB5C", .95, 0, "ground"), .55); N, F_ = ["leaf", "leafDeep", "4DA65E"], ["9CC46A", "B4CF7C", "88B760"]
    for x, y, H, r, c in ((-6.3, 4.2, 5.2, .34, 2.3), (6.6, 3.6, 5.6, .38, 2.5), (-3.6, 8.2, 6.4, .33, 2.6), (3.3, 8.8, 6.8, .34, 2.7), (-9.5, 7.5, 6.5, .4, 3)): tree(x, y, H, r, N if y < 6 else ["6DB165", "7DBB62", "5FA45B"], R, crown=c, s=s)
    for x in range(-15, 16, 3): tree(x + R.uniform(-1, 1), 14 + R.uniform(-1.5, 2.5), R.uniform(6, 8.5), .32, F_, R, "B89468", 3.0)
    for x, y, n, L in ((-4.7, 1.9, 7, 1.9), (4.9, 1.6, 7, 2.1), (-6.4, .2, 6, 1.6), (6.3, -.4, 6, 1.6), (-2.6, 4.6, 5, 1.1), (2.4, 5.0, 5, 1.2), (.4, 6.2, 5, .9)): plant(x, y, n, L, ["leaf", "leafDeep", "leafLight"], R, s, z=h(x, y))
    cyl("stump", (3.3, 2.4, .28), .62, .62, mat("bark", .9, 0, "bark"), r2=.55); cyl("top", (3.3, 2.4, .60), .50, .03, mat("EBCB95", .8)); [ring("yr", (3.3, 2.4, .617), q, .008, mat("C98F55", .8), n=40, k=6) for q in (.16, .29, .41)]
    for x, y, k in ((-3.3, 1.7, 1), (-3.0, 1.95, .7), (4.0, 1.5, .8), (-3.6, 2.0, .55)): cyl("stalk", (x, y, .12 * k), .055 * k, .26 * k, mat("cream", .7)); c = ball("cap", (x, y, .25 * k), (.17 * k, .17 * k, .11 * k), mat("cinnamon", .5, .2)); [ball("dot", (x + .10 * k * cos(a), y - .09 * k * abs(sin(a)) - .02, .315 * k), .022 * k, mat("cream", .6), None, 10) for a in (.4, 1.6, 2.7)]
    for _ in range(26): x, y = R.uniform(-9, 9), R.uniform(2.5, 9); k = R.uniform(.05, .2); ball("stone", (x, y, h(x, y) + .02), (k, k * .8, k * .55), mat("D8CDB0", .9, 0, "clay"), None, 14)
    motes(s, 34, ((-5, 5), (-2.5, 5), (.6, 4)), .017, mat("FFE9A8", .5, 0, None, 4), R)

def meadow(s):
    """Open day: blue sky, drifting clouds, a turning windmill, flowers and butterflies."""
    R = random.Random(9); sky(s, [(0, "DDF1F2"), (.50, "D3EEF5"), (.60, "86CCEE"), (.72, "4FAEE4"), (1, "3E9BD8")], .85, 1.7); sun((46, 12, 34), 3.9, (1, .95, .84), 5); area((-4, -9, 3.5), (0, 0, 1.5), 420, 5, (1, .92, .84))
    h = ground(mat("7DBB62", .95, 0, "ground"), .7, seed=6)
    for x, y, r, z, c in ((-11, 17, 9, 2.6, "9ACB7B"), (9, 18, 10, 3.2, "A9D48B"), (0, 24, 13, 3.4, "BDDFA6"), (-20, 26, 12, 5, "CBE6BC"), (21, 25, 12, 4.6, "CBE6BC")): ball("hill", (x, y, -.4), (r, 4.5, z), mat(c, .95, 0, "clay"), None, 48)
    for x, y, z, k, sp in ((-7, 20, 8.2, 1.3, .10), (2, 24, 9.6, 1.6, .07), (10, 21, 7.4, 1.1, .12), (-15, 24, 10.5, 1.5, .08), (17, 26, 11, 1.5, .06)): cloud(s, x, y, z, k, R, sp)
    cyl("mill", (5.6, 11, 1.9), .85, 4.2, mat("cream", .8, 0, "clay"), r2=.52); cyl("roof", (5.6, 11, 4.35), .72, .85, mat("cinnamon", .6, 0, "clay"), r2=.06); box("door", (5.6, 10.2, .75), (.42, .1, .95), mat("bark", .8, 0, "wood")); hub = empty("hub", (5.6, 10.15, 3.6)); ball("nose", (0, 0, 0), .13, mat("bark", .6), hub)
    for i in range(4): b = empty("blade", (0, 0, 0), hub); b.rotation_euler[1] = i * pi / 2; box("spar", (0, -.04, .95), (.06, .05, 1.9), mat("bark", .7), b, .01); box("sail", (.17, -.05, 1.15), (.30, .02, 1.35), mat("FFFFFF", .8, 0, "cloth"), b, .01)
    s.moves.append(lambda t: setattr(hub, "rotation_euler", (0, t * .8, 0))); tree(-5.4, 6.4, 3.3, .30, ["leaf", "4DA65E", "leafLight"], R, crown=2.1, s=s); tree(-9.5, 10, 3.6, .3, ["leaf", "6DB165", "leafLight"], R, crown=2.2, s=s)
    for i in range(9): x = -9 + i * 1.5; y = 5.2 - .02 * x * x; box("post", (x, y, .42), (.11, .11, .95), mat("EAD7B2", .85, 0, "wood"), None, .03)
    for z in (.36, .68): tube("rail", [(-9.4, 3.5, z), (-5, 4.75, z), (0, 5.15, z), (3.4, 5.0, z)], .042, mat("EAD7B2", .85, 0, "wood"))
    G = [mat(c, .8) for c in ("8CCB6B", "69AE57", "A3D67E")]; T = []
    for g in G:
        v, f = [], []
        for i in range(9): a = R.uniform(0, 6.28); d = R.uniform(0, .07); L = R.uniform(.14, .30); x, y = d * cos(a), d * sin(a); k = len(v); v += [(x - .012, y, 0), (x + .012, y, 0), (x + .10 * cos(a), y + .10 * sin(a), L)]; f.append((k, k + 1, k + 2))
        o = mesh("tuft", v, f, g); T.append(o.data); o.location = (-20, 40, 0)
    for _ in range(330):
        x, y = R.uniform(-10, 10), R.uniform(-3, 12)
        if abs(x) < 3.6 and -3 < y < 1.6 and R.random() < .8: continue
        o = link(bpy.data.objects.new("tuft", R.choice(T))); o.location = (x, y, h(x, y)); o.scale = (R.uniform(.8, 1.5),) * 3; o.rotation_euler[2] = R.uniform(0, 6)
    for _ in range(44):
        x, y = R.uniform(-7.5, 7.5), R.uniform(1.4, 6)
        flower(x, y, R.uniform(.28, .5), R.choice(["FFFFFF", "F07A7F", "FFB627", "C98BD9", "D9622B"]), R, s)
    for c, col in (((-2.6, 1.2, 2.2), "FFB627"), ((3, 2.2, 1.8), "F07A7F"), ((1, 3.5, 2.8), "19C3C0")): butterfly(s, c, R, col)

def workshop(s):
    """A treehouse room: planks, round window, hanging bulbs, shelves and a chalkboard."""
    R = random.Random(2); sky(s, [(0, "FFE8C4"), (1, "FFF3DC")], .42); area((-4.5, -6.5, 5.5), (0, .5, 1.4), 620, 3, (1, .90, .76)); area((6, -5, 3.5), (0, 0, 1.4), 200, 5, (.80, .90, 1)); area((3.7, 3.6, 3.2), (.6, -.6, .8), 330, 1.5, (1, .93, .78)); area((0, .5, 5.6), (0, 1.5, 0), 180, 5, (1, .90, .78))
    for i in range(-14, 15): box("floor", (i * .62, 0, -.04), (.605, 11, .08), mat(("C08A56", "B87F4C", "C99664")[i % 3], .55, .1, "wood"), None, .012)
    for i in range(18): z = .22 + i * .40; box("plank", (0, 4.4, z), (18, .10, .385), mat(("1F7A7D", "1B7275", "23838A")[i % 3], .8, 0, "wood"), None, .02)
    box("skirt", (0, 4.3, .12), (18, .12, .26), mat("F1DDB4", .7, 0, "wood")); [box("beam", (x, 4.25, 3.4), (.26, .24, 7), mat("8A5A36", .8, 0, "wood"), None, .04) for x in (-7.2, 7.2)]
    wx, wz = 4.0, 2.95; cyl("pane", (wx, 4.33, wz), .98, .03, mat("BFE6F2", .3, 0, None, 1.25), rot=(pi / 2, 0, 0), n=64); ball("treeout", (wx - .30, 4.30, wz - .48), (.48, .02, .34), mat("8CCB6B", .8, 0, None, .7), None, 32); ball("treeout", (wx + .36, 4.29, wz - .52), (.42, .02, .28), mat("6DB165", .8, 0, None, .6), None, 32); ring("frame", (wx, 4.30, wz), 1.02, .085, mat("8A5A36", .7, 0, "wood"), rot=(pi / 2, 0, 0), n=64); box("bar", (wx, 4.27, wz), (.06, .06, 2), mat("8A5A36", .7)); box("bar", (wx, 4.27, wz), (2, .06, .06), mat("8A5A36", .7))
    box("board", (-1.5, 4.28, 2.55), (3.9, .06, 2.05), mat("24453F", .9, 0, "clay"), None, .02); [box("bf", (-1.5, 4.24, z), (4.15, .12, .13), mat("E2BE84", .7, 0, "wood"), None, .03) for z in (1.48, 3.62)]; [box("bf", (x, 4.24, 2.55), (.13, .12, 2.2), mat("E2BE84", .7, 0, "wood"), None, .03) for x in (-3.51, .51)]; [box("chalk", (-2.6 + i * .3, 4.12, 1.57), (.16, .035, .035), mat(c, .9), None, .01) for i, c in enumerate(("FFFFFF", "FFD36E", "F2A7A0"))]
    Q = mat("F6F1E3", .9); [tube("chalkline", [(x, 4.235, z) for x, z in p], .014, Q) for p in ([(-3.0, 1.85), (-2.6, 2.3), (-2.2, 2.2), (-1.7, 2.9)], [(-3.15, 3.2), (-3.15, 1.8), (-1.5, 1.8)][:2], [(-3.15, 1.8), (-2.3, 1.8), (-1.45, 1.8)])]; ring("chalkcircle", (-.45, 4.235, 2.65), .42, .014, Q, rot=(pi / 2, 0, 0)); [tube("spoke", [(-.45, 4.235, 2.65), (-.45 + .42 * cos(a), 4.235, 2.65 + .42 * sin(a))], .012, Q) for a in (pi / 2, -.4, 3.5)]
    for z, x0 in ((2.0, -6.4), (3.1, -6.4)):
        box("shelf", (x0 + .55, 4.08, z), (2.1, .5, .08), mat("E2BE84", .7, 0, "wood"), None, .02); x = x0 - .35
        while x < x0 + 1.05: w, hh = R.uniform(.07, .13), R.uniform(.36, .56); box("book", (x + w / 2, 4.05, z + .04 + hh / 2), (w, .32, hh), mat(R.choice(["cinnamon", "marigold", "turquoise", "cream", "7A3F5C", "2F4A6B"]), .7), None, .012, (0, R.uniform(-.03, .03), 0)); x += w + .012
        cyl("jar", (x0 + 1.32, 4.02, z + .20), .11, .30, mat("CDEBF0", .1, .8), n=28); cyl("lid", (x0 + 1.32, 4.02, z + .37), .115, .05, mat("bark", .6), n=28)
    box("desk", (5.6, 2.9, .98), (2.6, 1.1, .10), mat("D9A566", .5, .2, "wood"), None, .03); [box("leg", (x, y, .47), (.12, .12, .94), mat("B87F4C", .7, 0, "wood"), None, .02) for x in (4.45, 6.75) for y in (2.5, 3.3)]; cyl("pot", (5.0, 2.95, 1.17), .15, .28, mat("cinnamon", .7, 0, "clay"), r2=.19); plant(5.0, 2.95, 7, .75, ["leaf", "leafLight"], R, s, 1.1, 1.28)
    gl = empty("globe", (6.1, 2.9, 1.40)); ball("g", (0, 0, 0), .26, mat("4FA9DC", .3, .5), gl, 32); [ball("land", (.21 * cos(a) * cos(b), .21 * sin(a) * cos(b), .21 * sin(b)), (.10, .10, .09), mat("leaf", .6), gl, 16) for a, b in ((.3, .3), (1.8, -.2), (3.2, .5), (4.4, 0), (5.3, -.6))]; cyl("base", (6.1, 2.9, 1.07), .15, .08, mat("bark", .6)); s.moves.append(lambda t: setattr(gl, "rotation_euler", (.3, 0, t * .5)))
    cyl("rug", (0, .2, .012), 2.6, .024, mat("E9B56A", .95, 0, "cloth"), n=80, bevel=.005); ring("rugr", (0, .2, .026), 2.3, .045, mat("cinnamon", .95, 0, "cloth"), n=80).scale = (1, 1, .25); ring("rugr", (0, .2, .026), 1.5, .04, mat("teal", .95, 0, "cloth"), n=80).scale = (1, 1, .25)
    for i, (x, z) in enumerate(((-4.6, 4.25), (-2.2, 4.0), (.9, 4.3), (2.3, 4.05), (6.1, 4.2))):
        e = empty("hang", (x, 2.4, 6.4)); tube("cord", [(0, 0, 0), (0, 0, z - 6.4 + .2)], .012, mat("ink"), e); cyl("cap", (0, 0, z - 6.4 + .15), .05, .12, mat("bark", .4), e); ball("bulb", (0, 0, z - 6.4), (.12, .12, .14), mat("FFDD9A", .3, 0, None, 7), e, 24); s.moves.append(lambda t, e=e, i=i: setattr(e, "rotation_euler", (.02 * sin(t * .9 + i), .035 * sin(t * 1.1 + i * 2), 0)))
    motes(s, 22, ((-4, 5), (-1, 3.5), (.8, 4)), .010, mat("FFF0C8", .5, 0, None, 3), R, .2)

def night(s):
    """Camp at night: moon, stars, fireflies and a flickering fire."""
    R = random.Random(7); s.blur = False; sky(s, [(0, "3A4F86"), (.51, "34508C"), (.60, "1D2F63"), (1, "0B1334")], .75); sun((48, -14, -42), 1.5, (.66, .78, 1), 4); area((-5, -7, 3.6), (0, 0, 1.4), 330, 3, (1, .74, .48)); area((4.5, 4.5, 5), (0, 0, 1.6), 380, 2, (.55, .75, 1))
    h = ground(mat("2F6B58", .95, 0, "ground"), .6, seed=3); ball("moon", (-7.5, 34, 13.5), 1.9, mat("FFF6DA", .9, 0, None, 1.7), None, 48); [ball("crater", (-7.5 + a, 32.2, 13.5 + b), (c, .1, c), mat("F0DFB4", .9, 0, None, 1.35), None, 20) for a, b, c in ((-.6, .5, .32), (.5, -.3, .42), (.1, .95, .2))]
    st = [(ball("star", (R.uniform(-26, 26), 36, R.uniform(6, 24)), R.uniform(.03, .085), mat("FFFFFF", .5, 0, None, 5), None, 8), R.uniform(0, 6)) for _ in range(90)]; s.moves.append(lambda t: [setattr(o, "scale", (.055 * (1 + .45 * sin(t * 2.2 + q)),) * 3) for o, q in st[:36]])
    for x, y, r, z, c in ((-13, 26, 10, 5.5, "26407A"), (6, 28, 12, 6.8, "2B4684"), (20, 26, 9, 5, "26407A")): ball("hill", (x, y, -1), (r, 3, z), mat(c, .95), None, 40)
    for x, y, k in ((-7.5, 7, 1.2), (-5.4, 9, 1), (7.8, 8, 1.25), (5.8, 10.5, 1.1), (-10.5, 9.5, 1.4), (10.8, 9.5, 1.3), (-2.8, 12, 1), (2.6, 13, 1.1), (0, 15, 1.2)):
        cyl("t", (x, y, .3 * k), .14 * k, .9 * k, mat("4A3A3A", .9)); [cyl("cone", (x, y, (1.15 + .85 * i) * k), (1.05 - .24 * i) * k, 1.25 * k, mat(("1F5A55", "24665E", "2B7268")[i], .9, 0, "clay"), r2=.05, n=28) for i in range(3)]
    tx, ty = -4.6, 3.4; mesh("tent", [(tx - 1.35, ty - .6, 0), (tx + 1.35, ty - .6, 0), (tx, ty - .6, 2.05), (tx - 1.35, ty + 1.7, 0), (tx + 1.35, ty + 1.7, 0), (tx, ty + 1.7, 2.05)], [(0, 2, 5, 3), (1, 4, 5, 2), (3, 5, 4)], mat("cinnamon", .8, 0, "cloth"), None, False).modifiers.new("s", "SOLIDIFY").thickness = .05
    mesh("inside", [(tx - 1.1, ty + .4, .02), (tx + 1.1, ty + .4, .02), (tx, ty + .4, 1.75)], [(0, 1, 2)], mat("FFC46B", .8, 0, None, 1.0), None, False); lamp((tx, ty, .8), 45, (1, .72, .4))
    fx, fy = 3.5, 1.9; [cyl("log", (fx, fy, .09), .075, .85, mat("bark", .9, 0, "bark"), rot=(pi / 2, 0, a)) for a in (.4, 1.45, 2.5)]; [ball("rock", (fx + .56 * cos(a), fy + .56 * sin(a), .06), (.15, .13, .11), mat("8C93A8", .9, 0, "clay"), None, 16) for a in [i * pi / 5 for i in range(10)]]
    fl = [(ball("flame", (fx + dx, fy + dy, z), (r, r, r * 2.1), mat(c, .5, 0, None, e), None, 20), z, r, q) for dx, dy, z, r, c, e, q in ((0, .02, .44, .20, "FF7A22", 6, 0), (.10, -.03, .36, .13, "FF9B2E", 7, 2), (-.11, -.03, .34, .12, "FF9B2E", 7, 4), (0, -.09, .32, .11, "FFE07A", 11, 1))]; L = lamp((fx, fy - .1, .75), 150, (1, .56, .22), .3)
    def fire(t):
        for o, z, r, q in fl: k = 1 + .16 * sin(t * 13 + q) + .10 * sin(t * 21 + q * 2); o.scale = (r * (2 - k), r * (2 - k), r * 2.1 * k); o.location.z = z + r * 1.4 * (k - 1); o.rotation_euler[1] = .14 * sin(t * 7 + q)
        L.data.energy = 150 * (1 + .14 * sin(t * 11) + .08 * sin(t * 23))
    s.moves.append(fire); tube("seat", [(1.9 + 2.6, 2.9, .22), (5.4, 2.3, .22)], .21, mat("bark", .9, 0, "bark")); motes(s, 30, ((-6, 6), (-1.5, 7), (.4, 3.2)), .026, mat("D8FF8A", .5, 0, None, 14), R, .4)
    for x, y, n, l in ((-6.6, 1.2, 6, 1.3), (6.8, 1.0, 6, 1.4), (-3, 5.6, 5, .9)): plant(x, y, n, l, ["2B7A5E", "1C6B4C"], R, s)

def studio(s):
    """A clean stage for explaining: soft colour, floating leaves, slow rings."""
    R = random.Random(1); sky(s, [(0, "FFF4DE"), (1, "FFFFFF")], .75); area((-5, -7, 6.5), (0, 0, 1.2), 820, 3.5, (1, .94, .85)); area((6.5, -5, 3.5), (0, 0, 1.2), 280, 5, (.82, .93, 1)); area((3, 4, 6.5), (0, 0, 1.4), 420, 2, (1, .88, .7))
    pr = [(-14, 0), (5, 0)] + [(5 + 3.5 * sin(a), 3.5 - 3.5 * cos(a)) for a in [i * pi / 32 for i in range(1, 17)]] + [(8.5, 22)]; mesh("sweep", [(x, y, z) for y, z in pr for x in (-40, 40)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)], mat("8FD3CC", .92))
    cyl("disc", (0, .6, .02), 4.3, .04, mat("FFF4DE", .8), n=96, bevel=.012); ring("edge", (0, .6, .04), 4.3, .035, mat("marigold", .5, .2), n=110)
    big = empty("big", (0, 8.1, 3.1)); ring("halo", (0, 0, 0), 3.3, .055, mat("FFF4DE", .8), big, (pi / 2, 0, 0), 96)
    for i in range(18): a = i * pi / 9; ball("dot", (3.9 * cos(a), 0, 3.9 * sin(a)), .075 if i % 3 else .15, mat(("FFF4DE", "marigold", "cinnamon")[i % 3], .7), big, 16)
    s.moves.append(lambda t: setattr(big, "rotation_euler", (0, t * .12, 0))); L = []
    for i in range(16):
        o = leaf("float", R.uniform(.35, .7), .11, .9, mat(R.choice(["leaf", "leafLight", "marigold", "teal"]), .55)); L.append((o, R.choice([-1, 1]) * R.uniform(3.4, 7), R.uniform(2, 6.5), R.uniform(.5, 5.6), R.uniform(0, 6)))
    s.moves.append(lambda t: [(setattr(o, "location", (x + .3 * sin(t * .5 + q), y, z + .35 * sin(t * .7 + q))), setattr(o, "rotation_euler", (t * .4 + q, .7 * sin(t * .5 + q), t * .3 + q))) for o, x, y, z, q in L])

BUILD = {"grove": grove, "meadow": meadow, "workshop": workshop, "night": night, "studio": studio}
