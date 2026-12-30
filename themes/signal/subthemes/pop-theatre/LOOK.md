# pop-theatre

**Charming, tidy, a little silly.** A pastel stage set seen exactly from the front, like a doll's house. Props come in on lines, letters turn on
flaps, questions and answers are tickets. Born in *What is an API?*

![Sheet](sheet.jpg)

| Never changes | |
|---|---|
| Ground | `blush` striped wallpaper above a cream skirting (`L.floor` sets where it begins), or a building front in `rose` with pillars |
| Colour roles | `ink` (maroon) for lines and words · `cream` objects · yellow `ask` · blue `answer` · `gold` for brass · **tomato `red` for one hero thing in the whole film**, and for "no" |
| Icons | Cream cut-outs without outlines, darker on the right half, blue second surface, brass details, a soft drop shadow |
| Type | Jost for signs and speech, Courier Prime for what machines write. Titles are flaps (`L.title`) or one sign of bulbs (`L.sign`) |
| Light | Flat and even, a shadow just under each layer |
| Movement | Straight lines, stops, shutters, stamps, flaps. The camera only slides sideways, up or down, or comes closer; it never tilts |
| Composition | Symmetry. The important thing stands in the middle |
| Sound | Harpsichord-like plucks, small bells, stamps, thuds. Narrator Mara unless asked otherwise |

**Coordinates are pixels**, 1920 x 1080.

**Its own parts:** `L.sign("API", x, y, size, {k, sub})` bulbs, once per film · `L.ticket(w, h, colour, draw)` · `L.pillar` · `L.box` ·
`L.shadow()` / `L.flat()`.

**Belongs here:** a counter, a shop, a kitchen, a post office, a machine with a slot; one scene that opens to show what is behind it.
**Does not:** perspective, glows (except bulbs), dark grounds, thin technical lines, two red heroes.

**Watch for:** props cut by the frame on one side only; jokes that explain nothing; more than six flaps turning at once.
