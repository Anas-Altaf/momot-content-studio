/* The workshop for films without characters. Nothing here has a look: no colours, no icons, no layouts. The film brings those.
   A film is a pure function of time: S.seek(t) must always draw the same picture for the same t. So no clock, no timers, no Math.random.

   Two ways to animate, freely mixed:
     S.tl.to(thing, {...}, S.at("word"))        GSAP on elements, or on plain objects that hold the state of the drawing
     S.frame(t => { draw(state, t) })           called for every frame, after the timeline has moved                                   */
(() => {
const M = window.META, W = M.w, H = M.h, words = M.words, norm = w => w.toLowerCase().replace(/[^\p{L}\p{M}\p{N}']/gu, ""), RTL = /[\u0600-\u06ff]/;
const S = window.S = { W, H, dur: M.dur, fps: M.fps, fmt: M.fmt, tall: M.tall ?? H > W, u: Math.min(W, H) / 1080, words, cues: [], data: window.DATA || {}, _f: [] };
gsap.registerPlugin(...["MorphSVGPlugin", "DrawSVGPlugin", "MotionPathPlugin", "SplitText", "CustomEase"].map(k => window[k]).filter(Boolean)); gsap.ticker.sleep && gsap.ticker.sleep();
S.tl = gsap.timeline({ paused: true });
/** Solid things, made once by forge.py from the icons. S.object("bank", "#3FB8DC") gives the picture, or asks for it to be made. */
S.solid = M.finish === "solid"; S.needs = new Map(); const OBJ = {}; S.ready = Promise.all(Object.entries(M.objects || {}).map(([k, box]) => { const im = new Image(); im.src = `objects/${k}.webp`; return im.decode().then(() => OBJ[k] = { im, box }); }));
/** Real things of real.json: a logo, an app icon, an app's own screen ("easypaisa", "easypaisa-screen"). */
const REAL = {}; S.ready = Promise.all([S.ready, ...(M.real || []).map(k => { const im = new Image(); im.src = `real/${k}.webp`; return im.decode().then(() => REAL[k] = im); })]);
S.real = name => { if (REAL[name]) return REAL[name]; throw Error(`no real thing "${name}": add it to real.json and run ./studio real`); };
S.object = (name, col) => { const v = lab2hex(col), k = `${name}-${v.slice(1)}`; if (!OBJ[k] && !S.needs.has(k)) S.needs.set(k, { name, col: v, own: !!S.own?.has(name), px: 640, parts: (S.ICON?.[name] || []).map(q => [q.q, q.d, q.w]) }); return OBJ[k]; };
const lab2hex = v => { const x = document.createElement("canvas").getContext("2d"); x.fillStyle = v; return x.fillStyle.toUpperCase(); };

// ---------- time
/** Seconds of a moment: 2.5, "word", "word#2" (second use), "word+0.3", "end-1". Capitals count unless #n is given. */
const bare = w => w.replace(/^[.,!?;:'"“”«»۔،؟؛]+|[.,!?;:'"“”«»۔،؟؛]+$/g, "");          // a word without its punctuation, in any script
S.at = x => {
  if (typeof x === "number") return x;
  const m = x.match(/^(.+?)(?:#(\d+))?([+-][\d.]+)?$/), w = m[1], n = +(m[2] || 1), d = +(m[3] || 0); if (w === "end") return S.dur + d;
  if (M.marks && w + (m[2] ? "#" + m[2] : "") in M.marks) { const k = M.marks[w + (m[2] ? "#" + m[2] : "")].match(/^(.+?)(?:#(\d+))?$/), all = words.filter(q => norm(q.w) === norm(k[1])), same = all.filter(q => bare(q.w) === k[1]), q = !k[2] && same.length ? same[0] : all[(k[2] || 1) - 1]; if (!q) throw Error(`"${k[0]}", the mark for "${x}", is not in the script`); return q.s + M.lead + d - .06; }          // the film is spoken in another language
  const hit = words.filter(q => norm(q.w) === norm(w)), same = hit.filter(q => bare(q.w) === w), q = !m[2] && same.length ? same[0] : hit[n - 1];
  if (!q) throw Error(`"${x}" is not in the script`); return q.s + M.lead + d - .06; };
/** The moments of a film by name: S.marks({ plug: .1, sys: -.1 }) gives T.plug, T.sys in seconds, with a small shift each. Which word a name stands for is in "marks" of episode.json and of each langs/*.json. */
S.marks = o => Object.fromEntries(Object.entries(o).map(([k, d]) => { if (!(k in (M.marks || {}))) throw Error(`marks: no word is given for "${k}"`); return [k, S.at(k) + d]; }));
/** When a word has been said. */
S.after = x => { const t = S.at(x) + .06, q = words.find(w => Math.abs(w.s + M.lead - t) < .002); return q ? q.e + M.lead : t; };
S.frame = f => (S._f.push(f), f);
S.seek = t => { S.t = t; S.tl.time(t, false); for (const f of S._f) f(t); };
/** A sound at a moment. Kinds are in engine/score.py. */
S.cue = (kind, t, o = {}) => S.cues.push({ kind, t: +S.at(t).toFixed(3), ...o });

// ---------- numbers
const clamp = S.clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)); S.mix = (a, b, k) => a + (b - a) * k; S.smooth = x => (x = clamp(x), x * x * (3 - 2 * x)); S.ease = (n, x) => gsap.parseEase(n)(clamp(x));
/** 0 to 1 between two moments, eased. */
S.go = (t, a, b, e = "power2.inOut") => S.ease(e, (t - a) / Math.max(1e-6, b - a));
/** Overshoot that settles. bounce 0 is none, .3 lively, .6 playful. x is seconds since the start. */
S.spring = (x, time = .5, bounce = .25) => { if (x <= 0) return 0; const z = 1 - bounce, w = 6.6 / time, d = w * Math.sqrt(Math.max(1e-4, 1 - z * z)); return 1 - Math.exp(-z * w * x) * (Math.cos(d * x) + z * w / d * Math.sin(d * x)); };
S.rnd = (seed = 1) => () => { let t = seed += 0x6D2B79F5; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/** Slow, natural wandering between -1 and 1. */
S.drift = (t, seed = 0) => (Math.sin(t * .9 + seed * 2.1) + Math.sin(t * .53 + seed * 5.3) * .8 + Math.sin(t * 1.7 + seed * 1.3) * .3) / 2.1;

// ---------- colour, mixed the way eyes do (OKLab)
const lin = c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4, gam = c => c <= .0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - .055, memo = new Map();
const lab = h => { if (Array.isArray(h)) return h; if (memo.has(h)) return memo.get(h); let x = h.replace("#", ""), al = 1; if (h[0] === "r") { const v = h.match(/[\d.]+/g).map(Number); al = v[3] ?? 1; x = v.slice(0, 3).map(n => Math.round(n).toString(16).padStart(2, "0")).join(""); } if (x.length === 3) x = [...x].map(c => c + c).join(""); const [r, g, b] = [0, 2, 4].map(i => lin(parseInt(x.slice(i, i + 2), 16) / 255)), l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b), o = [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s, x.length > 6 ? parseInt(x.slice(6, 8), 16) / 255 : al]; if (memo.size > 5000) memo.clear(); memo.set(h, o); return o; };
const css = ([L, A, B, a = 1]) => { const l = (L + .3963377774 * A + .2158037573 * B) ** 3, m = (L - .1055613458 * A - .0638541728 * B) ** 3, s = (L - .0894841775 * A - 1.291485548 * B) ** 3, c = [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s].map(v => Math.round(255 * clamp(gam(clamp(v))))); return `rgba(${c},${+a.toFixed(4)})`; };
S.mixc = (a, b, k) => { a = lab(a); b = lab(b); k = clamp(k); return css(a.map((v, i) => v + (b[i] - v) * k)); };
/** Along several colours: S.ramp(["#..", "#..", "#.."], .4) */
S.ramp = (cs, k) => { const x = clamp(k) * (cs.length - 1), i = Math.min(cs.length - 2, Math.floor(x)); return S.mixc(cs[i], cs[i + 1], x - i); };
/** Lighter (+) or darker (-) without going grey; a is opacity. */
S.tone = (c, l = 0, a = 1) => { const [L, A, B] = lab(c), k = 1 - Math.max(0, l) * .5; return css([clamp(L + l), A * k, B * k, a]); };

// ---------- drawing surfaces
/** A canvas as large as the film. scale 2 draws finer. */
S.canvas = (parent = document.body, z = 0, scale = 1) => { const c = document.createElement("canvas"); c.width = W * scale; c.height = H * scale; c.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;z-index:${z}`; (typeof parent === "string" ? document.querySelector(parent) : parent).append(c); const x = c.getContext("2d"); x.scale(scale, scale); return x; };
S.svg = (tag, attrs = {}, parent) => { const e = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent && (typeof parent === "string" ? document.querySelector(parent) : parent).append(e); return e; };
/** Soft light: a round glow with no hard edge. Use mode "lighter" on dark grounds, "source-over" on light ones. */
const spr = new Map();
S.glow = (x, cx, cy, r, col, a = 1, mode = "lighter") => { if (a <= .003 || r <= 0) return; const v = lab(col); col = css([Math.round(v[0] * 40) / 40, Math.round(v[1] * 50) / 50, Math.round(v[2] * 50) / 50, 1]); a *= v[3] ?? 1; let s = spr.get(col); if (!s) { s = document.createElement("canvas"); s.width = s.height = 128; const g = s.getContext("2d"), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); for (let i = 0; i <= 10; i++) q.addColorStop(i / 10, S.tone(col, 0, (1 - i / 10) ** 2.4)); g.fillStyle = q; g.fillRect(0, 0, 128, 128); spr.set(col, s); } const m = x.globalCompositeOperation, o = x.globalAlpha; x.globalCompositeOperation = mode; x.globalAlpha = o * Math.min(1, a); x.drawImage(s, cx - r, cy - r, r * 2, r * 2); x.globalCompositeOperation = m; x.globalAlpha = o; };
/** Fine still grain: stops bands in smooth colours and takes away the plastic look. */
S.grain = (amount = .05, z = 90, blend = "overlay") => { const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d"), d = g.createImageData(256, 256), r = S.rnd(9); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = 255 * r(); d.data[i + 3] = 255; } g.putImageData(d, 0, 0); const e = document.createElement("div"); e.style.cssText = `position:absolute;inset:0;z-index:${z};opacity:${amount};mix-blend-mode:${blend};background:url(${c.toDataURL()});pointer-events:none`; document.body.append(e); S.frame(t => { const k = Math.floor(t * 12); e.style.backgroundPosition = `${(k * 97) % 256}px ${(k * 57) % 256}px`; }); return e; };
/** Lines that draw themselves (SVG). */
S.draw = (sel, t, d = .8, ease = "power2.inOut", gap = 0) => S.tl.fromTo(sel, { drawSVG: "0% 0%" }, { drawSVG: "0% 100%", duration: d, ease, stagger: gap }, S.at(t));

// ---------- camera
/** Moves over a world bigger than the frame. S.cam.to({x, y, z, r}, when, seconds, ease): x, y is the point in the middle, z the zoom.
    A long zoom looks even only when it multiplies: add even: true for that. */
S.camera = (x = W / 2, y = H / 2, z = 1, r = 0) => { const c = { x, y, z, r, sx: 0, sy: 0 };
  Object.defineProperty(c, "lz", { get: () => Math.log(c.z), set: v => { c.z = Math.exp(v); } });
  c.to = ({ even, ...v }, t, d = 1.2, ease = "power3.inOut") => { if (even && v.z) { v.lz = Math.log(v.z); delete v.z; } S.tl.to(c, { ...v, duration: d, ease, overwrite: false }, S.at(t)); return c; };
  c.cut = (v, t) => { S.tl.set(c, v, S.at(t)); return c; };
  /** A short, dying shake for impacts. */
  c.shakes = []; c.shake = (t, amount = 14, d = .5) => (c.shakes.push([S.at(t), amount, d]), c);
  c.apply = (ctx, t = S.t) => { let dx = 0, dy = 0; for (const [a, m, d] of c.shakes) if (t >= a && t < a + d) { const k = (1 - (t - a) / d) ** 2 * m; dx += k * Math.sin((t - a) * 71); dy += k * Math.cos((t - a) * 83); } ctx.translate(W / 2 + dx, H / 2 + dy); ctx.rotate(c.r); ctx.scale(c.z, c.z); ctx.translate(-c.x, -c.y); };
  c.style = () => `translate(${W / 2}px,${H / 2}px) rotate(${c.r}rad) scale(${c.z}) translate(${-c.x}px,${-c.y}px)`;
  c.view = (X, Y) => { const a = Math.cos(c.r), b = Math.sin(c.r), dx = (X - c.x) * c.z, dy = (Y - c.y) * c.z; return [W / 2 + dx * a - dy * b, H / 2 + dx * b + dy * a]; }; return c; };

// ---------- things that travel
/** A route: S.track("M0 0C..") or S.track([[x, y], ...]). at(u) gives [x, y, angle] for u from 0 to 1, at an even pace. */
S.track = d => { let P; if (Array.isArray(d)) P = d; else { const p = S.svg("path", { d }), L = p.getTotalLength(), n = Math.max(2, Math.ceil(L / 4)); P = Array.from({ length: n + 1 }, (_, i) => { const q = p.getPointAtLength(L * i / n); return [q.x, q.y]; }); }
  const D = [0]; for (let i = 1; i < P.length; i++) D.push(D[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const len = D[D.length - 1];
  return { len, pts: P, at: u => { const s = clamp(u) * len; let a = 0, b = D.length - 1; while (b - a > 1) { const m = a + b >> 1; D[m] <= s ? a = m : b = m; } const k = (s - D[a]) / Math.max(1e-6, D[b] - D[a]), p = P[a], q = P[b]; return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, Math.atan2(q[1] - p[1], q[0] - p[0])]; } }; };
/** Moments when things set off. rate(t) is how many a second; the answer is the same every time. */
S.births = (from, to, rate, seed = 1) => { const r = S.rnd(seed), out = []; let acc = r(); for (let t = from; t < to; t += 1 / 240) { acc += rate(t) / 240; while (acc >= 1) { acc -= 1; out.push({ t: t + r() / 240, i: out.length, k: r(), k2: r() }); } } return out; };

// ---------- depth without 3D: an isometric room
/** Units go right-down (x), left-down (y) and up (z). s is the size of one unit in pixels. */
S.iso = (s = 60, ox = 0, oy = 0) => { const cx = Math.cos(Math.PI / 6), sy = .5, p = (x, y, z = 0) => [ox + (x - y) * cx * s, oy + (x + y) * sy * s - z * s];
  const poly = (c, q) => { c.beginPath(); q.forEach((v, i) => i ? c.lineTo(v[0], v[1]) : c.moveTo(v[0], v[1])); c.closePath(); };
  const I = { s, p, poly,
    /** Draw flat artwork on a plane: "floor" (x right-down, y left-down), "left" (the side facing left-down) or "right". Inside, 1 unit = s pixels, y goes down. */
    on: (c, plane, x, y, z, fn) => { const [a, b] = p(x, y, z); c.save(); plane === "floor" ? c.transform(cx, sy, -cx, sy, a, b) : plane === "left" ? c.transform(cx, sy, 0, 1, a, b) : c.transform(cx, -sy, 0, 1, a, b); fn(c); c.restore(); },
    /** A block. (x, y, z) is its far bottom corner. col: one colour or {top, left, right}. soft rounds the edges a little. */
    box: (c, x, y, z, w, d, h, col, o = {}) => { const k = typeof col === "string" ? { top: S.tone(col, .10), left: S.tone(col, 0), right: S.tone(col, -.10) } : col, soft = o.soft ?? 3, A = p(x, y + d, z + h), B = p(x + w, y + d, z + h), C = p(x + w, y, z + h), D = p(x, y, z + h), E = p(x, y + d, z), F = p(x + w, y + d, z), G = p(x + w, y, z); c.lineJoin = "round"; c.lineWidth = soft;
      for (const [q, f] of [[[A, B, F, E], k.left], [[B, C, G, F], k.right], [[D, C, B, A], k.top]]) { poly(c, q); c.fillStyle = f; c.fill(); if (soft) { c.strokeStyle = f; c.stroke(); } }
      if (o.edge) { c.beginPath(); c.moveTo(...A); c.lineTo(...B); c.lineTo(...C); c.strokeStyle = o.edge; c.lineWidth = o.edgeWidth ?? 1.5; c.stroke(); } },
    /** The dark where a block meets the ground, and its soft shadow. */
    shadow: (c, x, y, w, d, col = "#000", a = .5, far = .5) => { for (let i = 6; i >= 1; i--) { const g = far * i / 6; poly(c, [p(x - g * .3, y - g * .3), p(x + w + g, y - g * .3), p(x + w + g, y + d + g), p(x - g * .3, y + d + g)]); c.lineJoin = "round"; c.fillStyle = S.tone(col, 0, a / 6); c.fill(); } } }; return I; };
/** The same solid blocks from any camera: yaw turns it (45 is the isometric corner, 0 looks at the front), pitch is how high it stands (90 is from above). Front, right side and top stay visible.
    x runs right, y comes towards you, z goes up. Same tools as S.iso: "left" is the front of a block, "right" its side. */
S.axo = (s = 60, yaw = 24, pitch = 26) => { const Y = yaw * Math.PI / 180, P = pitch * Math.PI / 180, K = 1 / Math.cos(P), a = Math.cos(Y) * K, b = Math.sin(Y) * K, q = Math.sin(P), I = S.iso(s), poly = I.poly, p = (x, y, z = 0) => [(x * a - y * b) * s, (x * b + y * a) * q * s - z * s];
  return Object.assign(I, { p, axo: true, round: K, flat: q, depth: (x, y) => (x * b + y * a), on: (c, plane, x, y, z, fn) => { const [u, v] = p(x, y, z); c.save(); plane === "floor" ? c.transform(a, b * q, -b, a * q, u, v) : plane === "left" ? c.transform(a, b * q, 0, 1, u, v) : c.transform(b, -a * q, 0, 1, u, v); fn(c); c.restore(); },
    box: (c, x, y, z, w, d, h, col, o = {}) => { const k = typeof col === "string" ? { top: S.tone(col, .10), left: S.tone(col, 0), right: S.tone(col, -.10) } : col, soft = o.soft ?? 3, A = p(x, y + d, z + h), B = p(x + w, y + d, z + h), C = p(x + w, y, z + h), D = p(x, y, z + h), E = p(x, y + d, z), F = p(x + w, y + d, z), G = p(x + w, y, z); c.lineJoin = "round"; c.lineWidth = soft; for (const [g, f] of [[[A, B, F, E], k.left], [[B, C, G, F], k.right], [[D, C, B, A], k.top]]) { poly(c, g); c.fillStyle = f; c.fill(); if (soft) { c.strokeStyle = f; c.stroke(); } } if (o.edge) { c.beginPath(); c.moveTo(...A); c.lineTo(...B); c.lineTo(...C); c.strokeStyle = o.edge; c.lineWidth = o.edgeWidth ?? 1.5; c.stroke(); } },
    shadow: (c, x, y, w, d, col = "#000", al = .5, far = .5) => { for (let i = 6; i >= 1; i--) { const g = far * i / 6; poly(c, [p(x - g * .4, y - g * .3), p(x + w + g, y - g * .3), p(x + w + g, y + d + g), p(x - g * .4, y + d + g)]); c.lineJoin = "round"; c.fillStyle = S.tone(col, 0, al / 6); c.fill(); } } }); };

// ---------- words on screen
/** Split a line into words for staggered entrances: returns the word elements. */
S.split = (sel, by = "words") => { const e = typeof sel === "string" ? document.querySelector(sel) : sel, s = new SplitText(e, { type: by === "chars" ? "words,chars" : "words" }); return s[by]; };
/** Subtitles. The film styles #subs p and .now itself; most = words in a line. */
S.subtitles = ({ most = S.W < 1200 ? 4 : S.W < 1700 ? 6 : 8, z = 80, skip = [] } = {}) => { const box = document.createElement("div"); box.id = "subs"; if (M.lang === "ur") box.dir = "rtl"; box.style.zIndex = z; document.body.append(box); let g = [], all = []; const said = M.caps || words; said.forEach((w, i) => { g.push({ ...w, i }); const n = said[i + 1], gap = n ? n.s - w.e : 9; if (/[.!?۔؟]$/.test(w.w) || gap > .4 || g.length >= most || (g.length >= 3 && /[,،؛]$/.test(w.w))) { all.push(g); g = []; } }); if (g.length) all.push(g);
  for (let i = 1; i < all.length; i++) { const a = all[i - 1], b = all[i]; if (b.length === 1 && a.length > 2 && !/[.!?۔؟]$/.test(a[a.length - 1].w) && b[0].s - a[a.length - 1].e < .4) b.unshift(a.pop()); }                                   // no word stands alone
  const L = all.map(q => { const p = document.createElement("p"); q.forEach((w, i) => { const s = document.createElement("span"); s.textContent = w.w; w.el = s; i && p.append(" "); p.append(s); }); box.append(p); if (S.mirror) p.style.marginBottom = "-34px"; return { p, q }; });          // Urdu letters reach high: their line stands a little lower
  S.frame(t => L.forEach(({ p, q }, i) => { const a = q[0].s + M.lead - .08, nx = L[i + 1] ? L[i + 1].q[0].s + M.lead - .08 : S.dur, b = Math.min(nx, q[q.length - 1].e + M.lead + .5), flows = nx <= b, now = q.filter(w => t >= w.s + M.lead - .03).pop(), on = t >= a && t < b && !skip.some(([x, y]) => t >= S.at(x) && t < S.at(y)); p.style.visibility = on ? "visible" : "hidden"; if (on) { p.style.opacity = Math.min(1, (t - a) / .12, flows ? 1 : (b - t) / .1 + .1); q.forEach(w => w.el.className = M.caps ? "said" : w === now && t < w.e + M.lead + .12 ? "now" : t >= w.s + M.lead ? "said" : ""); } })); return box; };
/** Text on a canvas with tracking, returns its width. */
S.text = (c, s, x, y, { font, size = 40, weight = 500, col = "#000", align = "left", track = 0, stretch, a = 1 } = {}) => { c.save(); c.font = `${weight} ${size}px ${font}`; if (stretch) c.fontStretch = stretch; if (RTL.test(s)) c.direction = "rtl"; else c.letterSpacing = `${track * size}px`; c.textAlign = align; c.fillStyle = col; c.globalAlpha *= a; c.fillText(s, x, y); if (S.audit && c.globalAlpha > .5 && /[\p{L}\p{N}]{2}/u.test(s)) { const m = c.getTransform(), q = c.measureText(s), P = [[-q.actualBoundingBoxLeft, -q.actualBoundingBoxAscent], [q.actualBoundingBoxRight, q.actualBoundingBoxDescent]].map(([u, v]) => [m.a * (x + u) + m.c * (y + v) + m.e, m.b * (x + u) + m.d * (y + v) + m.f]); S.audit.push([S.t, s, size * Math.hypot(m.a, m.b), Math.min(P[0][0], P[1][0]), Math.min(P[0][1], P[1][1]), Math.max(P[0][0], P[1][0]), Math.max(P[0][1], P[1][1])]); } const w = c.measureText(s).width; c.restore(); return w; };
/** Is this text written from right to left? Anything that lays out words or letters one by one must ask. */
S.rtl = s => RTL.test(s);
/** Is the screen read from right to left? */
S.mirror = M.lang === "ur";
/** The words of a film, in the language of its screen: tr("Your move"), tr("{n} min", { n: 5 }). Write every word on the screen this way, and the film can be shown in any language. */
window.tr = S.tr = (s, v = {}) => (M.tr && Object.keys(M.tr).length ? M.tr[s] ?? (() => { throw Error(`no word for "${s}" in this language`); })() : s).replace(/{(\w+)}/g, (_, k) => v[k]);
S.fmt_n = (v, d = 0) => v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
})();
