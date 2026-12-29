"""Real bodies for the human cast: anatomy, hands, jeans and shoes from a professional film character.

Snow is (CC-BY) Blender Foundation | studio.blender.org. Credit is required wherever the result is published.
The source files are read once and kept as plain numbers in .studio/assets/bodies; everything after that is computed here,
so a body can be given any proportions and any pose."""
import re, zipfile
import numpy as np, bpy
import assets

SRC = {"snow": ("https://studio.blender.org/download-source/files/f0/18/f018ab9b9af1b33ce5ce1ae13fa7582b-6.zip", {"body": "GEO-snow-body", "jeans": "GEO-snow-pants", "shoe": "GEO-snow-shoes_base", "sole": "GEO-snow-shoes_bottom", "lace": "GEO-snow-shoes_parts", "top": "GEO-snow-shirt"})}

def extract(who):
    """Run once per body, in a process of its own: opens the source file and writes the numbers."""
    url, parts = SRC[who]; D = assets.CACHE / "actors" / who; f = D / url.rsplit("/", 1)[1]
    if not f.exists(): assets._get(url, f)
    if f.suffix == ".zip" and not list(D.rglob("*.blend")): zipfile.ZipFile(f).extractall(D)
    bpy.ops.wm.open_mainfile(filepath=str(next(D.rglob("*.blend"))), load_ui=False, use_scripts=False); out = {}; R = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.startswith("RIG-"))
    B = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in R.data.bones if b.use_deform}; used = set(); G = {}
    for k, n in parts.items():
        o = bpy.data.objects[n]; me = o.data; mirror = any(m.type == "MIRROR" for m in o.modifiers); V = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]); names = [g.name for g in o.vertex_groups]
        w = {}
        for i, v in enumerate(me.vertices):
            for g in v.groups:
                if g.group < len(names) and names[g.group] in B and g.weight > 1e-4: w.setdefault(names[g.group], {})[i] = g.weight
        F = [list(p.vertices) for p in me.polygons]; mi = [p.material_index for p in me.polygons]; uv = np.array([l.uv[:] for l in me.uv_layers.active.data]) if me.uv_layers else np.zeros((sum(map(len, F)), 2))
        if mirror:
            n0 = len(V); V = np.r_[V, V * [-1, 1, 1]]; F2 = [[i + n0 for i in q[::-1]] for q in F]; s = 0; uv2 = []
            for q in F: uv2.append(uv[s:s + len(q)][::-1]); s += len(q)
            F += F2; mi = mi + mi; uv = np.r_[uv, np.concatenate(uv2)]; sw = lambda b: b[:-1] + ("R" if b[-1] == "L" else "L") if b[-2:] in (".L", ".R") else b
            half = {b: dict(d) for b, d in w.items()}
            for b, d in half.items():
                for i, x in d.items(): w.setdefault(sw(b), {})[i + n0] = x
        used |= set(w); G[k] = (V, F, mi, uv, w); mats = [m.name if m else "" for m in me.materials]; out[k + "_mats"] = np.array(mats or [""])
    names = sorted(used); ix = {b: i for i, b in enumerate(names)}
    for k, (V, F, mi, uv, w) in G.items():
        W = np.zeros((len(V), len(names)), np.float32)
        for b, d in w.items(): W[list(d), ix[b]] = list(d.values())
        out.update({k + "_v": V.astype(np.float32), k + "_n": np.array([len(q) for q in F]), k + "_f": np.concatenate(F), k + "_m": np.array(mi), k + "_uv": uv.astype(np.float32), k + "_w": W})
    out["bones"] = np.array(names); out["heads"] = np.array([B[b][0] for b in names]); out["tails"] = np.array([B[b][1] for b in names]); d = assets.CACHE / "bodies"; d.mkdir(parents=True, exist_ok=True)
    for im in bpy.data.images:
        if im.size[0] and re.search(r"skin_diffuse|skin_normal|skin_roughness|pants_|shoes_|body_diffuse|body_norm|body_rough|jeans|shoes", im.name) and im.source in ("FILE", "TILED") and not (im.source == "TILED"):
            im.file_format = "PNG"; im.filepath_raw = str(d / f"{who}-{re.sub('TEX-|rain_|snow_', '', im.name).split('.png')[0]}.png")
            try: im.save()
            except Exception as e: print("image", im.name, e)
    print("IMAGES", [(i.name, i.source, i.size[:]) for i in bpy.data.images]); np.savez_compressed(d / f"{who}.npz", **out); print("RESULT", who, {k: len(v[0]) for k, v in G.items()}, len(names))


# ---- a body at any proportions
SIDES = {"L": 1, "R": -1}; FING = ("Index", "Middle", "Ring", "Pinky", "Thumb")
CHAIN = [("pelvis", None), ("belly", "pelvis"), ("chest", "belly"), ("upper", "chest"), ("neck", "upper")] + [(k + s, (p + s) if p not in ("upper", "pelvis") else p) for s in "LR" for k, p in
        [("clav", "upper"), ("arm", "clav"), ("arm2", "arm"), ("fore", "arm2"), ("fore2", "fore"), ("hand", "fore2")] + [(f"{f}{i}", f"{f}{i-1}" if i > 1 else "hand") for f in FING for i in (1, 2, 3)] + [("thigh", "pelvis"), ("thigh2", "thigh"), ("shin", "thigh2"), ("shin2", "shin"), ("foot", "shin2"), ("toe", "foot")]]
NAMES = [n for n, _ in CHAIN]; IDX = {n: i for i, n in enumerate(NAMES)}; PAR = [IDX[p] if p else -1 for _, p in CHAIN]
def canon(b):
    """The name used here for a bone of either source."""
    s = b[-1] if b[-2:] in (".L", ".R") else ""; n = b[4:-2] if s else b[4:]
    for pat, k in ((r"(Finger_)?(COR-)?(Thumb|Index|Middle|Ring|Pinky)_?(\d)$", None), (r"Finger_.*Carpal|Hand|Wrist", "hand"), (r"(COR-)?Up?perarm(_1|1|_Top|_Front|_Bot)|UpperArm_1", "arm"), (r"(COR-)?Up?perarm.*|UpperArm.*|COR-Elbow.*", "arm2"), (r"Forearm_?1|COR-Forearm.*Bot|COR-Forearm.*", "fore"), (r"Forearm_?2", "fore2"),
                   (r"(COR-)?(Clavicle|Shoulder).*", "clav"), (r"Thigh_?1|COR-Thigh.*|.*Butt.*", "thigh"), (r"Thigh_?2", "thigh2"), (r"(Shin|Knee)_?1|COR-(Shin|Knee).*", "shin"), (r"(Shin|Knee)_?2", "shin2"), (r"Foot.*|COR-(Foot|Ankle).*|Heel.*", "foot"), (r"Toes?.*", "toe"), (r"Hips|Pelvis|Hip_Center", "pelvis"), (r"Spine1?$", "belly"), (r"Spine2|RibCage", "chest"), (r"Spine3|Chest|.*[Cc]hest.*", "upper"), (r"Neck", "neck")):
        m = re.match(pat, n)
        if m: k = f"{m[3]}{min(int(m[4]) - (1 if (m[3] != 'Thumb' and 'Finger_' not in n and False) else 0), 3)}" if k is None else k; return k + s if k in ("hand", "arm", "arm2", "fore", "fore2", "clav", "thigh", "thigh2", "shin", "shin2", "foot", "toe") or k[-1] in "123" else k
    return "neck"
def Rm(axis, deg):
    a = np.radians(deg); x, y, z = np.array(axis, float) / np.linalg.norm(axis); c, s = np.cos(a), np.sin(a); C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
class Body:
    """rest: joint positions; parts: name -> (vertices, faces per polygon, material index, uv, weights)."""
    def __init__(self, who, scale=.72, girth=1.0, leg=1.0, arm=1.0, shoulders=1.0, hands=1.12, feet=1.10, limb=1.0, torso=1.0):
        f = assets.CACHE / "bodies" / f"{who}.npz"
        if not f.exists():
            import subprocess, sys; subprocess.run([sys.executable, __file__, who], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        D = np.load(f); bones = [str(b) for b in D["bones"]]; to = [IDX[canon(b)] for b in bones]; M = np.zeros((len(bones), len(NAMES)), np.float32); M[np.arange(len(bones)), to] = 1; H = {}
        for b, h, t in zip(bones, D["heads"], D["tails"]):
            k = canon(b)
            if "COR" in b or "Carpal" in b or (k == "pelvis" and "Hip_C" in b) or (k == "neck" and "Neck" not in b): continue
            if k not in H: H[k] = np.array(h, float)
        R0 = np.array([H[n] for n in NAMES]); g = lambda n: n.rstrip("LR") if n[-1] in "LR" and n not in ("pelvis",) else n
        lf, gf = {}, {}
        for n in NAMES:
            k = g(n); f3 = k[:-1] in FING; lf[n] = scale * (leg if k in ("thigh2", "shin", "shin2", "foot") else arm if k in ("arm2", "fore", "fore2", "hand") else shoulders if k in ("arm", "clav") else hands if f3 or k == "hand!" else feet if k == "toe" else torso if k in ("belly", "chest", "upper", "neck") else 1)
            gf[n] = scale * (hands if f3 or k == "hand" else feet if k in ("foot", "toe") else limb if k in ("arm", "arm2", "fore", "fore2", "thigh", "thigh2", "shin", "shin2") else girth)
        R1 = np.zeros_like(R0)
        for i, n in enumerate(NAMES): R1[i] = R0[i] * scale if PAR[i] < 0 else R1[PAR[i]] + (R0[i] - R0[PAR[i]]) * lf[n]
        kids = {i: [j for j in range(len(NAMES)) if PAR[j] == i] for i in range(len(NAMES))}; main = {"clav": "arm", "pelvis": "belly", "upper": "neck", "hand": "Middle1"}; A = np.zeros((len(NAMES), 3, 3))
        for i, n in enumerate(NAMES):
            k = g(n); c = [j for j in kids[i] if NAMES[j].rstrip("LR") == main.get(k, "")] or kids[i]; ax = R0[c[0]] - R0[i] if c else (R0[i] - R0[PAR[i]]); L = max(np.linalg.norm(ax), 1e-6); ax = ax / L; al = (np.linalg.norm(R1[c[0]] - R1[i]) / L) if c else gf[n]; al = gf[n] if k in ("hand", "foot", "toe") or L < .01 else al; A[i] = gf[n] * np.eye(3) + (al - gf[n]) * np.outer(ax, ax)
        self.parts = {}; low = []
        for k in ("body", "jeans", "shoe", "sole", "lace", "top"):
            if k + "_v" not in D: continue
            W = D[k + "_w"] @ M; W = W / np.maximum(W.sum(1, keepdims=True), 1e-6); v = D[k + "_v"].astype(float); v = np.einsum("vb,vbi->vi", W, np.einsum("bij,vbj->vbi", A, v[:, None] - R0[None]) + R1[None]); self.parts[k] = [v, D[k + "_n"], D[k + "_f"], D[k + "_m"], D[k + "_uv"], W]
        z = min(self.parts[k][0][:, 2].min() for k in ("shoe", "sole") if k in self.parts); self.rest = R1 - [0, 0, z]; self.mats = {k: [str(x) for x in D[k + "_mats"]] for k in self.parts}
        for p in self.parts.values(): p[0] = p[0] - [0, 0, z]
        self.J = {n: self.rest[i] for i, n in enumerate(NAMES)}
    def solve(self, Q, root=(0, 0, 0)):
        """Turns per joint, in the axes of the rest pose, to world matrices: (rotations, positions)."""
        G = np.zeros((len(NAMES), 3, 3)); P = np.zeros((len(NAMES), 3))
        for i, n in enumerate(NAMES):
            q = Q.get(n); p = PAR[i]
            if p < 0: G[i] = q if q is not None else np.eye(3); P[i] = self.rest[i] + root
            else: G[i] = G[p] @ q if q is not None else G[p]; P[i] = P[p] + G[p] @ (self.rest[i] - self.rest[p])
        return G, P
    def skin(self, v, W, G, P): T = P - np.einsum("bij,bj->bi", G, self.rest); return np.einsum("vij,vj->vi", np.einsum("vb,bij->vij", W, G), v) + W @ T
if __name__ == "__main__":
    import sys; extract(sys.argv[1])
