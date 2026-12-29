from rig import *

class Glow:
    """A lit eye on a screen: it slides, stretches and shuts like a real one."""
    def __init__(self, face, x, z, parent, m): self.f, self.x, self.z = face, x, z; self.o = ball("eye", (0, 0, 0), .05, m, parent, 28)
    def set(self, look, blink, squint, wide):
        self.o.location = self.f.at(self.x + .045 * look[0], self.z + .035 * look[1], .010)[0]; self.o.scale = (.052 + .012 * squint + .006 * wide, .014, max(.007, (.078 + .022 * wide) * (1 - .52 * squint) * (1 - clamp(blink))))

class Model(Persona):
    """Pip: a small floating helper robot with a screen for a face."""
    travel = "glide"; hipZ, hipX = .72, .12; shoulder = (.30, 0, .36); arm1, arm2 = .27, .26; neck = (0, 0, .62)
    def build(self):
        W = mat("FBF6EA", .28, .7); T = mat("12808A", .35, .5); O = mat("F28A3C", .35, .5); G = mat("55E6DC", .3, 0, None, 5.0); D = mat("3B4650", .4, .2)
        self.torso = loft("shell", smooth_rings([(-.17, .10, .09), (-.12, .19, .165), (.03, .265, .225), (.22, .285, .235), (.38, .235, .195), (.47, .12, .105)]), W, self.chest, 56, 2.5); F = Face(self.torso)
        b = ring("belt", (0, 0, .02), .262, .020, T, self.chest); b.scale = (1.0, .86, 1); patch(F, 0, .235, .105, .105, T, self.chest, .010); self.core = patch(F, 0, .235, .066, .066, G, self.chest, .020)
        cyl("nozzle", (0, 0, -.20), .085, .09, D, self.chest, .12); self.jet = ring("jet", (0, 0, -.27), .10, .017, G, self.chest, n=40); self.jet2 = ring("jet2", (0, 0, -.35), .07, .011, G, self.chest, n=40)
        tube("neck", [(0, 0, .42), (0, 0, .66)], .060, D, self.chest); [ring("rib", (0, 0, z), .062, .012, mat("55616C", .4), self.chest, n=28) for z in (.51, .55, .59)]
        hd = loft("head", smooth_rings([(.0, .12, .11), (.03, .28, .24), (.12, .40, .315), (.30, .425, .335), (.47, .385, .305), (.555, .25, .21), (.58, .10, .09)]), W, self.head, 64, 3.0); self.face = F = Face(hd)
        patch(F, 0, .285, .325, .185, mat("101A22", .12, 1.0), self.head, .010, 3.2, k=12); self.face = F
        self.eyes = [Glow(F, s * .135, .315, self.head, G) for s in (-1, 1)]; self.mouth = Mouth(F, .185, self.head, .068, teeth=False, lipmat=G, thick=1.5); self.mouth.f = Shift(F, .012)
        for s in (-1, 1): cyl("ear", (s * .425, .0, .29), .098, .07, T, self.head, .085, rot=(0, s * pi / 2, 0)); cyl("earcap", (s * .465, .0, .29), .055, .03, O, self.head, .045, rot=(0, s * pi / 2, 0))
        self.ant = empty("ant", (0, .02, .57), self.head); tube("stem", [(0, 0, 0), (.01, 0, .09), (.035, 0, .19)], .015, D, self.ant); self.bulb = ball("bulb", (.04, 0, .225), .052, mat("FFB627", .3, 0, None, 3.0), self.ant, 24)
        self.add_arms(D, .044, (1.1, 1, 1), W, 1.0, 3, T)
        for s in (-1, 1): ball("shoulder", (s * .285, 0, .355), .072, O, self.chest, 28)
    def legs_at(self, ph, am, up, p): pass
    def extra(self, p, t, am, two):
        self.pelvis.location.z += .045 * sin(t * 2.4); self.pelvis.rotation_euler.x += rad(7 * am); self.ant.rotation_euler = (.10 * sin(t * 3.3) + .3 * am, .16 * sin(t * 2.7), 0); k = 1 + .10 * sin(t * 11); self.jet.scale = (k, k, 1); self.jet2.scale = (2 - k, 2 - k, 1)

class Shift:
    def __init__(self, f, d): self.f, self.d = f, d
    def at(self, x, z, out=0): return self.f.at(x, z, out + self.d)
