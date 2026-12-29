"""Render stills. usage: stills.py <out_dir> <format> <mood,mood,...> [scale] [samples]"""
import sys, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, canopy as K
out, fmt, moods = sys.argv[1:4]; scale = float(sys.argv[4]) if len(sys.argv) > 4 else .5; samples = int(sys.argv[5]) if len(sys.argv) > 5 else 16
K.start(); F = K.THEME["formats"][fmt]; x = F["host"][0]
K.forest(stage_x=x); K.light((x, 0, 1.2)); K.camera(fmt); K.quality(fmt, scale, samples); m = K.Momo(F["host"])
for name in moods.split(","):
    t = time.time(); m.pose(**K.MOODS[name]); bpy.context.scene.render.filepath = str(pathlib.Path(out).resolve() / f"{fmt}-{name}.png")
    bpy.ops.render.render(write_still=True); print(f"RESULT {fmt} {name} {time.time() - t:.1f}s", flush=True)
