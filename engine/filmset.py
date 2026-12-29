"""A real place as a film set: the photograph behind, its own light on the characters, plus a soft key light and a sun rim like a film crew's."""
import cv2, numpy as np
import assets, plate
from base import *

# A sun much higher than sunMax throws the body's shadow in front of the toes with light between, which looks like floating.
class FilmSet:
    """One location. Settings come from the theme's places.json; see docs/THEMES.md."""
    blur = True
    def __init__(self, name, S):
        self.name, self.S = name, S; pid, yaw = S["photo"], S.get("yaw", 0); self.place = plate.Place(pid, yaw, S.get("height", 3.5), S.get("radius", 60), tuple(S.get("at", (0, -7.5))), S.get("wind", 0), S.get("gain", 1.0)); im = cv2.imread(str(assets.light(pid)), cv2.IMREAD_UNCHANGED).astype(np.float32)[..., ::-1]; H, W = im.shape[:2]; L = im @ np.array([.2126, .7152, .0722], np.float32)
        lim = float(np.percentile(L, 99.5)) * 3; el = (0.5 - (np.arange(H) + .5) / H) * np.pi; w = np.cos(el)[:, None]; soft = np.minimum(im, lim); mean = (soft * w[..., None]).sum((0, 1)) / (w.sum() * W); lum = float(mean @ np.array([.2126, .7152, .0722])); tint = mean / max(lum, 1e-6); f = assets.CACHE / "places" / f"{pid}_amb2.hdr"
        if not f.exists(): g = soft @ np.array([.2126, .7152, .0722], np.float32); cv2.imwrite(str(f), cv2.GaussianBlur(soft * .45 + g[..., None] * .55, (0, 0), 3)[..., ::-1])             # half the colour, so skin and hair keep their own
        wd = bpy.data.worlds.new(name); wd.use_nodes = True; N, K = wd.node_tree.nodes, wd.node_tree.links; e = N.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(f), check_existing=True); mp, tc = N.new("ShaderNodeMapping"), N.new("ShaderNodeTexCoord"); K.new(tc.outputs["Generated"], mp.inputs[0]); mp.inputs["Rotation"].default_value = (0, 0, rad(90 - yaw)); K.new(mp.outputs[0], e.inputs[0]); K.new(e.outputs[0], N["Background"].inputs[0]); N["Background"].inputs[1].default_value = S.get("ambient", .62) / max(lum, 1e-6); self.world = wd; self.objs = []
        warm = lambda a: tuple(np.clip(1 + (tint - 1) * a, .55, 1.6)); T = Vector((0, 0, 1.7)); side = S.get("key", -1); k = S.get("keyPower", 1.0)
        def area(loc, en, size, col): l = bpy.data.lights.new("area", "AREA"); l.energy = en; l.size = size; l.color = col; o = link(bpy.data.objects.new("area", l)); o.location = loc; o.rotation_euler = (T - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); self.objs.append(o); return o
        area((side * 4.2, -6.0, 4.6), 560 * k, 4.2, warm(.35)); area((-side * 5.5, -5.0, 2.4), 130 * k, 5.0, warm(.5)); y, x = np.unravel_index(np.argmax(cv2.GaussianBlur(np.minimum(L, 5e4), (0, 0), 2)), L.shape); az = ((x + .5) / W - .5) * 2 * np.pi - rad(yaw); se = min(rad(S.get("sunMax", 34)), max(rad(14), float(el[y]))); d = Vector((sin(az) * cos(se), cos(az) * cos(se), sin(se))); self.sunny = float(L.max()) > 60 * max(lum, 1e-6) and S.get("sun", True)
        if self.sunny: s = bpy.data.lights.new("sun", "SUN"); s.energy = S.get("sunPower", 2.6) * (1.0 if d.y > -.2 else .55); s.angle = rad(9); s.color = S.get("sunColor", (1, .86, .66)); o = link(bpy.data.objects.new("sun", s)); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); self.objs.append(o)
        else: area((-side * 3.2, 3.6, 4.4), 300 * k, 1.8, warm(.8))
        self.show(False)
    def show(self, on):
        for o in self.objs: visible(o, on)
        if on: bpy.context.scene.world = self.world
    def update(self, t): pass
    def picture(self, cam, W, H, focus, fstop, t): m = cam.matrix_world; return self.place.view(m.translation, np.array(m.to_3x3()), W * cam.data.lens / cam.data.sensor_width if W >= H else H * cam.data.lens / cam.data.sensor_width, W, H, focus, fstop, t)

def catcher():
    """Invisible ground that only shows shadows."""
    o = mesh("ground", [(-14, -12, 0), (14, -12, 0), (14, 16, 0), (-14, 16, 0)], [(0, 1, 2, 3)], mat("7A7A74", .95)); o.is_shadow_catcher = True; return o
