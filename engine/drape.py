"""Cloth that behaves like cloth. A garment is cut a little too long for the body, hung on it, and settles into its own folds;
then it is simulated against the moving body for every frame. Units are the body's metres; the front is -y."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes

def tri(cnt, idx):
    st = np.r_[0, np.cumsum(cnt)[:-1]]; out = []
    for k in np.unique(cnt): b = st[cnt == k]; [out.append(np.stack([idx[b], idx[b + i], idx[b + i + 1]], 1)) for i in range(1, k - 1)]
    return np.concatenate(out)
def normals(v, t):
    c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = np.stack([sum(np.bincount(t[:, k], c[:, a], len(v)) for k in range(3)) for a in range(3)], 1); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def edges(t): e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); return np.unique(e, axis=0)
def adj(e, n): A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); return A, np.maximum(1, np.asarray(A.sum(1)).ravel())[:, None]
def boundary(t): e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); return u[c == 1]
def bends(t):
    """Pairs of points that face each other across every shared edge."""
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); o = np.concatenate([t[:, 2], t[:, 0], t[:, 1]]); k = np.lexsort((e[:, 1], e[:, 0])); e, o = e[k], o[k]; s = (e[1:] == e[:-1]).all(1); return np.stack([o[:-1][s], o[1:][s]], 1)
def offset_shell(bv, bt, off, keep, step=.0085, soft=1.6, lo=None, hi=None):
    """A smooth garment surface at distance off(points) from the body, open where keep(points) is false."""
    n = normals(bv, bt); c = bv[bt].mean(1); P0 = np.r_[bv, c]; N0 = np.r_[n, np.cross(bv[bt[:, 1]] - bv[bt[:, 0]], bv[bt[:, 2]] - bv[bt[:, 0]])]; N0 /= np.maximum(np.linalg.norm(N0, axis=1, keepdims=True), 1e-12); T = cKDTree(P0)
    lo = P0.min(0) - .07 if lo is None else np.array(lo); hi = P0.max(0) + .07 if hi is None else np.array(hi); k = np.ceil((hi - lo) / step).astype(int) + 1; G = np.stack(np.meshgrid(*[lo[i] + step * np.arange(k[i]) for i in range(3)], indexing="ij"), -1); Q = G.reshape(-1, 3); d, i = T.query(Q, k=4, distance_upper_bound=.09); bad = ~np.isfinite(d[:, 0]); i = np.where(np.isfinite(d), i, 0); d = np.where(np.isfinite(d), d, .09); sg = np.sign(((Q[:, None] - P0[i]) * N0[i]).sum(-1) / np.maximum(d, 1e-6) ** 1.5).sum(1); D = np.where(sg >= 0, d[:, 0], -d[:, 0]); D[bad] = .09
    D = gaussian_filter((D - off(Q)).reshape(k), soft); v, t, _, _ = marching_cubes(D, 0, spacing=(step,) * 3, gradient_direction="ascent"); v = v + lo; A, dg = adj(edges(t), len(v))
    from tailor import relax
    v = relax(v, t, 40); ok = keep(v); t = t[ok[t].all(1)]; lab = coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(len(v),) * 2); from scipy.sparse.csgraph import connected_components; _, L = connected_components(lab, False); big = np.bincount(L[t[:, 0]]).argmax(); t = t[L[t[:, 0]] == big]; u, t = np.unique(t, return_inverse=True); v, t = v[u], t.reshape(-1, 3); _, i = T.query(v); return v, (t if (normals(v, t) * N0[i]).sum(1).mean() > 0 else t[:, ::-1])           # faces always look outwards

class Cloth:
    def __init__(self, v, t, W, stretch=None, pin=None, body_=.34, reach=.030, bend=.30, gravity=.0011, thick=.0035, keep=.010, far=.026):
        """stretch(mid, dir) -> how much longer than fitted the cloth is cut there. pin: 0-1 per point, 1 follows the body exactly."""
        self.v, self.t, self.W, self.n = v, t, W, len(v); E = edges(t); Bn = bends(t); L = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); d = (v[E[:, 1]] - v[E[:, 0]]) / L[:, None]; N_ = normals(v, t); near = cKDTree(v).query(v, k=60)[1][:, 1:]; dl = np.linalg.norm(v[near] - v[:, None], axis=2); rg_ = np.argsort(abs(dl - reach), 1)[:, :7]; a_ = np.repeat(np.arange(len(v)), 7); b_ = np.take_along_axis(near, rg_, 1).ravel(); ok = ((N_[a_] * N_[b_]).sum(1) > .75) & (abs(np.linalg.norm(v[a_] - v[b_], axis=1) - reach) < .008) & (a_ < b_); Bn = np.r_[Bn, np.stack([a_[ok], b_[ok]], 1)]; s = stretch((v[E[:, 0]] + v[E[:, 1]]) / 2, d) if stretch else 1.0
        Lb = np.linalg.norm(v[Bn[:, 0]] - v[Bn[:, 1]], axis=1); self.I = np.r_[E[:, 0], Bn[:, 0]]; self.K = np.r_[E[:, 1], Bn[:, 1]]; self.r = np.r_[L * s, Lb * 1.03]; self.k = np.r_[np.ones(len(E)), np.full(len(Bn) - ok.sum(), bend), np.full(ok.sum(), body_)]; m = len(self.I); self.C = coo_matrix((np.r_[np.ones(m), -np.ones(m)], (np.r_[self.I, self.K], np.tile(np.arange(m), 2))), shape=(self.n, m)).tocsr()
        w = np.asarray(abs(self.C) @ self.k).ravel(); self.dv = (1.35 / np.maximum(w, 1))[:, None] * .5 * 1.0; self.ne = len(E); self.pin = np.zeros(self.n) if pin is None else pin; self.free = (1 - self.pin)[:, None]; self.g = gravity; self.th = thick; self.keep = keep; self.far = far; self.A, self.dg = adj(E, self.n); self.x = None
    def solve(self, x, target, body, bn, iters, g=None, tree=None):
        tree = tree or cKDTree(body); g = self.g if g is None else g; idx = None; y0 = x.copy()
        for it in range(iters):
            x = x + self.free * np.array([0, 0, -g]) * (.6 if it > iters * .7 else 1); d = x[self.K] - x[self.I]; L = np.sqrt((d * d).sum(1)); q = (L - self.r) / np.maximum(L, 1e-9); q[self.ne:] = np.minimum(q[self.ne:], 0) + .15 * np.maximum(q[self.ne:], 0); x = x + self.free * self.dv * (self.C @ ((q * self.k)[:, None] * d)) ; x = x + self.keep * self.free * (target - x)
            if it % 4 == 0 or idx is None: dist, idx = tree.query(x, k=3); wt = 1 / (dist + 2e-3); wt /= wt.sum(1, keepdims=True); bp = (body[idx] * wt[..., None]).sum(1); nn = (bn[idx] * wt[..., None]).sum(1); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
            h = ((x - bp) * nn).sum(1); push = np.clip(self.th - h, 0, .02); push[dist[:, 0] > .05] = 0; x = x + self.free * push[:, None] * nn; o = x - target; l = np.linalg.norm(o, axis=1, keepdims=True); x = target + o * np.minimum(1, self.far / np.maximum(l, 1e-9)); x = np.where(self.pin[:, None] > .999, target, x)
        return x
