"""Real materials and places from Poly Haven: scanned textures, scanned objects and photographed 360-degree locations.
Everything there is CC0: free for commercial work, no credit required. Files download once into .studio/assets/ and are not committed."""
import json, pathlib, subprocess, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[1]; CACHE = ROOT / ".studio/assets"
def _get(url, dst):
    if dst.exists() and dst.stat().st_size: return dst
    dst.parent.mkdir(parents=True, exist_ok=True); part = dst.with_name(dst.name + ".part"); subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(part), url], check=True); part.rename(dst); return dst
def files(name):
    p = _get(f"https://api.polyhaven.com/files/{name}", CACHE / "index" / f"{name}.json"); return json.loads(p.read_text())
def texture(name, res="1k"):
    """Paths for a scanned material: Diffuse, nor_gl, Rough."""
    F = files(name); out = {}
    for k in ("Diffuse", "nor_gl", "Rough"):
        if k in F: f = F[k][res]; q = f.get("jpg") or f.get("png"); out[k] = _get(q["url"], CACHE / "textures" / name / f"{k}_{res}.{q['url'].rsplit('.', 1)[1]}")
    return out
def light(name, res="2k"): return _get(files(name)["hdri"][res]["hdr"]["url"], CACHE / "places" / f"{name}_{res}.hdr")
def photo(name): return _get(files(name)["tonemapped"]["url"], CACHE / "places" / f"{name}.jpg")
def model(name, res="1k"):
    """A scanned object as a glTF file with its textures beside it."""
    g = files(name)["gltf"][res]["gltf"]; d = CACHE / "models" / name; m = _get(g["url"], d / g["url"].rsplit("/", 1)[1])
    for rel, f in g["include"].items(): _get(f["url"], d / rel)
    return m
