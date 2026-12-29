"""Pictures of the personas, on a clean background.
usage: portrait.py cast [theme]     every persona of a theme, side by side: themes/<theme>/previews/cast.jpg
       portrait.py moods <name>     one persona in ten moods: characters/<name>/moods.jpg
       portrait.py <name>           one persona, full figure and close-up: characters/<name>/portrait.jpg"""
import json, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "engine"))
def one(name, look, theme, jobs):
    """Runs in a process of its own. jobs: mood:view:heading:out.png"""
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
    import base as B; B.use_theme(ROOT / "themes" / theme); import cast, rig
    sc = bpy.context.scene; r = sc.render; c = sc.cycles; r.engine = "CYCLES"; c.samples = 24; c.use_denoising = True; c.max_bounces = 4; c.use_light_tree = False; sc.cycles_curves.shape = "RIBBONS"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .15; r.film_transparent = True; r.image_settings.color_mode = "RGBA"
    def area(at, power, size, col):
        l = bpy.data.lights.new("l", "AREA"); l.energy = power; l.size = size; l.color = col; o = B.link(bpy.data.objects.new("l", l)); o.location = at; o.rotation_euler = (B.Vector((0, 0, 1.6)) - B.Vector(at)).to_track_quat("-Z", "Y").to_euler()
    area((-3.6, -5.6, 5.2), 420, 3.2, (1, .96, .91)); area((3.2, 3.6, 4.6), 260, 1.4, (1, .94, .86)); area((5, -5, 2.4), 110, 4, (.88, .94, 1)); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.93, .95, .98, 1); b.inputs[1].default_value = .7
    f = B.mesh("floor", [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], B.mat("FFFFFF", .9)); f.is_shadow_catcher = True; p = cast.build(name, look); s = p.info.get("scale", 1); cam = B.link(bpy.data.objects.new("c", bpy.data.cameras.new("c"))); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24; cam.data.lens = 80
    for j in jobs:
        mood, view, head, out = j.split("|"); p.t1 = None; p.place((0, 0, 0), float(head), s); p.pose({**rig.DEF, **rig.MOODS[mood]}, None, .4); e = p.eye_height(); z, d, r.resolution_x, r.resolution_y = (1.62, 12.2, 1100, 1000) if view == "full" else (e * .90, 6.2, 800, 800); cam.location = (0, -d, z + .1); cam.rotation_euler = (B.Vector((0, 0, z)) - cam.location).to_track_quat("-Z", "Y").to_euler(); r.filepath = out; bpy.ops.render.render(write_still=True)
def sheet(files, cols, dst, step=None):
    """Lay the cut-out figures on a soft, light background."""
    import cv2, numpy as np
    im = [cv2.imread(f, -1).astype(np.float32) for f in files]; h, w = im[0].shape[:2]; step = step or w; rows = -(-len(im) // cols); H, W = h * rows, step * (cols - 1) + w; g = np.linspace(0, 1, H)[:, None, None]; bg = np.array([246, 243, 240], np.float32) * (1 - g) + np.array([228, 222, 216], np.float32) * g; bg = np.repeat(bg, W, 1)
    for i, x in enumerate(im): a = x[..., 3:] / 255; e = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / (w * .28), 0, 1)[None, :, None]; a = np.where(a < .93, a * e, a); y0, x0 = (i // cols) * h, (i % cols) * step; q = bg[y0:y0 + h, x0:x0 + w]; q[:] = x[..., :3] * a + q * (1 - a)
    dst.parent.mkdir(exist_ok=True); cv2.imwrite(str(dst), bg.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(dst.relative_to(ROOT))
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "_one": one(a[1], a[2], a[3], a[4:]); sys.exit()
    looks = {n: (t.name, json.loads((t / "theme.json").read_text())) for t in sorted((ROOT / "themes").iterdir()) if t.is_dir() for n in json.loads((t / "theme.json").read_text())["cast"]}
    run = lambda n, jobs: subprocess.run([sys.executable, __file__, "_one", n, "film" if looks[n][1].get("look") == "film" else "model", looks[n][0], *jobs], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with tempfile.TemporaryDirectory() as t:
        if a[0] == "cast":
            th = a[1] if len(a) > 1 else "canopy"; who = json.loads((ROOT / "themes" / th / "theme.json").read_text())["cast"]; fs = []
            for i, n in enumerate(who): fs.append(f"{t}/{n}.png"); run(n, [f"{('wave', 'happy', 'present', 'proud', 'happy')[i % 5]}|full|{(-12, 0, 8, 0, 12)[i % 5]}|{fs[-1]}"])
            sheet(fs, len(fs), ROOT / "themes" / th / "previews/cast.jpg", 600)
        elif a[0] == "moods": ms = ["happy", "wave", "curious", "surprised", "thinking", "explain", "present", "proud", "worried", "cheer"]; fs = [f"{t}/{m}.png" for m in ms]; run(a[1], [f"{m}|bust|0|{f}" for m, f in zip(ms, fs)]); sheet(fs, 5, ROOT / "characters" / a[1] / "moods.jpg")
        else: fs = [f"{t}/a.png", f"{t}/b.png"]; run(a[0], [f"happy|bust|-14|{fs[0]}", f"curious|bust|20|{fs[1]}"]); sheet(fs, 2, ROOT / "characters" / a[0] / "portrait.jpg")
