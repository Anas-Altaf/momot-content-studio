from hairdo import *
class Model(Hairdo, Dressed):
    """Milo: big friendly eyes, thick brows, swept brown hair, blue hoodie, dark jeans and blue sneakers."""
    HIDE = Person.HIDE + "|eyelash"; cast_hair = "2B180F"; brow = "26150C"; brow_thick = 1.75
    shape = dict(scale=.70, shoulders=.93, hands=1.04, limb=1.06, feet=1.28); head_size = 1.08; head_up = -.04
    def hair(self): self.swept("3A2012")
    def dress(self): self.hands(); self.bottoms("1F3557", "3F8EE6", dict(gain=.62)); self.top(cloth("jogging_melange", "3F8EE6", 16, .25), cloth("jogging_melange", "3A84D8", 16, .25))
