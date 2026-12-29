"""Sculpting with maths: soft blends of simple volumes turned into one smooth skin. Used for hands, ears, shoes and hoods."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
from base import *

def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def sphere(P, c, r): return np.linalg.norm(P - np.array(c), axis=-1) - r
def ellipsoid(P, c, r): q = (P - np.array(c)) / np.array(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.array(r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def capsule(P, a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float); rb = ra if rb is None else rb; ba = b - a; h = np.clip(((P - a) @ ba) / (ba @ ba), 0, 1); return np.linalg.norm(P - a - h[..., None] * ba, axis=-1) - (ra + (rb - ra) * h)
def torus(P, c, R, r, sx=1, sy=1, sz=1): q = P - np.array(c); d = np.sqrt((q[..., 0] / sx) ** 2 + (q[..., 1] / sy) ** 2) - R; return np.sqrt((d * min(sx, sy)) ** 2 + (q[..., 2] / sz) ** 2) - r
def union(ds, k):
    o = ds[0]
    for d in ds[1:]: o = smin(o, d, k)
    return o

def solid(name, f, lo, hi, m, parent=None, step=.01, soften=.6, colour=None, uvs=None):
    """Turn a distance function into a mesh object. colour(P) may return per-vertex RGB (linear)."""
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / step).astype(int) + 1; ax = [lo[i] + step * np.arange(n[i]) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing="ij"), -1); D = f(G)
    if soften: D = gaussian_filter(D, soften)
    v, t, nrm, _ = marching_cubes(D, 0, spacing=(step,) * 3, gradient_direction="ascent"); v = v + lo; uv = None if uvs is None else np.stack([np.arctan2(v[:, 0], -v[:, 1]) * .18 * uvs, v[:, 2] * uvs], -1); o = np_mesh(name, v, t, m, parent, uv)
    if colour is not None: paint(o, colour(v))
    return o

def np_mesh(name, v, f, m, parent=None, uv=None, smooth_=True):
    """Fast mesh from arrays. f is (n,3) or (n,4). uv is per vertex."""
    me = bpy.data.meshes.new(name); f = np.asarray(f); k = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype=np.int32))
    if uv is not None: l = me.uv_layers.new(name="UVMap"); l.uv.foreach_set("vector", np.asarray(uv, np.float32)[f.ravel()].ravel())
    me.update(calc_edges=True); me.validate()
    if smooth_: me.shade_smooth()
    me.materials.append(m) if m else None; return link(bpy.data.objects.new(name, me), parent)
def move(o, v): o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); o.data.update()
def paint(o, rgb, name="Col"):
    a = o.data.color_attributes.get(name) or o.data.color_attributes.new(name, "FLOAT_COLOR", "POINT"); c = np.ones((len(o.data.vertices), 4), np.float32); c[:, :3] = rgb; a.data.foreach_set("color", c.ravel())
def grid_faces(n, m, wrap=False, flip=False):
    """Quads for n rows of m vertices."""
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m if wrap else m - 1), indexing="ij"); j2 = (j + 1) % m; q = np.stack([i * m + j, i * m + j2, (i + 1) * m + j2, (i + 1) * m + j], -1).reshape(-1, 4); return q[:, ::-1] if flip else q
rgb = lambda h: np.array(lin(h)[:3])
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
