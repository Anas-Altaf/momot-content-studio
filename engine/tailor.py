"""Fabric and shaping helpers for clothes: scanned cloth materials, folds and smooth shells."""
import re
from scipy.sparse import coo_matrix
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import assets
from actor import *

def cloth(name, tint=None, size=6.0, bump=.35, dark=0.0, sheen=.3, rough=.9, contrast=.6):
    """A scanned fabric wrapped on from three sides, fixed to the garment so it never slides."""
    key = ("cloth", name, tint, size, dark)
    from base import _mats
    if key in _mats: return _mats[key]
    F = assets.texture(name); m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; a = N.new("ShaderNodeAttribute"); a.attribute_name = "pref"; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (size,) * 3; L.new(a.outputs["Vector"], mp.inputs[0])
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(F["Diffuse"]), check_existing=True); t.projection = "BOX"; t.projection_blend = .25; L.new(mp.outputs[0], t.inputs[0]); src = t.outputs[0]; bw = N.new("ShaderNodeRGBToBW"); L.new(src, bw.inputs[0])
    if tint:
        px = np.empty(len(t.image.pixels), np.float32); t.image.pixels.foreach_get(px); mean = float((px.reshape(-1, 4)[::7, :3] ** 2.2 @ np.array([.2126, .7152, .0722])).mean()); d = N.new("ShaderNodeMath"); d.operation = "MULTIPLY"; d.inputs[1].default_value = 1 / max(mean, .01); L.new(bw.outputs[0], d.inputs[0]); w = N.new("ShaderNodeMath"); w.operation = "POWER"; w.inputs[1].default_value = contrast; L.new(d.outputs[0], w.inputs[0]); s = N.new("ShaderNodeVectorMath"); s.operation = "SCALE"; s.inputs[0].default_value = lin(tint)[:3]; L.new(w.outputs[0], s.inputs["Scale"]); src = s.outputs[0]
    L.new(src, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough; p.inputs["Sheen Weight"].default_value = sheen; p.inputs["Sheen Roughness"].default_value = .35; p.inputs["Specular IOR Level"].default_value = .25; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .004; L.new(bw.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); _mats[key] = m; return m

fold = lambda x, q=1.6: np.maximum(0, np.sin(x)) ** q
step_ = lambda x, w: np.clip(x / w + .5, 0, 1) ** 2 * (3 - 2 * np.clip(x / w + .5, 0, 1))
def shell(f, lo, hi, step, soft=.8):
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / step).astype(int) + 1; G = np.stack(np.meshgrid(*[lo[i] + step * np.arange(n[i]) for i in range(3)], indexing="ij"), -1).astype(np.float32); D = gaussian_filter(f(G), soft); v, t, _, _ = marching_cubes(D, 0, spacing=(step,) * 3, gradient_direction="ascent"); return relax(v + lo, t), t
def links(f, n): e = np.vstack([f[:, [i, (i + 1) % f.shape[1]]] for i in range(f.shape[1])]); A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); A.data[:] = 1; return A, np.maximum(1, np.asarray(A.sum(1)).ravel())[:, None]
def relax(v, t, n=30):
    """Slide points along the surface until the triangles are even. Uneven slivers fold over when cloth bends."""
    A, d = links(t, len(v)); v = v.copy()
    for i in range(n):
        q = (A @ v) / d - v; c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); N = np.zeros_like(v); [np.add.at(N, t[:, k], c) for k in range(3)]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); v = v + .55 * (q - N * (q * N).sum(1, keepdims=True)) + (.10 * N * (q * N).sum(1, keepdims=True) if i % 6 == 0 else 0)
    return v
def along(P, a, b):
    """Position along a limb (0-1), distance from its axis and angle round it."""
    a, b = np.array(a), np.array(b); ax = b - a; L = np.linalg.norm(ax); ax = ax / L; q = P - a; t = q @ ax; r = q - t[..., None] * ax; u = np.cross(ax, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(ax, u); return t / L, np.linalg.norm(r, axis=-1), np.arctan2(r @ w, r @ u)
