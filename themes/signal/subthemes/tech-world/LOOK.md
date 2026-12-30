# tech-world

**Quiet, precise, alive.** Small machines on dark floating islands, seen from above at one angle. Minimal icons on standing tiles. The
light tells you how the system feels. Born in *Why websites crash*.

![Sheet](sheet.jpg)

| Never changes | |
|---|---|
| Ground | Petrol black `ground`; everything stands on an `L.island`. The island is brighter when things are well |
| Colour roles | `slate` bodies · `paper` people and content · `mint` healthy, on, chosen · `amber` to `ember` stress, danger · grey `dead` is switched off |
| Icons | Paper glyph with a mint detail, on a slate tile that stands on the floor. One tile per idea. `state: "on"` for the one that matters |
| Type | Anybody, wide and heavy, painted on the floor. Schibsted Grotesk on cards. Martian Mono for code |
| Light | Soft glow around what is active. One light from the upper left. No glow on everything |
| Movement | Things rise out of the floor. The camera travels over one world with `L.go`; no cuts except for a shock. Many small things flow at an even pace |
| Sound | Relays, blips, low hums, a pulse with bass. Narrator Mara unless asked otherwise |

**Coordinates are floor units**, not pixels: x runs down to the right, y down to the left, a server is 2 wide. `L.go(x, y, z, zoom, when)`
looks at a spot; zoom 1 shows about 20 units, 2 is close. Keep the way of travel along x: it reads from left to right.

**Its own parts:** `L.island` `L.server(x, y, {heat, work})` `L.database` `L.phone` `L.heat(0..1)` `L.disk`, and `L.put(depth, fn)`
for anything you draw yourself (depth is x + y).

**Belongs here:** a request followed through a system; a real queue; an island growing when a part is added; a zoom from one tile to the
whole network. **Does not:** people as characters, paper textures, bright or white grounds, purple, floating screens without a floor.

**Watch for:** labels hidden behind tall things (put them in front, at higher y); islands cut by the frame without reason; more than three
tiles `on` at once.
