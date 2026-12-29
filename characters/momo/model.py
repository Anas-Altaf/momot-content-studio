from rig import *

class Model(Persona):
    """Momo: a motmot. Black mask, turquoise brows, cinnamon chest, two paddle-tipped tail feathers."""
    travel = "fly"; hipZ, hipX = .34, .24; shoulder = (.54, -.02, .98); arm1, arm2 = .42, .42; neck = (0, -.02, 1.50); stride = .3; HR = (.70, .62, .62)
    def build(self):
        T, Q, K = mat("12808A", .7, 0, "feather"), mat("19C3C0", .65, 0, "feather"), mat("141B22", .45, 0, "feather"); Ch = mat("D9622B", .8, 0, "feather"); B = mat("FFB627", .35, .35)
        t = ball("torso", (0, 0, .62), (.62, .55, .70), T, self.chest, 64); sp = lambda c, r: [Vector((c[0] + r[0] * cos(e) * cos(a), c[1] + r[1] * cos(e) * sin(a), c[2] + r[2] * sin(e))) for e in [-pi / 2 + pi * i / 40 for i in range(41)] for a in [2 * pi * j / 64 for j in range(64)]]
        quads = [(i * 64 + j, i * 64 + (j + 1) % 64, (i + 1) * 64 + (j + 1) % 64, (i + 1) * 64 + j) for i in range(40) for j in range(64)]
        TF = Face(mesh("tf", sp((0, 0, .62), (.62, .55, .70)), quads, T, self.chest)); patch(TF, 0, .56, .40, .50, Ch, self.chest, .022, 2.1, n=56, k=10)
        for x, z, s in ((-.05, .93, .052), (.045, .90, .046)): patch(TF, x, z, s, s * 1.5, mat("141B22", .5), self.chest, .034)
        hf = mesh("skull", sp((0, 0, 0), self.HR), quads, T, self.head); self.face = F = Face(hf); ball("crown", (0, .035, .10), (.70, .628, .56), Q, self.head, 128)
        for x, l, a in ((-.13, .22, -.5), (-.055, .31, -.16), (.03, .38, .06), (.11, .27, .42)): o = leaf("tuft", l, .06, 1.0, Q, self.head); o.location = (x, .06, .60); o.rotation_euler = (-.6, a, 0)
        for s in (-1, 1):
            patch(F, s * .345, .035, .285, .195, K, self.head, .022, 2.0, s * -.26); p, n = F.at(s * .275, .055); self.eyes.append(Eye(self.head, p - n * .045, .158, "4A2A12", mat("222B33", .5), math.atan2(n.x, -n.y) * .75, .72, lift=12))
        self.add_brows(F, .30, .30, .19, .046, mat("7CF0E4", .55, 0, "feather"), .05, .05)
        self.up, self.lo = empty("up", (0, -.52, -.13), self.head), empty("lo", (0, -.52, -.14), self.head); self.beak(self.up, .56, .17, .15, 1, B); self.beak(self.lo, .45, .15, .09, -1, B)
        self.gape = ball("gape", (0, -.50, -.14), (.145, .14, .09), mat("mouth"), self.head, 28); ball("tongue", (0, -.2, .012), (.07, .19, .022), mat("tongue", .4), self.lo, 20)
        self.wings = []
        for s in (-1, 1):
            w = empty("wing", (s * .54, -.02, .98), self.chest); w.rotation_mode = "QUATERNION"; ball("w", (0, 0, -.28), (.09, .21, .40), T, w)
            for i, (y, l) in enumerate(((-.135, .22), (-.045, .29), (.05, .31), (.14, .25))): ball("feather", (s * .01, y, -.58 - (l - .24)), (.042, .068, l), Q if i % 2 else mat("0F6E70", .7, 0, "feather"), w, 20, (y * 1.1, 0, 0))
            self.wings.append(w)
        for s in (-1, 1):
            f = empty("foot", (s * .25, -.04, 0), self.root); self.feet.append(f); self.legs.append(Limb("leg", 3, .042, mat("2A2F36", .6), self.root))
            for a in (-.55, 0, .55): tube("toe", [(0, 0, .045), (.24 * sin(a), -.24 * cos(a), .03)], .038, mat("2A2F36", .6), f)
        self.tail = empty("tail", (.1, .42, .55), self.chest)
        for pts, r in (([(0, 0, 0), (.55, .12, -.02), (1.02, .15, .45), (1.16, .15, 1.05)], .2), ([(0, 0, -.05), (.62, .16, -.12), (1.28, .2, .22), (1.55, .2, .74)], .5)):
            tube("shaft", pts, .032, T, self.tail, [1.6, 1.2, .8, .7]); e = empty("racket", pts[-1], self.tail); e.rotation_euler[1] = r; ball("vane", (0, 0, .17), (.15, .035, .25), Q, e, 28); ball("tip", (0, -.012, .29), (.118, .034, .14), K, e, 28)
    def beak(self, par, L, w, h, side, m, n=14, k=12):
        v, f = [], []
        for i in range(n + 1):
            t = i / n; r = (1 - t ** 1.9) ** .8 + .012; [v.append((w * r * cos(pi * j / k), -L * t, -.13 * t ** 2.2 + side * h * r * sin(pi * j / k))) for j in range(k + 1)]
        for i in range(n): f += [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for j in range(k)] + [(i * (k + 1), (i + 1) * (k + 1), (i + 1) * (k + 1) + k, i * (k + 1) + k)]
        mesh("beak", v, f, m, par)
    def mouth_at(self, p):
        o, w = p["open"], p["wide"]; g = max(0, p["smile"]) * .10; o = max(o, g); self.lo.rotation_euler = (rad(30 * o), 0, 0); self.up.rotation_euler = (rad(-7 * o), 0, 0); self.lo.scale = (w, 1.08 - .08 * w, 1); self.up.scale = (.5 + .5 * w, 1, 1); self.gape.scale = (.14 * w, .13, .03 + .10 * o)
    def arm_at(self, i, sd, reach, grip):
        z = -reach.normalized(); y = Vector((0, 1, .35)); y = (y - z * y.dot(z)).normalized(); self.wings[i].rotation_quaternion = Matrix((y.cross(z), y, z)).transposed().to_quaternion()
    def legs_at(self, ph, am, up, p):
        for i, sd in enumerate((-1, 1)):
            z = max(0, up); f = Vector((sd * .25, -.04 + .10 * clamp(up), z)); self.feet[i].location = f; self.feet[i].rotation_euler = (rad(35 * clamp(up * 3)), 0, 0); a = Vector((sd * .24, -.02, self.pelvis.location.z + .10)); self.legs[i].set(a, a.lerp(f, .5) + Vector((0, .03, 0)), f + Vector((0, 0, .045)))
    def extra(self, p, t, am, two): [setattr(b, 'rotation_euler', (0, rad(s * (p['browTilt'] + 6)), 0)) for b, _, s in self.brows]; self.tail.rotation_euler = (0, rad(7 * sin(t * 2.6) + 3 * sin(t * 4.1 + 1) + 10 * am), 0)
