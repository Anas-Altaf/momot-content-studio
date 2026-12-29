from hairdo import *
class Model(Hairdo, Dressed):
    """Lila: curly puffs, teal headband, marigold hoodie, plum jeans, teal shoes."""
    cast_hair = "1A0F0A"; brow = "1C100A"; brow_thick = 1.35; skin, flush, tint = "A9683F", "8E4B30", (.62, .42, .29); iris = "2E1A0F"
    shape = dict(scale=.655, shoulders=.87, girth=.96, hands=1.0, limb=1.0, feet=1.24); head_size = 1.07; head_up = -.035
    def hair(self): self.puffs("1E120C"); self.bandana("19A9A8")
    def dress(self): self.hands(); self.bottoms("6A3A56", "12808A"); self.top(cloth("jogging_melange", "F5A81C", 16, .25), cloth("jogging_melange", "DE9410", 16, .25))
    def extra(self, p, t, am, two):
        super().extra(p, t, am, two)
        for i, e in enumerate(getattr(self, "puffO", [])): e.rotation_euler = (.05 * sin(t * 3.1 + i) + .10 * am * sin(t * 12), .05 * sin(t * 2.3 + i * 2), 0)
