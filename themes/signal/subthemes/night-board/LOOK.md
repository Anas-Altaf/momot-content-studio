# night-board

**Real things on a polished black board, at night.** One large object stands in the light and does what the sentence says. Calm, exact, expensive. For technology, money, news and how things work.
First film: [bank hacks on the board](../../../../episodes/bank-hacks-on-the-board/direction.md), in three language pairs from one source.

![Four subjects, two formats, one base](range.jpg)

This page is everything a new session needs. Read it once, then work down **How a film is made**. The base carries any subject; nothing in it knows about banks.

## How a film is made

0. `./studio new <film>`: a folder with a small film that works. Fill it in; do not copy an old film.
1. **Facts** first, each with its source, in `direction.md`.
2. **Script**, by the rules of [CRAFT](../../../../docs/CRAFT.md) (the adult voice): somebody telling a friend what happened. English about 145 to 155 words a minute, Urdu as Pakistanis talk ([LANGUAGES](../../../../docs/LANGUAGES.md)).
   If the film will be shown in two languages, write both scripts now: same order of ideas, same named moments.
3. **Table**: every sentence, the one object that says it, how it moves. Cover the words: does the picture still say the sentence? If not, find another object. Do this before any code.
4. **Real things, before anything is drawn.** `./studio real <film>` reads the script and lists everybody it names. For each one find how they **really** look: the logo, the app's icon, the app's own screen, from where they
   publish it themselves (their website, their store page). Write them in `real.json`; the tool fetches them, pulls tilted screens straight and lays them on one sheet, `real.jpg`. Look at every one: the right one, today's one, sharp?
   If one cannot be found, or two could be right, **ask the client**. Never draw a logo, never use one that only looks like it. A film whose script names somebody without an answer in `real.json` does not build. (It finds names by their capital letter: add a name that is written small, such as foodpanda, yourself.)
   Then ask **where does this happen, and how would somebody from there know it at once?** One true thing of the place is enough: a landmark, a vehicle, a sign, the money. Any country, any topic; only what the story touches.
5. **Assets.** From the table, write `assets.json`: every object the film shows, its colour, and **what it says** without words. Choose them for this film; do not start from what is already in `objects/`.
   Then `./studio assets <film>` makes them and lays them on one sheet, `assets.jpg`. **Look at every one**: is it clear in one second what it is? Is it of today? Does it look like the others? Is a colour misleading?
   Change what is not right (`--again <name>`), and only then draw scenes. A page that shows a thing not in the list does not build.
   Few and clear: usually one object in a scene, never a crowd of icons the viewer has to sort.
6. **Record**, then write `film.html` with named moments: `S.marks({ plug: .1 })`, and in `episode.json` `"marks": { "plug": "pull" }`. Every word on the screen through `tr("...")`.
7. **Look**: `./studio look <film> <seconds>` at two moments of every scene. Go through **Before a render** below.
8. **Render**, look at the whole file one frame a second, listen, send.

## The picture

| | Rule |
|---|---|
| **One hero** | One thing per scene, clear and calm: about 55 to 85% of the width on a phone, with air around it. If it looks lost, make it larger; never add things to fill the board |
| **Real before drawn** | Whoever is named is shown as they are. Our own objects are for things without a name: a bank, a thief, money |
| **One flow** | The board is one long place. Scenes travel into each other, and what the next sentence still speaks about stays and changes: the building shrinks into its place, the dead screen becomes the notice. A cut to nothing is the exception |
| **In the middle** | The hero and its label fill `L.area`. Nothing hangs at the top over an empty half. Subtitles have their own place below |
| **On the floor** | A standing thing has a reflection (by itself) and a pool of light, `L.pool`. A flying one has neither |
| **Always alive** | `L.scene` pushes in slowly, heroes breathe with `L.float`. Inside a scene something changes at least every 3 seconds: a thing arrives, turns, fills, goes dark |
| **On the word** | A thing appears when it is named, not before and not after. If the voice says three things, three things happen |
| **The right object** | There are thousands of things in the world. Do not reach for a box, a panel or a grid because the kit has one. An arrest is handcuffs, a notice is a sign on the door, amounts are piles of gold, a week is a ring of seven days |
| **True** | A picture must not say more than the source: a suspect is not behind bars, an outage is not an attack. Say "example" in `direction.md` when a number on the screen is invented |
| **Fair** | A real logo makes a claim about somebody. Unknown banks stay unknown (a question mark on the door). Put a cross on the thing that is denied, never on a name. An outage is shown as an outage |
| **Never** | Tally marks and other childish counting; clip art; two devices for one idea; a title that repeats the voice; plasters, mascots and jokes in a serious story |

## The finish

`"finish": "solid"` is the default. Every icon becomes a real object by itself: dark metal with a lit edge, made once by `engine/motion/forge.py` in Cycles on this computer and kept in `objects/`. In a scene
you only write `L.icon("bank", x, y, size, { col: C.cyan })`.

- **Needs a new object?** Best: add its paths to [`icons.js`](../icons.js), and every sub-theme has it. Only for one film: `L.define("name", [["m", "M..."], ...])`. Worth real detail: model it by hand in `MODELS` of `forge.py`
  (`bank`, `atm`, `pillars` and `gold` are examples: about ten lines each).
- **Glow** comes only from things that give light: lit edges, screens, sparks, windows. Never raise it. White text and paper must stay clean.
- **Reflections** belong to things that stand. **Detail** belongs to the hero; things under 100 px stay simple line icons.
- `"finish": "line"` gives the first, flat edition.

| | |
|---|---|
| Colours | `yellow` money · `cyan` the main actor · `purple` those who check · `red` wrong · `green` fine · `white` everyone else. A colour is a name and never changes in a film |
| Letters | Permanent Marker for a few big words · Figtree for text · JetBrains Mono for time and amounts · Urdu: Gulzar, by itself |
| Voice | Tano in English, Ellis in Urdu. Breath only where a thought ends: `engine/breath.py` does it with every recording |
| Music | Say what the film wants, not which track: `"music": {"want": {"pace": 85, "feel": "dark", "drive": 0.4}, "energy": [...]}`. The studio takes the best clean track of its library (`./studio music <film>` shows the order), and measures how loud it may be: the voice stays 22 dB above it. Nothing fits? Add a track: `engine/music.py add`; it refuses noisy ones. Only CC0 or a licence that allows business use. The energy leads it: dull and far when calm, open when it rises, silent for the best moment. Sounds only for what is seen |

## The tools

| For | Use |
|---|---|
| A scene | `L.scene(t, T.a, T.b, d => {...})`: leaves before the next one comes; `d` is its own time |
| Places | `L.area`, `L.rows`, `L.cols`, `L.flow` (down on a phone, across on a wide screen), `L.tiles`. No typed positions: say them from `A.x`, `A.y`, `A.h` |
| Things | `L.icon(name, x, y, size, {k, col, state, label})` · `L.thing` (also `turn`, `off`, `floor`) · `L.pool` · `L.float` |
| Money, data, people moving | `L.flowing(t, from, to, {bow, n, t0, t1, col})` |
| Amounts | `L.pile` bars on the floor · `L.ring` a share, or steps with `parts` · `L.graph` a live line · `L.count`, `L.bars` for tables |
| Real things | `L.real("name", x, y, size, {on: "plate" \| "disc"})`: dark logos need a lit ground · `L.phone(x, y, size, {app, off})`: a phone with the real app open, `off` lets it go dark |
| From one scene to the next | `L.scene(..., {to: "next" \| "back" \| "up" \| "down" \| "stay"})` · `L.carry(moment, [x, y, size], [x, y, size], draw)`: one thing stays and changes while the board moves on. Both scenes leave it out while `on(t)` |
| Drawn by hand | `const m = L.mark("check", T.good, {col})`, then `m(t, x, y, size)`: the pen is seen **and heard**. Known: check, cross, question, exclaim, circle, under, strike, arrow; or give your own strokes as paths. For a judgement, a doubt, a stress: not decoration |
| Hits, safety, notices | `L.strike` · `L.dome` · `L.sign` (hangs, swings, turns over) |
| Frames for real screens only | `L.box`, `L.window`, `L.card`, `L.slab` |
| Right to left | `S.mirror` is true for Urdu: turn rows and directions round |

## Before a render

Every line must be true. If one is not, fix it; do not explain it.

- [ ] Every object is in `assets.json` with what it says, and was looked at on the sheet.
- [ ] Everybody named is shown as they really are, or `real.json` says why not.
- [ ] With the words covered, each picture says its sentence.
- [ ] No scene leaves half of the frame empty. The hero is large and in the middle.
- [ ] Each thing named by the voice appears on its word. No picture stands still for more than 3 seconds.
- [ ] No two scenes in a row use the same device (two lists, two counters, two rows of boxes).
- [ ] Nothing touches or covers something else by accident; no word is under 40 px on a phone.
- [ ] Nothing on the screen says more than the source.
- [ ] The script, read aloud, sounds like a person. English is 160 words a minute at most.
- [ ] Every language pair was looked at, not only the first.
- [ ] Seen once more as a stranger: would I watch it twice?

## What the client turned down, and why

Invented stand-ins for well-known apps and banks ("as if we lived in another world") · every scene cut off and built anew · things a little too large · a voice that stops for breath after one small word · Glass racks for "how did they get in" (a shape without a meaning) · tally marks for attacks (looks like a joke) · one small icon at the top and nothing below · English at 190 words a minute that sounds read from a book ·
everything made of small squares · Urdu that shows off · a cheap 3D effect. What was praised: the look and feel, the Urdu script with everyday English words, Ellis, the solid objects.
