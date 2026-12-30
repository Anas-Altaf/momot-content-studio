/* What every sub-theme shares: the frame loop, icon sprites and appearing. The look itself is in <sub-theme>/look.js.
   Every kit has the same tools, so knowing one is knowing all. x, y is the middle of a thing. k is how far it has appeared, 0 to 1.
     L.frame(t => {...})                 draw the film: ground, camera and finish are done for you
     L.in(t, "word", delay)              k for something that arrives on a word
     L.icon(name, x, y, size, {k, state, label})      state: rest, on, alert, off          names: icons.js
     L.window(x, y, w, h, {k, title, draw(c, w, h)})  a screen, page or app
     L.card(x, y, w, {k, head, lines, kind})          a note. kind: plain, ask, answer, code
     L.button(x, y, text, {k, on})   L.tag(x, y, text, {k, on})   L.badge(x, y, size, "check" | "cross" | "question" | "1", {k})
     L.link(points, {k, on})         a connection; returns its route for L.packet and S.track
     L.packet(x, y, {kind, size, a})  something travelling. kind: ask, answer, alert
     L.number(x, y, "20,200", {k, unit, size})   L.bars(x, y, w, h, [..], {k, hot, labels})
     L.title(text, x, y, size, {k})  L.text(text, x, y, size, {...})  L.mono(text, x, y, size, {...})
     L.say(what, when, {...})        the kit's sound for: appear, send, arrive, yes, no, move, press, type, hit                          */
window.LOOK = (name, make) => { const { clamp, smooth, spring } = S, L = S.look = { name, ctx: S.canvas("body", 1), cam: S.camera(S.W / 2, S.H / 2, 1), t: 0 }, sprites = new Map();
  L.in = (t, when, delay = 0, time = .5, bounce = .22) => clamp(spring(t - S.at(when) - delay, time, bounce), 0, 1.2);
  L.out = (t, when, time = .3) => 1 - smooth((t - S.at(when)) / time);
  /** Draws once at the size it is seen, then reuses the picture. */
  L.sprite = (key, px, pad, draw) => { const q = Math.min(1100, Math.ceil(px / 48) * 48), id = key + q; let e = sprites.get(id); if (!e) { e = document.createElement("canvas"); e.width = e.height = Math.ceil(q * (1 + 2 * pad)); const x = e.getContext("2d"); x.translate(q * pad, q * pad); x.scale(q / 100, q / 100); x.lineCap = x.lineJoin = "round"; draw(x); sprites.set(id, e); } return e; };
  L.stamp = (c, key, x, y, size, pad, draw, seen = L.cam.z) => c.drawImage(L.sprite(key, size * seen, pad, draw), x - size * (.5 + pad), y - size * (.5 + pad), size * (1 + 2 * pad), size * (1 + 2 * pad));
  L.parts = n => S.ICON[n] || (() => { throw Error(`no icon "${n}". Icons: ${Object.keys(S.ICON).join(" ")}`); })();
  L.sounds = {}; L.say = (what, when, o = {}) => { const q = L.sounds[what]; if (!q) throw Error(`no sound "${what}". Use: ${Object.keys(L.sounds).join(" ")}`); S.cue(q[0], when, { ...q[1], ...o }); };
  L.before = () => {}; L.after = () => {}; L.frame = draw => S.frame(t => { const c = L.ctx; L.t = t; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.shadowColor = "transparent"; L.before(c, t); c.save(); L.cam.apply(c, t); L.ground && L.ground(c, t); draw(t, c); L.flush && L.flush(c, t); c.restore(); L.after(c, t); });
  make(L); return L; };
