from human import *

class Model(Human):
    """Kai: slim boy, tousled hair, cinnamon hoodie, turquoise backpack."""
    hipZ, hipX, thigh, shin, ankle = 1.02, .105, .465, .46, .085; shoulder = (.228, 0, .665); arm1, arm2 = .35, .34; stride = .66; neck = (0, 0, .87)
    def build(self):
        H, D = mat("D9622B", .85, 0, "cloth"), mat("2F4A6B", .85, 0, "cloth"); T = mat("19A9A8", .75, 0, "cloth"); W = mat("FFF4DE", .7)
        self.torso = loft("hoodie", smooth_rings([(-.13, .17, .125), (-.115, .196, .148), (.0, .192, .145), (.30, .190, .138), (.54, .222, .140), (.68, .205, .128), (.76, .135, .105), (.81, .085, .08)]), H, self.chest); F = Face(self.torso)
        ring("hem", (0, 0, -.10), .178, .026, mat("B84F20", .9, 0, "cloth"), self.chest).scale = (1.04, .78, 1.3)
        patch(F, 0, .09, .115, .075, mat("C75624", .9, 0, "cloth"), self.chest, .012, 3.2)
        h = ring("hood", (0, .035, .80), .135, .052, H, self.chest, (rad(-16), 0, 0)); h.scale = (1.05, .98, 1); ball("hoodback", (0, .15, .72), (.15, .085, .13), H, self.chest)
        for s in (-1, 1): p = F.at(s * .05, .70, .02)[0]; q = F.at(s * .055, .52, .016)[0]; tube("string", [p, p.lerp(q, .5) + Vector((0, -.012, 0)), q], .0085, W, self.chest); ball("tip", q, (.012, .012, .02), W, self.chest, 12)
        box("pack", (0, .215, .37), (.29, .15, .40), T, self.chest, .07, seg=5); box("pocket", (0, .30, .27), (.20, .06, .17), mat("128A8C", .75, 0, "cloth"), self.chest, .028, seg=4)
        for s in (-1, 1): tube("strap", [(s * .125, .15, .60), (s * .150, .0, .735), (s * .148, -.135, .56), (s * .165, -.09, .28), (s * .16, .14, .19)], .021, T, self.chest)
        ball("seat", (0, 0, -.12), (.150, .118, .115), D, self.chest); self.add_legs(D, .078, (1.12, 1, .92), self.shoe("FFF4DE", "FFFFFF", "D9622B"))
        for f in self.feet: ring("trouser", (0, .02, .135), .062, .022, mat("263E5C", .85, 0, "cloth"), f, n=28)
        self.make_head(); S = mat(self.skin, .5, 0, None, 0, .14); self.add_arms(H, .062, (1.2, 1.05, .95), S, .95, 4, mat("B84F20", .9, 0, "cloth"))
        self.hair_shell(lambda a, e: e > (30 if abs(a) < 62 else 8 - (abs(a) - 62) * .55 if abs(a) < 105 else -22), 1.06)
        for a, l, up in ((-66, 20, 1.14), (-47, 27, 1.19), (-27, 31, 1.23), (-6, 33, 1.27), (15, 32, 1.26), (36, 29, 1.21), (57, 23, 1.15)): self.lock([self.hp(a - 14, 74, 1.05), self.hp(a - 4, 52, up + .02), self.hp(a + 13, l, up - .07)], .105, (.9, 1.15, .22))
        for i, a in enumerate(range(84, 280, 24)): self.lock([self.hp(a, 66, 1.06), self.hp(a + 4, 30, 1.13), self.hp(a + 9, -12 - 9 * (i % 2), 1.09)], .108, (1, 1.05, .25))
        for a, e in ((20, 80), (150, 74), (-110, 76)): self.lock([self.hp(a, e, 1.04), self.hp(a + 16, e - 8, 1.20), self.hp(a + 40, e - 16, 1.30)], .07, (1.1, .9, .15))
