from rig import *

class Model(Persona):
    """Tano: an old tortoise with round glasses, white brows and a bow tie. Never in a hurry."""
    hipZ, hipX, thigh, shin, ankle = .60, .23, .25, .245, .10; shoulder = (.40, -.06, .52); arm1, arm2 = .34, .32; stride = .40; neck = (0, -.13, .86); eyeSpan = .45
    def shape(self, x, y, z):
        m = clamp(-z * 1.2 + .3) * clamp(-y); return (x * .37 * (1 + .10 * m), y * .37 - .10 * m, z * .30 + .27 - .02 * m)
    def build(self):
        G = mat("8DB255", .6, 0, "clay", 0, .08); GD = mat("6F9640", .6, 0, "clay"); C_ = mat("F3DFA6", .6, 0, "clay"); W = mat("FBFAF4", .8, 0, "cloth"); Au = mat("C98A2B", .25, .6)
        self.torso = loft("body", smooth_rings([(-.24, .16, .16), (-.17, .30, .27), (.05, .415, .35), (.30, .385, .32), (.52, .26, .23), (.66, .15, .15), (.72, .10, .10)]), G, self.chest, 56); F = Face(self.torso)
        patch(F, 0, .16, .285, .345, C_, self.chest, .014, 2.6)
        for z, w in ((.33, .235), (.17, .275), (.01, .255)): tube("line", [F.at(w * u, z - .012 * (1 - u * u), .013)[0] for u in (-1, -.5, 0, .5, 1)], .007, mat("D3B673", .7), self.chest)
        ball("shell", (0, .27, .20), (.565, .40, .62), mat("A8703A", .45, .3, "shell"), self.chest, 72); r = ring("rim", (0, .10, .20), .565, .062, mat("D9A657", .5, .2, "clay"), self.chest, (pi / 2, 0, 0), 72); r.scale = (.97, 1.05, .95)
        tube("neck", [(0, 0, .55), (0, -.07, .76), (0, -.10, 1.0)], .125, G, self.chest, [1.25, 1, .95])
        def foot(e, s):
            ball("pad", (0, -.05, .075), (.135, .175, .085), G, e, 32)
            for x in (-.075, 0, .075): ball("nail", (x, -.205 + abs(x) * .35, .045), (.030, .03, .034), C_, e, 16)
        self.add_legs(G, .125, (1.05, 1, 1), foot); self.add_arms(G, .088, (1.2, 1.05, .9), G, 1.12, 3)
        n, k = 64, 40; v, f = [], []
        for i in range(k + 1):
            for j in range(n): e = -pi / 2 + pi * i / k; a = 2 * pi * j / n; v.append(self.shape(cos(e) * cos(a), cos(e) * sin(a), sin(e)))
        for i in range(k):
            for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f.append((a, b, b + n, a + n))
        self.face = F = Face(mesh("skull", v, f, G, self.head)); er, ex, ez = .118, .165, .36
        for s in (-1, 1):
            p, nn = F.at(s * ex, ez); c = p - nn * er * .45; self.eyes.append(Eye(self.head, c, er, "7A4A1E", GD, math.atan2(nn.x, -nn.y) * .45, .62)); q = Vector((s * (ex + .008), c.y - er * 1.02, ez)); g = ring("lens", q, .150, .0135, Au, self.head, (pi / 2, 0, s * .22), 48, 10)
            tube("arm", [q + Vector((s * .145, .035, .01)), Vector((s * .385, -.05, ez + .02)), Vector((s * .37, .18, ez))], .011, Au, self.head); ball("nostril", F.at(s * .035, .235, .002)[0], (.011, .008, .009), mat("4E6B2C", .7), self.head, 12)
        tube("bridge", [(-.032, -.395, ez + .03), (0, -.415, ez + .05), (.032, -.395, ez + .03)], .0125, Au, self.head)
        for s in (-1, 1):
            p = Vector((s * .165, -.335, .505)); b = empty("brow", p, self.head); [tube("tuft", [(s * x, .02, 0), (s * (x + .03), -.035, .035 - abs(i - 1.5) * .008), (s * (x + .085), -.03, -.012)], .034, W, b, [.7, 1, .15]) for i, x in enumerate((-.10, -.05, 0, .045))]; self.brows.append((b, p.copy(), s))
        self.mouth = Mouth(F, .125, self.head, .165, "4E6B2C", False); 
        for i in range(7): u = (i - 3) / 3; q = F.at(.12 * u, .035 + .02 * u * u)[0]; tube("beard", [q + Vector((0, .02, .01)), q + Vector((.01 * u, -.03, -.06)), q + Vector((-.03 * u, -.01, -.11 + .04 * abs(u)))], .032, W, self.head, [.9, 1, .12])
        R = mat("C8452F", .6, 0, "cloth"); y = -.285
        for s in (-1, 1): o = loft("bow", [(0, .030, .022), (.05, .060, .036), (.125, .088, .042), (.150, .070, .026)], R, self.chest, 24); o.location = (0, y, .50); o.rotation_euler = (0, s * pi / 2, 0)
        ball("knot", (0, y - .015, .50), (.034, .034, .038), R, self.chest, 20); ball("tail", (0, .42, -.28), (.05, .12, .05), G, self.chest, 20, (.5, 0, 0))
