"""Building blocks shared by every character and theme: materials, shapes, bending limbs, eyes, mouths."""
import bpy, bmesh, json, math, pathlib
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

ROOT = pathlib.Path(__file__).resolve().parents[1]
THEME, C = {}, {}
def use_theme(path):
    """Load a theme's values. Call before building anything."""
    THEME.clear(); THEME.update(json.loads((pathlib.Path(path) / "theme.json").read_text())); C.clear(); C.update({"mouth": "5A1420", "tongue": "F07A7F"}); C.update(THEME["color"]); return THEME
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
smooth = lambda x: (lambda k: k * k * (3 - 2 * k))(clamp(x))


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


def visible(o, on):
    """Show or hide. Blender skips hidden objects when things move, so a change must also refresh the object."""
    if o.hide_render == bool(on): o.hide_render = not on; o.update_tag(refresh={"OBJECT", "DATA"} if o.data else {"OBJECT"})

_mats, _meshes = {}, {}
def reset(): _mats.clear(); _meshes.clear()

def mat(color, rough=.55, coat=0.0, tex=None, emit=0.0, soft=0.0):
    """color: a theme name or a hex value. tex: cloth, clay, feather, wood, bark, ground or shell gives a real surface."""
    key = (color, rough, coat, tex, emit, soft)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(f"{color}-{tex}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]
    c = lin(C.get(color, color)); p.inputs["Base Color"].default_value = c; p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat
    if soft: p.inputs["Subsurface Weight"].default_value = soft; p.inputs["Subsurface Scale"].default_value = .06; p.inputs["Subsurface Radius"].default_value = (1, .35, .2)
    if emit: p.inputs["Emission Color"].default_value = c; p.inputs["Emission Strength"].default_value = emit
    if tex:
        scale, stretch, bump, vary = {"cloth": (95, (1, 1, 1), .10, .10), "clay": (9, (1, 1, 1), .05, .06), "feather": (26, (1, 1, .35), .22, .22), "wood": (5, (1, 1, 9), .10, .38),
                                      "bark": (6, (2.2, 2.2, .5), .6, .45), "ground": (1.6, (1, 1, 1), .25, .16), "shell": (3.2, (1, 1, 1), .5, .5)}[tex]
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; L.new(tc.outputs["Object"], mp.inputs["Vector"])
        if tex == "shell":
            t = N.new("ShaderNodeTexVoronoi"); t.feature = "DISTANCE_TO_EDGE"; t.inputs["Scale"].default_value = scale; fac = t.outputs["Distance"]
        else:
            t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 3; fac = t.outputs["Fac"]
        L.new(mp.outputs["Vector"], t.inputs["Vector"])
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; lo, hi = ((.02, .16) if tex == "shell" else (.34, .66)); e[0].position, e[1].position = lo, hi
        e[0].color = tuple(x * (1 - vary) for x in c[:3]) + (1,); e[1].color = tuple(min(1, x * (1 + vary * .35)) for x in c[:3]) + (1,)
        L.new(fac, r.inputs["Fac"]); L.new(r.outputs["Color"], p.inputs["Base Color"])
        b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .05; L.new(fac if tex != "shell" else r.outputs["Color"], b.inputs["Height"]); L.new(b.outputs["Normal"], p.inputs["Normal"])
    if tex == "ground":
        lp, mx = N.new("ShaderNodeLightPath"), N.new("ShaderNodeMix"); mx.data_type = "RGBA"; g = sum(c[:3]) / 3; mx.inputs[7].default_value = (g * 1.15, g * .95, g * .72, 1); src = p.inputs["Base Color"].links[0].from_socket; L.new(lp.outputs["Is Diffuse Ray"], mx.inputs[0]); L.new(src, mx.inputs[6]); L.new(mx.outputs[2], p.inputs["Base Color"])
    _mats[key] = m; return m


# ---------- shapes
def link(o, parent=None): bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def empty(name, loc=(0, 0, 0), parent=None): o = link(bpy.data.objects.new(name, None), parent); o.location = loc; return o

def mesh(name, v, f, m, parent=None, smooth_=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], f); me.materials.append(m)
    if smooth_: me.shade_smooth()
    return link(bpy.data.objects.new(name, me), parent)

def _sphere(m, seg):
    k = (m.name, seg)
    if k not in _meshes:
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg // 2, radius=1); me = bpy.data.meshes.new("ball"); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(m); _meshes[k] = me
    return _meshes[k]
def ball(name, loc, scale, m, parent=None, seg=40, rot=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, _sphere(m, seg)), parent); o.location = loc; o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; o.rotation_euler = rot; return o

def box(name, loc, size, m, parent=None, bevel=.03, rot=(0, 0, 0), seg=3):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts)
    if bevel: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(bevel, min(size) * .49), segments=seg, profile=.5, affect="EDGES")
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(m); me.shade_smooth() if bevel > .08 else None
    o = link(bpy.data.objects.new(name, me), parent); o.location = loc; o.rotation_euler = rot; return o

def loft(name, rings, m, parent=None, n=40, power=2.0, axis="Z", caps=True):
    """rings: (z, rx, ry) or (z, rx, ry, dx, dy). power above 2 squares the section."""
    v, f = [], []
    for r in rings:
        z, rx, ry = r[:3]; dx, dy = (r[3], r[4]) if len(r) > 3 else (0, 0)
        for j in range(n):
            a = 2 * pi * j / n; c, s = cos(a), sin(a); e = 2 / power; v.append((dx + rx * math.copysign(abs(c) ** e, c), dy + ry * math.copysign(abs(s) ** e, s), z))
    for i in range(len(rings) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f.append((a, b, b + n, a + n))
    if caps: f += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return mesh(name, v, f, m, parent)

def smooth_rings(keys, k=7):
    """Catmull-Rom through a few key rings, so a profile needs only a handful of numbers."""
    P = [keys[0]] + list(keys) + [keys[-1]]; out = []
    for i in range(1, len(P) - 2):
        for j in range(k):
            t = j / k; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*P[i - 1:i + 3])))
    return out + [tuple(keys[-1])]

def cyl(name, loc, r, h, m, parent=None, r2=None, n=40, rot=(0, 0, 0), bevel=.02):
    r2 = r if r2 is None else r2; b = min(bevel, h * .3, r * .5, max(r2, .02) * .5)
    o = loft(name, [(-h / 2, r - b, r - b), (-h / 2 + b * .3, r - b * .3, r - b * .3), (-h / 2 + b, r, r), (h / 2 - b, r2, r2), (h / 2 - b * .3, r2 - b * .3, r2 - b * .3), (h / 2, r2 - b, r2 - b)], m, parent, n)
    o.location = loc; o.rotation_euler = rot; return o

def ring(name, loc, R, r, m, parent=None, rot=(0, 0, 0), n=48, k=10):
    v = [((R + r * cos(2 * pi * j / k)) * cos(2 * pi * i / n), (R + r * cos(2 * pi * j / k)) * sin(2 * pi * i / n), r * sin(2 * pi * j / k)) for i in range(n) for j in range(k)]
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]
    o = mesh(name, v, f, m, parent); o.location = loc; o.rotation_euler = rot; return o

def leaf(name, length, width, bend, m, parent=None, n=12):
    """A leaf blade along +Z, folded at the midrib, bending towards -Y."""
    v, f = [], []
    for i in range(n + 1):
        t = i / n; w = width * sin(pi * t ** .75) * (1 - .25 * t) + .003; a = max(bend, .01) * t; y, z = -length * (1 - cos(a)) / max(bend, .01), length * sin(a) / max(bend, .01)
        v += [(-w, y - w * .28, z), (0, y, z), (w, y - w * .28, z)]
    for i in range(n):
        for k in (0, 1): a = 3 * i + k; f.append((a, a + 1, a + 4, a + 3))
    return mesh(name, v, f, m, parent)


class Limb:
    """A tapered tube through any points. It bends smoothly, so elbows and knees have no seams."""
    def __init__(self, name, n, r, m, parent=None, radii=None, res=10):
        c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; c.resolution_u = res; c.use_fill_caps = True
        self.s = c.splines.new("BEZIER"); self.s.bezier_points.add(n - 1); c.materials.append(m)
        for i, p in enumerate(self.s.bezier_points): p.handle_left_type = p.handle_right_type = "AUTO"; p.radius = radii[i] if radii else 1
        self.o = link(bpy.data.objects.new(name, c), parent)
    def set(self, *pts):
        for p, q in zip(self.s.bezier_points, pts): p.co = q
        self.o.data.update_tag(); return self
def tube(name, pts, r, m, parent=None, radii=None): return Limb(name, len(pts), r, m, parent, radii).set(*pts).o

def ik(a, c, l1, l2, pole):
    """Two-bone reach from a towards c. Returns the joint and the reachable end."""
    a, c = Vector(a), Vector(c); d = c - a; L = clamp(d.length, abs(l1 - l2) + .02, (l1 + l2) * .995); u = d.normalized() if d.length > 1e-5 else Vector((0, 0, -1))
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); p = Vector(pole); p = p - u * p.dot(u); p = p.normalized() if p.length > 1e-4 else Vector((0, 1, 0))
    return a + u * x + p * math.sqrt(max(0, l1 * l1 - x * x)), a + u * L


# ---------- faces
class Face:
    """A head surface that features can sit on."""
    def __init__(self, head_obj): dg = bpy.context.evaluated_depsgraph_get(); me = head_obj.data; self.t = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons]); self.o = head_obj
    def at(self, x, z, out=0.0):
        h, n, _, _ = self.t.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
        if h is None: h, n, _, _ = self.t.find_nearest(Vector((x, -.4, z)))
        if n.y > 0: n = -n
        return h + n * out, n

def _cap(name, R, ang, m, parent, n=28, k=8):
    v = [(0, -R, 0)]; f = []
    for i in range(1, k + 1):
        a = ang * i / k; v += [(R * sin(a) * cos(2 * pi * j / n), -R * cos(a), R * sin(a) * sin(2 * pi * j / n)) for j in range(n)]
    f += [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
    for i in range(k - 1): f += [(1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n) for j in range(n)]
    return mesh(name, v, f, m, parent)

class Eye:
    """A real eyeball that turns, with upper and lower lids that close over it."""
    def __init__(self, parent, loc, r, iris, lid, turn=0.0, iris_ang=.60, lash=True, lift=0):
        self.lift = lift
        self.e = empty("eye", loc, parent); self.e.rotation_euler[2] = turn; W = mat("FDFDFB", .12, 1.0)
        ball("white", (0, 0, 0), r, W, self.e, 36); self.g = empty("gaze", (0, 0, 0), self.e)
        _cap("rim", r * 1.004, iris_ang, mat("0E1116", .2, 1.0), self.g); _cap("iris", r * 1.010, iris_ang * .88, mat(iris, .2, 1.0), self.g); _cap("pupil", r * 1.016, iris_ang * .52, mat("07090C", .1, 1.0), self.g)
        for x, z, s in ((.26, .30, .13), (-.2, -.22, .06)): ball("glint", (r * x, -r * .97, r * z), (r * s, r * .06, r * s), mat("FFFFFF", .1, 0, None, 1.2), self.e, 14)
        self.u, self.l = empty("ulid", (0, 0, 0), self.e), empty("llid", (0, 0, 0), self.e)
        _cap("u", r * 1.075, pi / 2, lid, self.u, 36, 12); _cap("l", r * 1.06, pi / 2, lid, self.l, 36, 12)
        if lash: ring("lash", (0, 0, 0), r * 1.085, r * .055, mat("20151A", .5), self.u, (pi / 2, 0, 0), 48, 6)
    def set(self, look, blink, squint, wide):
        self.g.rotation_euler = (rad(18 * look[1]) * -1, 0, rad(26 * look[0])); b = clamp(blink)
        up = (40 + self.lift + 22 * wide - 16 * squint + 9 * look[1]) * (1 - b) + -26 * b; lo = (-52 + 30 * squint) * (1 - b) + -30 * b
        self.u.rotation_euler = (rad(-(up + 90)), 0, 0); self.l.rotation_euler = (rad(-(lo - 90)), 0, 0)

class Mouth:
    """A mouth that lies on the face: lips, dark inside, teeth and tongue."""
    NU, NV = 19, 5
    def __init__(self, face, z, parent, w=.13, lip="8A3B34", teeth=True, lipmat=None, thick=1.0):
        self.f, self.z, self.w = face, z, w; faces = [(i * self.NV + j, (i + 1) * self.NV + j, (i + 1) * self.NV + j + 1, i * self.NV + j + 1) for i in range(self.NU - 1) for j in range(self.NV - 1)]
        mk = lambda n, m: mesh(n, [(0, 0, 0)] * (self.NU * self.NV), faces, m, parent)
        self.inn, self.tee, self.ton = mk("inside", mat("mouth", .6)), mk("teeth", mat("FFFDF6", .25)) if teeth else None, mk("tongue", mat("tongue", .4))
        c = bpy.data.curves.new("lips", "CURVE"); c.dimensions = "3D"; c.bevel_depth = w * .075 * thick; c.bevel_resolution = 3; c.materials.append(lipmat or mat(lip, .45)); self.s = c.splines.new("POLY"); self.s.points.add(self.NU * 2 - 3); self.s.use_cyclic_u = True; self.lips = link(bpy.data.objects.new("lips", c), parent)
    def set(self, open_, wide, smile):
        w = self.w * (wide + .16 * max(smile, 0) * (1 - .5 * open_)); h = self.w * 1.35 * open_; us = [-1 + 2 * i / (self.NU - 1) for i in range(self.NU)]
        bow = lambda u: self.w * .62 * smile * (u * u - .45); arc = lambda u: math.sqrt(max(0, 1 - u * u)) ** 1.2
        top = lambda u: self.z + bow(u) + .30 * h * arc(u); bot = lambda u: self.z + bow(u) - .70 * h * arc(u)
        def fill(o, lo, hi, inset, out):
            co = []
            for u in us:
                a, b = lo(u * inset), hi(u * inset); b = max(a, b)
                for j in range(self.NV): co += self.f.at(w * u * inset, a + (b - a) * j / (self.NV - 1), out)[0][:]
            o.data.vertices.foreach_set("co", co); o.data.update()
        show = h > self.w * .06
        for o in (self.inn, self.tee, self.ton):
            if o: visible(o, show)
        if show:
            fill(self.inn, bot, top, .99, .004)
            if self.tee: th = min(.30 * h, self.w * .24); visible(self.tee, h >= self.w * .22); fill(self.tee, lambda u: max(bot(u), top(u) - th), top, .86, .008)
            fill(self.ton, bot, lambda u: bot(u) + .34 * h * arc(u), .66, .007)
        loop = [(w * u, top(u)) for u in us] + [(w * u, bot(u)) for u in us[-2:0:-1]]
        for p, (x, z) in zip(self.s.points, loop): p.co = (*self.f.at(x, z, .006)[0], 1)
        self.lips.data.update_tag()

def patch(face, cx, cz, w, h, m, parent, out=.006, power=2.0, rot=0.0, n=40, k=8):
    """A soft-edged shape lying on a surface: blush, pocket, belly, screen."""
    v, f = [face.at(cx, cz, out)[0]], []
    for i in range(1, k + 1):
        for j in range(n):
            a = 2 * pi * j / n; e = 2 / power; x, z = w * math.copysign(abs(cos(a)) ** e, cos(a)) * i / k, h * math.copysign(abs(sin(a)) ** e, sin(a)) * i / k
            v.append(face.at(cx + x * cos(rot) - z * sin(rot), cz + x * sin(rot) + z * cos(rot), out if i < k else -.012)[0])
    f += [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)]
    for i in range(k - 1): f += [(1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i + 1) * n + (j + 1) % n, 1 + (i + 1) * n + j) for j in range(n)]
    return mesh("patch", v, f, m, parent)
