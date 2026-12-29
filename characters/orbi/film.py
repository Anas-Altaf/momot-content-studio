from rig import *

def paint_(name, col, rough=.22, coat=1.0, speck=.05):
    """Car-paint finish with the faint unevenness real plastic has."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Base Color"].default_value = lin(col); p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .06; tc = N.new("ShaderNodeTexCoord"); t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 7; t.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], t.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = rough - speck; r.inputs["To Max"].default_value = rough + speck * 2; L.new(t.outputs[0], r.inputs["Value"]); L.new(r.outputs[0], p.inputs["Roughness"]); return m

class Glow:
    def __init__(self, face, x, z, parent, m): self.f, self.x, self.z = face, x, z; self.o = ball("eye", (0, 0, 0), .05, m, parent, 36)
    def set(self, look, blink, squint, wide): self.o.location = self.f.at(self.x + .050 * look[0], self.z + .036 * look[1], .012)[0]; self.o.scale = (.056 + .014 * squint + .006 * wide, .013, max(.007, (.080 + .020 * wide) * (1 - .52 * squint) * (1 - clamp(blink))))
class Shift:
    def __init__(self, f, d): self.f, self.d = f, d
    def at(self, x, z, out=0): return self.f.at(x, z, out + self.d)

class Model(Persona):
    """Orbi: a small hovering robot in white gloss and blue, with a lit screen for a face."""
    travel = "glide"; hipZ, hipX = .74, .12; shoulder = (.315, 0, .37); arm1, arm2 = .285, .275; neck = (0, 0, .64)
    def build(self):
        W, B_, D, G = paint_("shell", "F4F5F6"), paint_("blue", "2F7FD6", .24), paint_("dark", "23292F", .38, .2, .08), mat("35D8F2", .3, 0, None, 2.2); O = mat("FFB627", .3, 0, None, 4.0); S = mat("9AA3AB", .22, .3)
        self.torso = loft("shell", smooth_rings([(-.18, .10, .09), (-.125, .19, .165), (.02, .275, .235), (.22, .30, .245), (.39, .245, .20), (.49, .125, .11)], 10), W, self.chest, 96, 2.5); F = Face(self.torso)
        for z, R_ in ((-.055, .240), (.375, .252)): r = ring("seam", (0, 0, z), R_, .0055, D, self.chest, n=96); r.scale = (1.0, .83, 1)
        b = ring("belt", (0, 0, .05), .283, .019, B_, self.chest, n=96); b.scale = (1.0, .855, 1); patch(F, 0, .235, .112, .112, D, self.chest, .008); patch(F, 0, .235, .098, .098, B_, self.chest, .015); self.core = patch(F, 0, .235, .058, .058, G, self.chest, .024)
        for i in range(4): a = -.36 + i * .036; q = F.at(.175, .12 + i * .030, .006)[0]; tube("vent", [F.at(.150, .12 + i * .030, .003)[0], q, F.at(.205, .12 + i * .030, .003)[0]], .0065, D, self.chest)
        cyl("nozzle", (0, 0, -.21), .088, .10, D, self.chest, .125, n=64); ring("nozring", (0, 0, -.168), .122, .010, S, self.chest, n=64); self.jet = ring("jet", (0, 0, -.285), .10, .015, G, self.chest, n=64); self.jet2 = ring("jet2", (0, 0, -.365), .07, .010, G, self.chest, n=64)
        tube("neck", [(0, 0, .43), (0, 0, .68)], .058, D, self.chest); [ring("rib", (0, 0, z), .061, .011, S, self.chest, n=48) for z in (.52, .555, .59, .625)]
        hd = loft("head", smooth_rings([(.0, .12, .11), (.03, .29, .25), (.12, .425, .335), (.30, .455, .36), (.48, .41, .325), (.57, .265, .22), (.598, .10, .09)], 10), W, self.head, 110, 3.0); self.face = F = Face(hd); patch(F, 0, .292, .358, .204, D, self.head, .004, 3.4, k=14); patch(F, 0, .292, .343, .190, mat("070B10", .06, 1.0), self.head, .012, 3.4, k=14); r = ring("cap", (0, 0, .505), .372, .0055, D, self.head, n=96); r.scale = (1, .80, 1)
        self.eyes = [Glow(F, s * .142, .325, self.head, G) for s in (-1, 1)]; self.mouth = Mouth(F, .190, self.head, .072, teeth=False, lipmat=G, thick=1.5); self.mouth.f = Shift(F, .014)
        for s in (-1, 1): cyl("ear", (s * .455, 0, .295), .105, .075, B_, self.head, .092, n=64, rot=(0, s * pi / 2, 0)); cyl("earring", (s * .492, 0, .295), .070, .012, S, self.head, n=64, rot=(0, s * pi / 2, 0)); cyl("earcap", (s * .497, 0, .295), .050, .02, W, self.head, .044, n=48, rot=(0, s * pi / 2, 0))
        self.ant = empty("ant", (0, .02, .59), self.head); cyl("base", (0, 0, .01), .034, .03, D, self.ant, .026, n=32); tube("stem", [(0, 0, 0), (.008, 0, .09), (.03, 0, .18)], .011, S, self.ant); self.bulb = ball("bulb", (.035, 0, .215), .044, O, self.ant, 32)
        self.add_arms(D, .042, (1.1, 1, 1), W, 1.08, 3, B_)
        for s in (-1, 1): ball("shoulder", (s * .300, 0, .365), .078, B_, self.chest, 40)
    def legs_at(self, ph, am, up, p): pass
    def pose(self, p, gait=None, t=0.0): super().pose({**p, "smile": max(p["smile"], .35)}, gait, t)
    def extra(self, p, t, am, two): self.pelvis.location.z += .045 * sin(t * 2.4); self.pelvis.rotation_euler.x += rad(7 * am); self.ant.rotation_euler = (.10 * sin(t * 3.3) + .3 * am, .16 * sin(t * 2.7), 0); k = 1 + .10 * sin(t * 11); self.jet.scale = (k, k, 1); self.jet2.scale = (2 - k, 2 - k, 1)
