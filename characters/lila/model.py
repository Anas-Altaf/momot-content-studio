from human import *

class Model(Human):
    """Lila: curly puffs, marigold raincoat, teal boots, explorer's satchel."""
    skin, blush, iris, lip, hair, browc = "A9683F", "C4663F", "3B2416", "7E3529", "2A1915", "241512"
    hipZ, hipX, thigh, shin, ankle = .90, .10, .407, .40, .085; shoulder = (.205, 0, .635); arm1, arm2 = .325, .315; stride = .58; neck = (0, 0, .83); head_r = (.49, .465, .50)
    def build(self):
        Y, B = mat("F7AE1E", .5, .25, "clay"), mat("12808A", .4, .5); L = mat("7A3F5C", .85, 0, "cloth"); W = mat("FFF4DE", .6); K = mat("7A4A2E", .6, 0, "bark")
        self.torso = loft("coat", smooth_rings([(-.27, .265, .215), (-.25, .29, .235), (-.10, .252, .198), (.10, .212, .162), (.34, .186, .137), (.52, .205, .136), (.645, .188, .124), (.73, .12, .10), (.77, .08, .075)]), Y, self.chest, 48); F = Face(self.torso)
        ring("hem", (0, 0, -.255), .28, .018, mat("DE9410", .5, .2), self.chest).scale = (1.02, .82, 1)
        tube("placket", [F.at(0, z, .004)[0] for z in (-.24, -.1, .1, .3, .5, .66)], .012, mat("DE9410", .5, .2), self.chest)
        for z in (.50, .31, .11, -.08): q, n = F.at(.045, z, .012); ball("button", q, (.026, .014, .026), W, self.chest, 20)
        for s in (-1, 1): patch(F, s * .135, .02, .055, .05, mat("DE9410", .5, .2), self.chest, .012, 3.5)
        c = ring("collar", (0, .012, .75), .115, .042, Y, self.chest, (rad(-10), 0, 0)); c.scale = (1.08, .98, .85); ball("hoodback", (0, .13, .68), (.14, .085, .125), Y, self.chest)
        tube("strap", [(.10, .13, .60), (.12, -.02, .705), F.at(.02, .46, .02)[0], F.at(-.13, .12, .024)[0], (-.27, .0, -.12)], .016, K, self.chest); box("satchel", (-.31, .02, -.20), (.10, .24, .19), K, self.chest, .035, seg=4); ball("clasp", (-.365, .02, -.20), (.014, .026, .026), mat("FFB627", .3, .5), self.chest, 16)
        self.add_legs(L, .070, (1.1, 1, .95), None or self.boot(B)); self.make_head((.185, .42, .126)); S = mat(self.skin, .5, 0, None, 0, .14)
        self.add_arms(Y, .060, (1.25, 1.1, 1.15), S, .9, 4, mat("DE9410", .5, .2)); H = self.hairmat()
        self.hair_shell(lambda a, e: e > (37 if abs(a) < 55 else 34 - (abs(a) - 55) * 1.0 if abs(a) < 100 else -14), 1.05)
        import random; R = random.Random(5)
        for a in range(-68, 69, 14): b = ball("curl", self.hp(a, 38 - abs(a) * .13 + 3 * (a // 14 % 2), 1.055), R.uniform(.062, .078), H, self.head, 20)
        tube("band", [self.hp(-88, 8, 1.075), self.hp(-84, 42, 1.085), self.hp(-60, 72, 1.085), self.hp(0, 80, 1.085), self.hp(60, 72, 1.085), self.hp(84, 42, 1.085), self.hp(88, 8, 1.075)], .040, mat("19C3C0", .6, 0, "cloth"), self.head)
        for s in (-1, 1):
            c = Vector((s * .43, .12, .86)); e = empty("puff", c, self.head); self.puffs = getattr(self, "puffs", []) + [e]; ball("core", (0, 0, 0), .205, H, e, 32)
            for i in range(34):
                z = 1 - 2 * (i + .5) / 34; a = i * 2.39996; q = math.sqrt(1 - z * z); ball("curl", (.185 * q * cos(a), .185 * q * sin(a), .185 * z), R.uniform(.062, .085), H, e, 16)
            ring("tie", c * .86 + Vector((0, 0, .09)), .085, .03, mat("D9622B", .6), self.head, (0, s * .9, 0), 24)
    def boot(self, m):
        def f(e, s): cyl("shaft", (0, .02, .20), .088, .25, m, e, .098); ring("top", (0, .02, .325), .092, .018, mat("0E6670", .4, .5), e, n=28); ball("toe", (0, -.075, .075), (.090, .165, .080), m, e, 32); ball("sole", (0, -.07, .026), (.098, .178, .032), mat("0E3B3A", .7), e, 32)
        return f
    def extra(self, p, t, am, two):
        for i, e in enumerate(self.puffs): e.rotation_euler = (.05 * sin(t * 3.1 + i) + .12 * am * sin(2 * two), .05 * sin(t * 2.3 + i * 2), 0)
