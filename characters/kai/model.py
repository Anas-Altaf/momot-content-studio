from hairdo import *
class Model(Hairdo, Dressed):
    """Kai: tousled dark hair, cinnamon hoodie, turquoise backpack, navy jeans."""
    HIDE = Person.HIDE + "|eyelash"; cast_hair = "1A0F0A"; brow = "180E09"; brow_thick = 1.55; skin, flush, tint = "D49266", "C06F4C", (.86, .70, .56); iris = "3A2212"
    shape = dict(scale=.715, shoulders=.90, girth=.93, hands=1.02, limb=.98, feet=1.25); head_size = 1.05; head_up = -.035
    def hair(self): self.swept("21140D", .82, -1, 11)
    def dress(self): self.hands(); self.bottoms("22365A", "19A9A8"); self.top(cloth("jogging_melange", "D9622B", 16, .25), cloth("jogging_melange", "BF5322", 16, .25)); self.backpack("19A9A8", "128A8C")
