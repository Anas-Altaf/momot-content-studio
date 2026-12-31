"""Real things in a film: the logo, the app icon, the app's own screen, of everybody the script names. Fetched once from where they are published, cut straight, and laid on one sheet to be looked at.
usage: real.py <episode_dir> [--again name ...]        makes real/<name>.webp and real.jpg from real.json
       real.py <episode_dir> --check                   is every name in the script answered? (render asks this first)
real.json: one row for each name the script says
  {"of": ["Easypaisa"], "name": "easypaisa", "icon": "play:pk.com.telenor.phoenix", "screen": {"from": "play:pk.com.telenor.phoenix#0", "quad": [[x, y] x 4]}, "col": "#00B35A"}
  {"of": ["State Bank"], "name": "sbp", "logo": "https://...", "on": "white"}
  {"of": ["Multan"], "none": "a city: drawn for this film, see film.html"}      a name without a picture needs a reason
  from       play:<app id> is the icon on Google Play, play:<app id>#2 its third screenshot, file:<path> a picture the client gave, or any https address. Two addresses in a list are joined side by side
  quad       the corners of the screen in that picture, as shares of its width and height: top left, top right, bottom right, bottom left. It is pulled straight. Without a quad the whole picture is taken
  seen       the share of the screen that the picture shows, from the top, if its lower part is cut off
Cannot find one, or two could be right? Ask the client. Never draw a logo yourself and never use one that only looks like it.
The pictures belong to their owners. They are used to show who is meant, are not kept in this repository, and are fetched again when needed."""
import html, io, json, pathlib, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36"; _page = {}
SMALL = set("a an and any are as at because but by do does did each every for from five four he here his how i if in is it its just keep later let many maybe more most my nearly never no nobody nothing now of okay on one or our over put she since six simple so some soon that the their then there these they think this those three to today tomorrow turn two under until we well what when where which while who why with yes yesterday you your don't doesn't isn't can't it's that's there's they're you're i'm january february march april may june july august september october november december monday tuesday wednesday thursday friday saturday sunday english it first second third last finally then also even still please thanks yet".split())
def names(text):
    """The names a script says: words with a capital that a sentence did not cause."""
    out = []; inner = set(re.findall(r"(?<=[a-z,] )([A-Z][\w'-]+)", text))          # a word that opens a sentence has its capital from there, unless something else says it is a name
    for s in re.split(r"(?<=[.!?:])\s+", text):
        run = []
        W = re.findall(r"[\w'’-]+|,", s) + [","]
        for i, w in enumerate(W):
            big = w[:1].isupper() and w.lower() not in SMALL and not re.fullmatch(r"I|I'.*", w) and (i > 0 or w in inner or w[1:] != w[1:].lower() or W[1] == "," and len(W) > 2 or W[1][:1].isupper())
            if big: run.append(w)
            elif w == "of" and run: run.append(w)
            elif run:
                while run and run[-1] == "of": run.pop()
                out.append(" ".join(run)); run = []
    return list(dict.fromkeys(out))
def check(ep):
    """What is missing, in words that say what to do."""
    E = json.loads((ep / "episode.json").read_text()); f = ep / "real.json"; R = json.loads(f.read_text()) if f.exists() else []; bad = []; known = [q for r in R for q in r["of"]]
    for n in names(E["text"]):
        if not any(re.search(rf"\b{re.escape(q)}\b", n) or re.search(rf"\b{re.escape(n)}\b", q) for q in known): bad.append(f"the script names \"{n}\". What does it really look like? Add its logo, app or picture to real.json, or \"none\" with the reason")
    for r in R:
        if not r.get("none") and not any(k in r for k in ("icon", "logo", "picture")): bad.append(f"{r['of'][0]}: no picture and no reason")
        for k in parts(r):
            if not (ep / "real" / f"{k}.webp").exists(): bad.append(f"{k}: not fetched yet: ./studio real {ep.name}")
    return bad
def parts(r): return [] if r.get("none") else [r["name"]] + ([r["name"] + "-screen"] if "screen" in r else [])
def get(u):
    r = subprocess.run(["curl", "-sfL", "-m", "40", "-A", UA, u], capture_output=True)
    if r.returncode or not r.stdout: sys.exit(f"could not fetch {u}. Is it still there? Find another source, or ask the client for the file")
    return r.stdout
def fetch(src, ep):
    if isinstance(src, list): I = [fetch(s, ep) for s in src]; h = min(i.height for i in I); I = [i.resize((round(i.width * h / i.height), h)) for i in I]; J = Image.new("RGBA", (sum(i.width for i in I), h)); x = 0; [(J.paste(i, (x := x, 0)), x := x + i.width) for i in I]; return J
    if src.startswith("file:"): return Image.open(ep / src[5:]).convert("RGBA")
    if src.startswith("play:"):
        id, _, n = src[5:].partition("#"); h = _page.get(id) or _page.setdefault(id, get(f"https://play.google.com/store/apps/details?id={id}&hl=en").decode("utf8", "ignore")); U = list(dict.fromkeys(re.findall(r"(https://play-lh\.googleusercontent\.com/[\w\-]+)=w526-h296", h)))
        src = U[int(n)] + "=s0" if n else re.search(r'property="og:image" content="([^"=]+)', h)[1] + "=w512"
    b = get(src)
    if b.lstrip()[:5] in (b"<svg ", b"<?xml"): sys.exit(f"{src} is an SVG. Give its PNG, for example the large preview of Wikimedia")
    return Image.open(io.BytesIO(b)).convert("RGBA")
def straight(im, quad, w, h):
    """The picture of a screen that was photographed or drawn at an angle, seen from the front."""
    q = np.array(quad, float) * [im.width, im.height]; d = np.array([[0, 0], [w, 0], [w, h], [0, h]], float); A = []
    for (x, y), (u, v) in zip(d, q): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    return im.transform((w, h), Image.PERSPECTIVE, np.linalg.solve(np.array(A), q.reshape(-1)), Image.BICUBIC)
def tile(im, n=512, r=.225):
    """An app icon, as a phone shows it: a square with round corners."""
    im = im.resize((n, n), Image.LANCZOS); base = Image.new("RGBA", (n, n), "white"); base.alpha_composite(im); m = Image.new("L", (n * 4, n * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, n * 4 - 1, n * 4 - 1), n * 4 * r, fill=255); base.putalpha(m.resize((n, n), Image.LANCZOS)); return base
def make(r, ep, out):
    if "icon" in r: tile(fetch(r["icon"], ep)).save(out / f"{r['name']}.webp", quality=95)
    else:
        im = fetch(r.get("logo") or r["picture"], ep); im = im.crop(im.getchannel("A").getbbox() or None); im = im.crop(tuple(round(v * s) for v, s in zip(r["crop"], (im.width, im.height) * 2))) if "crop" in r else im
        im.thumbnail((1200, 1200), Image.LANCZOS); im.save(out / f"{r['name']}.webp", quality=95)
    if s := r.get("screen"):
        W, H = 640, 1330; see = s.get("seen", 1); im = straight(fetch(s["from"], ep), s.get("quad", [[0, 0], [1, 0], [1, 1], [0, 1]]), W, round(H * see)).convert("RGB")
        if see < 1: full = Image.new("RGB", (W, H), tuple(int(v) for v in np.median(np.asarray(im)[-12:].reshape(-1, 3), 0))); full.paste(im); im = full
        im.save(out / f"{r['name']}-screen.webp", quality=92)
if __name__ == "__main__":
    ep = pathlib.Path(sys.argv[1]).resolve()
    if "--check" in sys.argv:
        if bad := check(ep): sys.exit("real things\n  " + "\n  ".join(bad))
        sys.exit()
    again = set(sys.argv[3:]) if "--again" in sys.argv else set(); f = ep / "real.json"
    if not f.exists(): sys.exit("The script names: " + (", ".join(names(json.loads((ep / 'episode.json').read_text())["text"])) or "nobody") + f"\nWrite {f.relative_to(pathlib.Path.cwd()) if f.is_relative_to(pathlib.Path.cwd()) else f}: one row for each, see engine/motion/real.py")
    R = json.loads(f.read_text()); out = ep / "real"; out.mkdir(exist_ok=True)
    for r in R:
        if not r.get("none") and (r["name"] in again or not all((out / f"{k}.webp").exists() for k in parts(r))): print("getting", r["name"], flush=True); make(r, ep, out)
    K = [k for r in R for k in parts(r)]; n = min(7, max(1, len(K))); w, h = 300, 660; S = Image.new("RGB", (n * w, -(-len(K) // n) * h), (52, 54, 62)); d = ImageDraw.Draw(S); ft = ImageFont.load_default(22)
    for i, k in enumerate(K): im = Image.open(out / f"{k}.webp").convert("RGBA"); im.thumbnail((w - 24, h - 60)); x, y = i % n * w + 12, i // n * h + 12; S.paste(im, (x, y), im); d.text((x, y + h - 52), k, font=ft, fill="white")
    S.save(ep / "real.jpg", quality=92); print(f"{len(K)} real things on {ep / 'real.jpg'}: look at every one. Is it the right one, today's one, straight and sharp?")
    if bad := check(ep): print("still open\n  " + "\n  ".join(bad))
