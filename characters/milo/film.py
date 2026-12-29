from tailor import *
from film import hair_mat

class Model(Tailored):
    """Milo: big friendly eyes, thick brows, swept brown hair, blue hoodie, dark jeans and blue sneakers."""
    HIDE = Actor.HIDE + "|hair|eyelash"; cast_hair = "2B180F"; brow = "26150C"; brow_thick = 1.75; wide_shoulders, shoulder_drop, neck_drop, head_scale = .036, -.006, .010, 1.10; stance = .088; toe = 20
    def hair(self):
        """Short round the sides, full on top: it lifts off the forehead, rolls to one side and flicks at the ends."""
        rng = np.random.default_rng(7); M = hair_mat("3A2012", .30, .32); P, N, c = self.scalp(rng, 17000, None, .020); nc = 200; Cp, Cn, _ = self.scalp(np.random.default_rng(3), nc); r = np.random.default_rng(6).normal(size=(6, nc)).clip(-1.5, 1.5); zt = self.sc[0][self.sc[1].ravel()][:, 2].max(); top = np.clip((Cp[:, 2] - (zt - .135)) / .075, 0, 1); front = np.clip((-Cp[:, 1] + .02) / .10, 0, 1)
        def guide(i):
            k = 14; t = np.linspace(0, 1, k)[:, None]; T, f = top[i], front[i]; n0 = Cn[i]; g = np.tanh((Cp[i, 0] + .055) / .020); g = g if g > 0 else g * .55; L = (.032 + .062 * T + .026 * f * T) * (1 + .13 * r[0, i])
            rise = unit(n0 * .70 + np.array([.14 * g, -.30 * f, .72])); roll = unit(np.array([(.72 + .20 * r[1, i]) * g, .34 - .42 * f + .20 * r[2, i], .26 + .16 * r[3, i]])); end = unit(np.array([(.62 + .30 * r[4, i]) * g, .30 + .30 * r[2, i], -.42 + .55 * r[5, i]]))
            side = np.sign(Cp[i, 0]); s0 = unit(n0 * .42 + np.array([side * .02, .46, .06])); s1 = unit(np.array([side * (.02 + .08 * r[1, i]), .74, -.62 + .25 * r[3, i]])); a_, b_ = np.clip(1 - 2 * t, 0, 1), np.clip(2 * t - 1, 0, 1); D = unit(T * (rise * a_ + roll * (1 - a_ - b_) + end * b_) + (1 - T) * (s0 * (1 - t) + s1 * t)); path = np.cumsum(D, 0) * L / k; return path - path[0]
        o = strands("hair", groom(rng, P, N, (Cp, Cn), guide, k=14, tight=.66, frizz=.0005, lift=.006), .0016, .00045, M, self.headO)
    def outfit(self): self.hoodie(cloth("jogging_melange", "3F8EE6", 7, .3), cloth("jogging_melange", "3A84D8", 9, .25)); self.jeans(cloth("denim_fabric_04", "2C4C80", 8, .5, contrast=.8), cloth("denim_fabric_04", "5D7FB0", 8, .5)); self.sneakers("3F8EE6", "2F78CC")
