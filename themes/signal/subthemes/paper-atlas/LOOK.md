# paper-atlas

**Curious, exact, warm.** A printed atlas on a desk: cut paper, one ink, one red. Lines are drawn, things are measured, and the page turns
to night for what is strange. Born in *How your phone knows where you are*.

![Sheet](sheet.jpg)

| Never changes | |
|---|---|
| Ground | Warm `paper` with a faint measuring grid. `L.night` from 0 to 1 turns the page to night, at most once in a film |
| Colour roles | `ink` for every line and word · `sheet` for paper things · `sea` for the second surface · `red` for the one thing we follow · `gold` for time and small details |
| Icons | Ink outline of one weight at every size, flat fill, a little hatching in the lower right corner, soft shadow |
| Type | Familjen Grotesk for numbers and titles, Newsreader italic for names and labels, Caveat only for something written by hand |
| Light | Paper lies on paper: a soft shadow below, no glow |
| Movement | Lines draw themselves, paper is laid down and settles, zooms are long and even. Unhurried |
| Sound | Paper, pencil, clocks, a soft ping; plucked strings and marimba. Narrator Ellis unless asked otherwise |

**Coordinates are pixels**, 1920 x 1080 (`L.at(0..1, -1..1)` helps to place things).

**Its own parts:** `L.ruler(a, b, {col})` `L.dial(x, y, r, turn, {col})` (red unless you give `col: L.color.ink`; use ink when something else is the red thing) ·
`L.link(..., {solid: 1})` for a plain ink line · `L.serif` `L.hand` `L.shadow()` / `L.flat()`. For globes and maps use `d3-geo`
as in the original film: `sea`, `sheet` land, ink coast with pale rings.

**Belongs here:** measuring, narrowing down, zooming from a street to a planet, taking a thing apart on the page. **Does not:** glows,
neon, 3D blocks, more than one red thing at a time, solid blocks of colour without an ink line.

**Watch for:** empty sides (use a large numeral or name there); red used for decoration; dotted lines that never become solid.
