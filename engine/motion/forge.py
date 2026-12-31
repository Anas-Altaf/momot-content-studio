"""Makes the solid objects of a kit: real shapes, real materials, real light, rendered once with Cycles and then used as pictures. Runs on this computer.
usage: forge.py <jobs.json> <out folder>     jobs: [{"name": "bank", "col": "#3FB8DC", "parts": [["m", "M..."], ...] or null, "px": 640}]
An object is either modelled here by hand (MODELS) or built from the paths of its icon: any icon becomes a solid by itself."""
import json, math, pathlib, sys, bpy, bmesh
from PIL import Image
from mathutils import Quaternion, Vector
from svgelements import Path, Line, Move, Close
def rgb(h): return tuple(((int(h[i:i + 2], 16) / 255) + .055) ** 2.4 / 1.055 ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)) + (1,)
def rich(h):
    """The colour of a light: deeper than its name, because a bright line looks paler than it is."""
    r = rgb(h)[:3]; m = max(r); e = 1.25 if r[0] == m and r[1] > .3 * m else 2.2; return tuple(m * (v / m) ** e for v in r) + (1,)          # yellow must not turn orange
class Forge:
    def __init__(f, col, px, samples=48):
        bpy.ops.wm.read_factory_settings(use_empty=True); s = f.s = bpy.context.scene; f.col = col; f.mats = {}
        s.render.engine = "CYCLES"; c = s.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 6; c.use_denoising = True
        try: c.denoiser = "OPENIMAGEDENOISE"
        except TypeError: c.use_denoising = False; c.samples = samples * 3
        s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = px; s.render.threads_mode = "FIXED"; s.render.threads = 4; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
        w = s.world = bpy.data.worlds.new("w"); w.use_nodes = True; n = w.node_tree.nodes["Background"]; n.inputs[0].default_value = (.010, .012, .018, 1); n.inputs[1].default_value = 1
        cam = bpy.data.cameras.new("c"); cam.lens = 110; o = bpy.data.objects.new("c", cam); s.collection.objects.link(o); d = 3.75 * 110 / 36 * .96; a = math.radians(9); o.location = (0, -d * math.cos(a), d * math.sin(a)); o.rotation_euler = (math.radians(90) - a, 0, 0); cam.sensor_width = 36; s.camera = o; cam.lens = 110; cam.shift_y = 0
        f.light((-2.4, -3.0, 4.4), (3.4, 1.4), 330, (1, .96, .90)); f.light((3.9, -.6, 1.6), (.35, 3.8), 260, (.62, .80, 1)); f.light((-3.9, .7, .8), (.35, 3.8), 260, (.70, .84, 1)); f.light((0, 2.8, 3.2), (4.5, .4), 300, (.9, .95, 1))
        f.light((-1.5, -6.5, -1.3), (.9, 6), 95, (.80, .88, 1), turn=34); f.light((.5, -6.5, -1.5), (.18, 6), 46, (.85, .92, 1), turn=34)          # two slanted cards in front: the sheen that runs over flat faces
    def light(f, at, size, power, col, turn=0):
        l = bpy.data.lights.new("l", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = power; l.color = col; o = bpy.data.objects.new("l", l); o.location = at; q = (-Vector(at)).to_track_quat("-Z", "Y"); o.rotation_euler = (q @ Quaternion((0, 0, 1), math.radians(turn))).to_euler(); f.s.collection.objects.link(o)
    def mat(f, kind):
        """metal: dark anodised · stone: pale honed · glass: black gloss · gold · glow: the colour of its owner, lit · dim: the same, hardly lit"""
        if kind in f.mats: return f.mats[kind]
        m = f.mats[kind] = bpy.data.materials.new(kind); m.use_nodes = True; T = m.node_tree; b = T.nodes["Principled BSDF"]; I = b.inputs
        def put(col, metal, rough, coat=0): I["Base Color"].default_value = col; I["Metallic"].default_value = metal; I["Roughness"].default_value = rough; I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .08
        def texture(scale, bump, r0, r1, stretch=(1, 1, 1)):          # fine grain in roughness and surface, so light breaks up as on a real thing
            co, mp, no, ra, bu = (T.nodes.new("ShaderNode" + q) for q in ("TexCoord", "Mapping", "TexNoise", "MapRange", "Bump")); mp.inputs["Scale"].default_value = stretch; no.inputs["Scale"].default_value = scale; no.inputs["Detail"].default_value = 8; ra.inputs["To Min"].default_value, ra.inputs["To Max"].default_value = r0, r1; bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = .01
            T.links.new(co.outputs["Object"], mp.inputs[0]); T.links.new(mp.outputs[0], no.inputs["Vector"]); T.links.new(no.outputs[0], ra.inputs[0]); T.links.new(ra.outputs[0], I["Roughness"]); T.links.new(no.outputs[0], bu.inputs["Height"]); T.links.new(bu.outputs[0], I["Normal"])
        if kind == "metal": put((.085, .092, .112, 1), .95, .34, .3); texture(7, .05, .22, .36, (1, 1, 22))
        elif kind == "steel": put((.42, .45, .50, 1), 1, .25); texture(10, .06, .18, .34, (14, 1, 1))
        elif kind == "stone": put((.115, .125, .150, 1), .15, .42, .35); texture(30, .22, .30, .58)
        elif kind == "glass": put((.004, .005, .008, 1), 0, .06, 1)
        elif kind == "gold": put(tuple(v ** .8 for v in rgb(f.col)[:3]) + (1,), 1, .22); texture(14, .04, .16, .30)
        elif kind == "screen": put((.004, .006, .010, 1), 0, .62); I["Emission Color"].default_value = rich(f.col); I["Emission Strength"].default_value = .035
        elif kind == "cash": put((.95, .52, .12, 1), .2, .45)
        elif kind == "tube": put(rgb(f.col), 0, .25, .6); I["Emission Color"].default_value = rich(f.col); I["Emission Strength"].default_value = .75
        elif kind == "warm": put((0, 0, 0, 1), 0, .4); I["Emission Color"].default_value = (1, .40, .10, 1); I["Emission Strength"].default_value = 1.05
        elif kind in ("glow", "dim"): put((0, 0, 0, 1), 0, .4); I["Emission Color"].default_value = rich(f.col); I["Emission Strength"].default_value = 2.6 if kind == "glow" else .6
        return m
    def add(f, me, kind, at=(0, 0, 0), bevel=0, seg=3, smooth=True):
        o = bpy.data.objects.new("o", me); o.location = at; f.s.collection.objects.link(o); me.materials.append(f.mat(kind))
        if smooth: [setattr(p, "use_smooth", True) for p in me.polygons]
        if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"; b.harden_normals = True
        elif smooth: o.modifiers.new("e", "WEIGHTED_NORMAL").keep_sharp = True
        return o
    def box(f, x, y, z, w, d, h, kind, bevel=.012, taper=1):
        """Centre x, front y, bottom z."""
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); [setattr(v, "co", Vector((v.co.x * w * (taper if v.co.z > 0 else 1), v.co.y * d * (taper if v.co.z > 0 else 1), v.co.z * h))) for v in b.verts]; me = bpy.data.meshes.new("b"); b.to_mesh(me); b.free(); return f.add(me, kind, (x, y + d / 2, z + h / 2), bevel)
    def turned(f, x, y, z, profile, kind, n=48, flutes=0):
        """A lathed thing. profile: [(radius, height), ...]"""
        n = flutes * 6 if flutes else n; V, F = [], []
        for r, h in profile:
            for i in range(n): a = 2 * math.pi * i / n; q = r * (1 - (.10 * max(0, math.cos(a * flutes)) ** .7 if flutes and .15 < h / profile[-1][1] < .85 else 0)); V.append((q * math.cos(a), q * math.sin(a), h))
        for j in range(len(profile) - 1):
            for i in range(n): k = (i + 1) % n; F.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
        F += [tuple(range(n))[::-1], tuple((len(profile) - 1) * n + i for i in range(n))]; me = bpy.data.meshes.new("t"); me.from_pydata(V, [], F); o = f.add(me, kind, (x, y, z), 0, smooth=False); [setattr(p, "use_smooth", len(p.vertices) == 4) for p in me.polygons]; return o
    def outline(f, d, step=.8):
        """An svg path on the 100 grid as closed or open runs of points, in the space of the object: 100 = 3.2"""
        out = []
        for sub in Path(d).as_subpaths():
            sub = Path(sub); run = []; shut = False
            for g in sub:
                if isinstance(g, Move): run.append(g.end); continue
                if isinstance(g, Close): shut = True
                if g.start is None or g.end is None: continue
                n = 1 if isinstance(g, (Line, Close)) else max(4, int(g.length() / step)); run += [g.point(i / n) for i in range(1, n + 1)]
            pts = []
            for q in run:
                v = ((q.x - 50) * .032, (50 - q.y) * .032)
                if not pts or math.dist(v, pts[-1]) > 1e-4: pts.append(v)
            if len(pts) > 2 and math.dist(pts[0], pts[-1]) < 2e-3: shut = True; pts.pop()
            out.append((pts, shut))
        return out
    def curve(f, runs, kind, y, depth=0, bevel=0, tube=0):
        c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D" if tube else "2D"; c.bevel_resolution = 5
        if tube: c.bevel_depth = tube
        else: c.fill_mode = "BOTH"; c.extrude = max(.001, depth / 2 - bevel); c.bevel_depth = bevel; c.offset = -bevel
        for pts, shut in runs: s = c.splines.new("POLY"); s.points.add(len(pts) - 1); [setattr(p, "co", (*q, 0, 1)) for p, q in zip(s.points, pts)]; s.use_cyclic_u = shut or not tube; [setattr(p, "radius", 1) for p in s.points]
        o = bpy.data.objects.new("c", c); o.rotation_euler = (math.radians(90), 0, 0); o.location = (0, y + (0 if tube else depth / 2), 0); f.s.collection.objects.link(o); c.materials.append(f.mat(kind)); return o
    def icon(f, parts):
        """Any icon as a solid: bodies of dark metal with a lit line laid into the edge, panes of black glass, accents that glow."""
        y = -.18; front = 0
        for n, (q, d, *w) in enumerate(parts):
            if q == "s" and not any(p[0] == "m" for p in parts[:n]): f.curve(f.outline(d), "metal", y + .16, .40, .05); f.curve(f.outline(d), "dim", y + .156, tube=.022); f.plate(f.outline(d), y + .16); continue          # something standing behind
            R = f.outline(d); w = (w[0] if w else 6) * .032
            if q == "m": f.curve(R, "metal", y - front * .10, .52 + front * .10, .05); f.curve(R, "glow", y - front * .10 - .004, tube=.024); f.plate(R, y - front * .10); front += 1 if front < 3 else 0
            elif q == "s": f.curve(R, "glass", y - front * .10 - .02, .12, .02); f.curve(R, "dim", y - front * .10 - .026, tube=.014)
            elif q == "a": [f.curve([one], "glow", y - front * .10 - .05 - .002 * i, .12, .02) for i, one in enumerate(R)]
            elif q == "h": f.curve(R, "glass", y - front * .10 - .01, .05, .01); f.curve(R, "glow", y - front * .10 - .02, tube=.02)
            elif q == "w": f.curve(R, "steel", y + .16, tube=w * .5)
            else: f.curve(R, "glow", y - front * .10 - .05, tube=max(.03, w * .30))
    def plate(f, R, y):
        """A second, thinner plate on the face, a little smaller: the step catches the light."""
        R = [(p, c) for p, c in R if c and max(max(q[0] for q in p) - min(q[0] for q in p), 0) > .5 and max(q[1] for q in p) - min(q[1] for q in p) > .5]
        if R: o = f.curve(R, "metal", y - .035, .06, .018); o.data.offset = -.085
    def turn(f, deg):
        e = bpy.data.objects.new("e", None); f.s.collection.objects.link(e)
        for o in list(f.s.objects):
            if o != e and o.type in ("MESH", "CURVE", "EMPTY") and not o.parent: o.parent = e
        e.rotation_euler = (0, 0, math.radians(deg))
    def shoot(f, out): f.s.render.filepath = str(out); f.s.render.image_settings.file_format = "PNG"; f.s.render.image_settings.color_mode = "RGBA"; bpy.ops.render.render(write_still=True)
# ---------- by hand, where the detail is worth it
def bank(f):
    z = -1.46
    for w, d, h in ((3.10, 1.5, .13), (2.88, 1.36, .13), (2.66, 1.22, .13)): f.box(0, -.30 - d / 2 + .6, z, w, d, h, "stone", .018); z += h
    f.box(0, -.31 - .75 + .598, -1.36, 3.0, .01, .016, "glow", 0)
    top = z + 1.42
    for i in range(6):
        x = -1.08 + i * .432; f.box(x, -.34, z, .32, .32, .07, "stone", .012); f.turned(x, -.18, z + .07, [(.145, 0), (.145, .03), (.125, .05), (.118, .08), (.104, 1.16), (.112, 1.19), (.14, 1.22), (.14, 1.25)], "stone", flutes=16); f.box(x, -.35, z + 1.32, .33, .33, .10, "stone", .012)
    f.box(0, .30, z, 2.4, .2, 1.42, "stone", .01); f.box(0, .25, z, .62, .06, 1.12, "warm", .01); [f.box(x, .20, z, .02, .05, 1.12, "metal", 0) for x in (-.2, 0, .2)]; [f.box(0, .20, z + h, .62, .05, .02, "metal", 0) for h in (.36, .74)]
    for x in (-.32, .32): f.box(x, .15, z, .022, .04, 1.14, "glow", 0)
    f.box(0, .15, z + 1.13, .66, .04, .022, "glow", 0); pass
    for x in (-.86, .86): f.box(x, .24, z + .25, .34, .05, .85, "warm", .01); [f.box(x + q, .20, z + .25, .016, .05, .85, "metal", 0) for q in (-.17, 0, .17)]; [f.box(x, .20, z + h, .36, .05, .016, "metal", 0) for h in (.25, .53, .81, 1.09)]
    f.box(0, -.38, top, 2.72, .85, .16, "stone", .016); f.box(0, -.425, top + .16, 2.86, .93, .07, "stone", .014)
    for i in range(26): f.box(-1.31 + i * .1048, -.415, top + .10, .055, .05, .06, "stone", .006)
    f.box(0, -.386, top + .045, 2.60, .01, .022, "glow", 0)
    b = top + .23; tri = [(-1.45, b), (1.45, b), (0, b + .66)]; inn = [(-1.16, b + .07), (1.16, b + .07), (0, b + .57)]; f.curve([(tri, True)], "stone", -.44, .92, .02); f.curve([(inn, True)], "metal", -.452, .05, .008); f.curve([(inn, True)], "glow", -.462, tube=.013)
    o = f.turned(0, -.46, b + .25, [(.125, -.02), (.125, .015), (.105, .03), (.09, .03)], "gold"); o.rotation_euler = (math.radians(90), 0, 0)
def gold(f):
    """A cast bar, lying a little towards us, its mark pressed in."""
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); [setattr(v, "co", Vector((v.co.x * (3.0 if v.co.z < 0 else 2.6), v.co.y * (1.7 if v.co.z < 0 else 1.32), v.co.z * .86))) for v in b.verts]; me = bpy.data.meshes.new("g"); b.to_mesh(me); b.free(); o = f.add(me, "gold", (0, 0, 0), .10, 6); o.rotation_euler = (math.radians(52), 0, math.radians(0))
    e = bpy.data.objects.new("e", None); f.s.collection.objects.link(e); e.rotation_euler = (math.radians(52), 0, 0)
    for w, h, k, z in ((2.1, .86, "gold", .425), (1.9, .68, "gold", .43)): q = f.box(0, 0, 0, w, h, .02, k, .01); q.location = (0, 0, z); q.parent = e
def atm(f):
    """A cash machine in a wall: lit screen, keys, a slot with notes coming out."""
    f.box(0, -.10, -1.5, 2.3, .7, 3.0, "metal", .07); f.box(0, -.16, -1.36, 2.02, .1, 2.72, "stone", .05); f.box(0, -.21, .28, 1.62, .1, .98, "metal", .04); f.box(0, -.235, .36, 1.44, .06, .82, "dim", .02)
    for x, y, w in ((-.36, .92, .54), (-.24, .74, .78), (-.42, .56, .42)): f.box(x, -.25, y, w, .02, .055, "glow", 0)
    f.box(.44, -.25, .52, .30, .02, .30, "glow", .01)
    for i in range(3):
        for j in range(4): f.box(-.56 + i * .21, -.30, -.06 - j * .155, .16, .12, .11, "steel", .02)
    f.box(.42, -.26, -.16, .62, .12, .10, "metal", .02); f.box(.42, -.275, -.125, .50, .02, .03, "glow", 0)
    f.box(0, -.27, -1.02, 1.36, .16, .20, "steel", .03); f.box(0, -.285, -.955, 1.18, .02, .07, "glass", 0)
    for i in range(3): o = f.box(0, -.62 - i * .015, -.945 + i * .022, 1.02, .40, .014, "cash", .004); o.rotation_euler = (math.radians(-9), 0, 0)
def pillars(f):
    """A bank front with ten columns, seen from straight ahead. In its own colour the columns are lit from inside; in white they are stone: show a share of ten by laying one over the other."""
    lit = f.col.upper() != "#F4F4F1"; z = -1.28
    for w, h in ((3.2, .11), (3.06, .11)): f.box(0, -.42, z, w, 1.1, h, "stone", .016); z += h
    for i in range(10):
        x = -1.35 + i * .30; f.box(x, -.30, z, .24, .28, .06, "stone", .01); f.turned(x, -.16, z + .06, [(.105, 0), (.105, .03), (.09, .05), (.085, .08), (.075, 1.18), (.08, 1.21), (.10, 1.24), (.10, 1.27)], "tube" if lit else "stone", flutes=0 if lit else 14, n=36); f.box(x, -.31, z + 1.33, .25, .29, .08, "stone", .01)
    f.box(0, .16, z, 2.96, .2, 1.42, "metal", .01); top = z + 1.41; f.box(0, -.36, top, 3.06, .8, .15, "stone", .014); f.box(0, -.40, top + .15, 3.18, .88, .06, "stone", .012)
    for i in range(30): f.box(-1.47 + i * .1014, -.385, top + .095, .05, .05, .05, "stone", .005)
    b = top + .21; f.curve([([(-1.6, b), (1.6, b), (0, b + .72)], True)], "stone", -.41, .85, .02); f.curve([([(-1.28, b + .07), (1.28, b + .07), (0, b + .62)], True)], "metal", -.422, .05, .008); f.curve([([(-1.28, b + .07), (1.28, b + .07), (0, b + .62)], True)], "glow", -.432, tube=.011)
def phone(f):
    """A phone of today: thin steel frame, a screen that is on, so that words can stand on it."""
    def slab(w, h, q): return [([(sx * (w / 2 - q) + q * math.cos(a), sy * (h / 2 - q) + q * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + d) for d in range(0, 91, 9)]], True)]
    f.curve(slab(1.52, 3.14, .27), "metal", -.12, .24, .035); f.curve(slab(1.50, 3.12, .26), "glow", -.124, tube=.016); f.curve(slab(1.40, 3.02, .21), "screen", -.135, .02, .004); f.curve([([(x, y + 1.36) for x, y in slab(.42, .115, .057)[0][0]], True)], "glass", -.15, .02, .004)
    for y, h in ((.62, .22), (.30, .22)): f.box(-.775, -.05, y, .03, .10, h, "steel", .01)
    f.box(.775, -.05, .34, .03, .10, .40, "steel", .01)
MODELS = {"phone": phone, "bank": bank, "gold": gold, "atm": atm, "pillars": pillars}
if __name__ == "__main__":
    import time; out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    for j in json.loads(pathlib.Path(sys.argv[1]).read_text()):
        t = time.time(); f = Forge(j["col"], j.get("px", 640), j.get("samples", 48)); MODELS[j["name"]](f) if j["name"] in MODELS and not j.get("flat") else f.icon(j["parts"]); f.turn(j.get("turn", 0 if j["name"] in ("pillars", "store", "atm", "scanner", "phone", "screen") else -16)); name = f"{j['name']}-{j['col'][1:].upper()}"; f.shoot(out / f"{name}.png"); im = Image.open(out / f"{name}.png"); box = im.getchannel("A").point(lambda v: 255 * (v > 24)).getbbox() or (0, 0, *im.size); im.save(out / f"{name}.webp", quality=92, method=4); (out / f"{name}.png").unlink(); I = out / "index.json"; D = json.loads(I.read_text()) if I.exists() else {}; D[name] = [round(v / im.width, 4) for v in box]; I.write_text(json.dumps(D, indent=0, sort_keys=True)); print(f"MADE {j['name']} {time.time() - t:.1f}s", flush=True)
