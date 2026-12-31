# night-board

**Calm, exact, dark.** An explainer at a black board: marker titles, dark panels, thin line icons, amounts made of small blocks. Nothing moves that does not mean something. First film:
[Bank hacks on the board](../../../../episodes/bank-hacks-on-the-board/direction.md). Momot asked for it with four clips of cloud and system-design explainers; the look is ours, with no logos
or artwork of theirs.

![Sheet](sheet.jpg)

## A base, not a template

The kit knows **how things are drawn**. It knows nothing about banks, servers or any other subject, and no scene, layout or list of ingredients is prescribed. The four subjects below share nothing;
each was written once and drawn on a wide screen and on a phone from the same lines ([source](range.html)).

![Four subjects, two formats, one base](range.jpg)

| The film decides | With |
|---|---|
| Who is in it, and so which colour means what | `L.cast({ kitchen: { icon: "fire" }, rider: { icon: "truck", col: "orange" } })`, then `who: "kitchen"` |
| The composition | `L.area` is the free part of the board. Cut it: `L.rows`, `L.cols`, `L.tiles(place, n)`, `L.flow` (down on a phone, to the right on a wide screen). `L.box(place, {...})` fills it. **Never type positions**, and the film works in both formats |
| What is connected | `L.join(a, b)` finds the sides and the bend; `L.stream(route)` sends packets |
| How an amount looks | `L.count(place, n, {of})` blocks · `L.curve` the shape of a change · `L.bars` · `L.dots` · `L.number`. Take the one that makes the point |
| Its own objects | `L.define(name, parts)` for a new icon, `L.sketch(x, y, size, paths)` for any line drawing, both in the hand of the kit |
| Its own solids | `L.solid(x, y, size, L.shape.ball() \| helix() \| net() \| sheet(), {lit})`, or your own points and edges. `L.cube` for layers. **Only if the subject has a depth worth seeing**: many films need none |
| Which tools it leaves out | All of them are optional. A film with three panels and no blocks is as much night-board as one with everything |

Words fit themselves: titles, pills, blocks and panels shrink, cards wrap. If a tool is missing, add it to the kit in general terms, add a use of it to `range.html`, and run `tools/range.sh night-board`:
if it only suits your film, it belongs in the film.

## The picture is the sentence

Go through the script sentence by sentence and write down **the one object that says it**. Then draw that, and nothing else.

- **Cover the labels.** If the picture no longer says the sentence, it is decoration: find another object.
- **A part of this kit is never a reason.** Layers mean layers, a cube means a volume, sixteen things mean sixteen of that thing. "How did they get in? Nobody says" is a report with the answer blacked out,
  not a glass server rack. Sixteen attacks are sixteen tally strokes, not sixteen banks.
- **Leave out** titles that repeat the voice, frames, tags, side panels and anything that is there to fill the board. Empty space is fine.
- **If no icon fits, draw the object** (`L.define`, `L.sketch`): a plaster, a mask, a police report.

## The hand

| Never changes | |
|---|---|
| Ground | `board`, almost black. `L.deep = t => 0..1` turns it to deep blue for 3D moments only |
| Panels | `panel`, then `raised`, then `inset`: each level is one step apart. Round corners, a hairline, no shadows, no glass |
| **A colour is a name** | Give each actor of the film one colour (yellow, cyan, purple, orange, pink) and keep it from the first second to the last: its title, icon, blocks and packets. Green is always "fine", red is always "wrong" |
| Icons | One thin outline in the actor's colour. Never filled, never two colours |
| Type | Permanent Marker for titles and names. Figtree for sentences. JetBrains Mono for data, times and pills. Three jobs, never mixed |
| Light | None, except for lit points in solids |
| Movement | Quick and quiet: things rise a little and are there. Titles are written word by word. Panels **slide and grow** into the next layout (`L.move`). No bounce, no spin, no camera |
| Attention | Usually the object is enough. If the eye must be led: one dashed frame (`L.mark`) or one word block (`L.banner`), rarely |
| Sound | Soft pops, ticks, scribbles; slow electric keys, bass and a dry beat. Narrator Tano |

**Build one picture, not slides.** The main thing (a bank, a server, a customer) stays on the board, usually at the top, and the next idea grows out of it: a line, then a panel. Change the whole
board only when the subject changes. In a system film, keep the whole path from top to bottom on screen and send packets through it.

**Show amounts you can count.** One block is a fixed amount, and say which. 320 million is 32 blocks. Use `L.grid`, `L.dots`, `L.bars`.

**Formats.** Written with places, a film serves both. The first film was laid out by hand for vertical, before the places existed; do not copy its numbers.

**Parts:** `L.panel(x, y, w, h, {who, title, icon, col, right, badge, draw})` · `L.inset` · `L.grid(x, y, cols, rows, cell, {one})` · `L.dots` · `L.mark` · `L.banner(text, x, y, size, {col})` ·
`L.steps(x, y, n, i)` · `L.people` · `L.move(t, [[when, {x, y, w, h}], ...])` · `L.cube(x, y, size, {layers, n, turn, open, lit, labels})`.

**Belongs here:** system design, cloud, AI, how a payment or a hack works, step-by-step processes, news with numbers. **Does not:** photos, gradients on panels, glow on text, emoji, stock logos,
filled icons, more than five colours.

**Watch for:** an empty lower half (move or enlarge the main panel); a panel that repeats what is said; text under 34 px in a vertical film; two dashed frames at once.
