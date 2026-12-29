"""Pictures of the personas. usage: portrait.py <name>  |  portrait.py cast  |  portrait.py moods  |  portrait.py places [theme]
Saves characters/<name>/portrait.jpg, characters/cast.jpg, characters/moods.jpg or themes/<theme>/previews/places.jpg"""
import json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "engine")); what = sys.argv[1]; theme = sys.argv[2] if len(sys.argv) > 2 else "canopy"; sys.path.insert(1, str(ROOT / "themes" / theme))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import base as B; T = B.use_theme(ROOT / "themes" / theme)
import cast, rig, sets
sc = bpy.context.scene; r = sc.render; c = sc.cycles; r.engine = "CYCLES"; c.samples = 24; c.use_denoising = True; c.max_bounces = 3; c.use_light_tree = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = T.get("exposure", .4)
cam = B.link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))); sc.camera = cam; cam.data.lens = 55
def shoot(dst, w, h, x, z, d, tilt=1.5):
    cam.location = (x, -d, z + d * B.sin(B.rad(tilt))); cam.rotation_euler = (B.rad(90 - tilt), 0, 0); r.resolution_x, r.resolution_y = w, h; png = dst.with_suffix(".png"); r.filepath = str(png); bpy.ops.render.render(write_still=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-q:v", "3", dst], check=True); png.unlink(); print("RESULT", dst.relative_to(ROOT))
def stand(name, x, mood, t=.4, face=None): p = cast.build(name); s = p.info.get("scale", 1); p.place((x, 0, 0), -x * 3 if face is None else face, s); p.pose({**rig.DEF, **rig.MOODS[mood]}, None, t); return p
if what == "places":
    out = ROOT / "themes" / theme / "previews"; out.mkdir(exist_ok=True); tiles = []; who = T["cast"]
    for i, n in enumerate(T["sets"]):
        s = sets.Set(n); s.show(True); s.update(2); p = stand(who[i % len(who)], -1.1, ("happy", "wave", "explain", "proud", "present")[i % 5]); bpy.context.view_layer.update(); f = out / f"_{n}.jpg"; shoot(f, 960, 540, 0, 1.75, 11); tiles.append(f); s.show(False); [B.visible(o, False) for o in p.objs]
    a = [x for f in tiles for x in ("-i", f)]; n = len(tiles); rows = (n + 1) // 2; lay = "|".join(f"{'0' if i % 2 == 0 else '960'}_{540 * (i // 2)}" for i in range(n)); subprocess.run(["ffmpeg", "-v", "error", "-y", *a, "-filter_complex", f"xstack=inputs={n}:layout={lay}:fill=0xFFF4DE", "-q:v", "3", out / "places.jpg"], check=True); [f.unlink() for f in tiles]; sys.exit()
s = sets.Set("studio"); s.show(True); s.update(1)
if what == "cast":
    x = -4.1
    for n, m, w in (("lila", "wave", 1.75), ("kai", "happy", 2.05), ("momo", "happy", 2.45), ("tano", "neutral", 2.0), ("pip", "wave", 0)): stand(n, x, m, .4 + abs(x)); x += w
    shoot(ROOT / "characters/cast.jpg", 1920, 860, 0, 1.45, 14.5)
elif what == "moods":
    ms = [m for m in rig.MOODS if m != "neutral"]
    for i, m in enumerate(ms): p = stand(("kai", "lila")[i % 2], (i % 5 - 2) * 2.1, m, i * .7, 0); p.place(((i % 5 - 2) * 2.1, 0 if i < 5 else 0, 3.35 if i < 5 else 0), 0, 1); p.pose({**rig.DEF, **rig.MOODS[m]}, None, i * .7)
    s.show(False); sc.world = s.world; sets.area((-4, -9, 7), (0, 0, 2.5), 1500, 4, (1, .95, .88)); B.box("wall", (0, 3, 3), (40, .1, 30), B.mat("8FD3CC", .9), None, 0); shoot(ROOT / "characters/moods.jpg", 1920, 1240, 0, 3.12, 16.5, 0)
else: p = stand(what, 0, "happy", .4, -8); shoot(ROOT / "characters" / what / "portrait.jpg", 900, 1100, 0, p.eye_height() * .62, 9.5)
