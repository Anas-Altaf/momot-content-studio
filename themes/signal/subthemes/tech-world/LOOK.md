# tech-world

**Quiet, precise, alive.** Small machines on dark floating islands, **solid and three-dimensional, seen almost from
the front by a low camera** (yaw 14, pitch 22, chosen by Momot). Every block shows its front, its top and a slice of its right side. Minimal icons on standing tiles. The
light tells you how the system feels. Born in *Why websites crash*. The first film
made with the kit is [What happens when you type a web address?](../../../../episodes/type-a-web-address/direction.md): a new story, the same hand.

![Sheet](sheet.jpg)

| Never changes | |
|---|---|
| Ground | Petrol black `ground`; everything stands on an `L.island`. The island is brighter when things are well |
| Colour roles | `slate` bodies · `paper` people and content · `mint` healthy, on, chosen · `amber` to `ember` stress, danger · grey `dead` is switched off |
| Icons | Paper glyph with a mint detail, on a slate tile that stands on the floor. One tile per idea. `state: "on"` for the one that matters |
| Type | Anybody at its natural width, as solid letters **standing upright** and facing the viewer; never lying on the floor, never stretched. Schibsted Grotesk on cards. Martian Mono for code |
| Light | Soft glow around what is active. One light from the upper left. No glow on everything |
| Movement | Things rise out of the floor. The camera travels over one world with `L.go`; when the next island is more than two islands away, cut to it (`jump` in *Pakistan's bank hacks*), never fly through empty dark. Many small things flow at an even pace |
| Sound | Relays, blips, low hums, a pulse with bass. Narrator Mara unless asked otherwise |

**Coordinates are floor units**, not pixels: x runs right, y comes towards you, z goes up, a server is 2 wide. `L.go(x, y, z, zoom, when)`
looks at a spot. Keep the way of travel along x: it reads from left to right.

| Zoom | Shows about | Smallest standing text |
|---|---|---|
| 0.5 | A whole world of islands | 1.1 |
| 1 | 20 units along x | 0.6 |
| 1.4 | A row of 12 units | 0.4 |
| 2 | One machine or one window | 0.3 |

A window 3 units tall fits the frame if the camera looks at z 1.5 or higher. Between islands, build a bridge (`L.island`, 1.4 wide) or lay
a `L.link`; never let a light fly through the dark.

**Its own parts:** `L.island` `L.server(x, y, {heat, work})` `L.database` `L.phone` `L.heat(0..1)` `L.disk`, and `L.put(depth, fn)`
for anything you draw yourself. Depth is `L.depth(x, y)`; add 0.3 for something that stands, and use a large negative depth for things that lie flat, so
everything standing is drawn in front of them. `L.slab` is a standing panel with your own face.

**Belongs here:** a request followed through a system; a real queue; an island growing when a part is added; a zoom from one tile to the
whole network. **Does not:** people as characters, paper textures, bright or white grounds, purple, floating screens without a floor.

**Inside a window** a web page may have its own two or three colours, as real pages do: warm, muted, never purple.

**Laying out a scene:** an island is about 11 wide and 9 deep and fills the frame at zoom 1.7. Things that stand hide what is behind them, so stand words **in front**, at
the largest y. Place things side by side, not one behind the other. Put what matters on the front of a block; the side is only for depth, but **never lose it: without sides it looks flat and 2D**. Rows of islands lie 17 apart in
y (and 4.25 in x, to keep columns straight) and 11 in x.
The first two films were drawn from the corner (`"view": "iso"` in `episode.json` keeps an old film as it was; do not use it for new ones).

**Watch for:** labels hidden behind tall things (put them in front, at higher y); islands cut by the frame without reason; more than three
tiles `on` at once; a window or a word cut by the top of the frame when the camera comes to rest.
