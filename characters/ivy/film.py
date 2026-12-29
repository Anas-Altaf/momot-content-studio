from hairdo import *
class Model(Hairdo, Dressed):
    """Ivy: bright eyes, wavy chestnut hair with a side fringe, coral sweatshirt, light jeans, coral sneakers."""
    cast_hair = "2B180F"; brow = "3A2216"; brow_thick = 1.3
    shape = dict(scale=.675, shoulders=.86, girth=.95, hands=1.0, limb=.98, feet=1.24); head_size = 1.06; head_up = -.035
    def hair(self): self.waves("5A2F1A")
    def dress(self): self.hands(); self.bottoms("7C9FCC", "F2836C"); self.top(cloth("jogging_melange", "F2896F", 16, .25), cloth("jogging_melange", "E97F66", 16, .25), hood=False)
