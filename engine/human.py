"""A stylised human head and body parts. Kai and Lila are built from this; new people can be too."""
from rig import *

class Human(Persona):
    skin, blush, iris, lip, hair, browc = "EDB98F", "E58F72", "6B3F22", "9A4A3C", "3A241C", "2C1B16"; head_r = (.485, .46, .51); hc = .43
    def shape(self, v):
        x, y, z = v; rx, ry, rz = self.head_r; low = clamp((-z - .35) / .65)
        return Vector((x * rx * (1 + .05 * math.exp(-((z + .25) / .3) ** 2) - .11 * low), y * ry * (1 - .05 * low) - .012, z * rz + self.hc))
    def hp(self, az, el, out=1.0):
        """A point on the head: az 0 is the front, 90 is screen right; el 90 is the crown."""
        a, e = rad(az), rad(el); v = self.shape((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); c = Vector((0, 0, self.hc)); return c + (v - c) * out
    def make_head(self, eye=(.185, .42, .122), lash=1.0, eartop=.41):
        S = mat(self.skin, .5, 0, None, 0, .14); n, k = 64, 40; v, f = [], []
        for i in range(k + 1):
            for j in range(n): e = -pi / 2 + pi * i / k; a = 2 * pi * j / n; v.append(self.shape((cos(e) * cos(a), cos(e) * sin(a), sin(e))))
        for i in range(k):
            for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f.append((a, b, b + n, a + n))
        self.skull = mesh("skull", v, f, S, self.head); self.face = F = Face(self.skull)
        for s in (-1, 1):
            ball("ear", (s * self.head_r[0] * .99, .03, eartop), (.055, .085, .115), S, self.head, 28, (0, s * .18, s * .25)); ball("earin", (s * (self.head_r[0] * .99 + .032), .005, eartop), (.028, .05, .075), mat(self.blush, .6), self.head, 20, (0, s * .18, s * .25))
            x, z, r = eye; p, nn = F.at(s * x, z); e = Eye(self.head, p - nn * r * .66, r, self.iris, S, math.atan2(nn.x, -nn.y) * .55); self.eyes.append(e)
            patch(F, s * .275, .275, .075, .05, mat(self.blush, .65, 0, None, 0, .1), self.head, .003)
        ball("nose", F.at(0, .315)[0] + Vector((0, -.012, 0)), (.046, .05, .040), mat(self.blush if self.skin == "EDB98F" else self.skin, .5, 0, None, 0, .14), self.head, 24)
        self.add_brows(F, eye[0], .605, .105, .024, mat(self.browc, .7)); self.mouth = Mouth(F, .19, self.head, .125, self.lip)
        tube("neck", [(0, .01, self.neck[2] - .14), (0, 0, self.neck[2] + .06)], .088, S, self.chest)
    def hair_shell(self, keep, out=1.05, m=None):
        """keep(az, el) decides where hair grows; az in -180..180."""
        n, k = 72, 44; v, f = [], []
        for i in range(k + 1):
            for j in range(n): v.append(self.hp(360 * j / n - 180, -90 + 180 * i / k, out))
        for i in range(k):
            for j in range(n):
                if keep(360 * (j + .5) / n - 180, -90 + 180 * (i + .5) / k): a, b = i * n + j, i * n + (j + 1) % n; f.append((a, b, b + n, a + n))
        o = mesh("hair", v, f, m or self.hairmat(), self.head); d = o.modifiers.new("s", "SOLIDIFY"); d.thickness = .05; d.offset = -1; return o
    def hairmat(self): return mat(self.hair, .5, .15, "cloth")
    def lock(self, pts, r, radii=(.8, 1.1, .2)): return tube("lock", pts, r, self.hairmat(), self.head, radii)
    def shoe(self, top, sole, lace=None):
        def f(e, s):
            ball("sole", (0, -.075, .03), (.092, .178, .034), mat(sole, .6), e, 32); ball("upper", (0, -.065, .072), (.082, .158, .066), mat(top, .6, 0, "cloth"), e, 32); ball("heel", (0, .03, .10), (.072, .07, .075), mat(top, .6, 0, "cloth"), e, 24)
            if lace:
                for i in range(3): tube("lace", [(-.035, -.07 - .035 * i, .134 - .012 * i), (.035, -.07 - .035 * i, .134 - .012 * i)], .008, mat(lace, .6), e)
        return f
