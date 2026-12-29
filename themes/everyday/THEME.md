# Everyday

**Real, warm, smart, modern.** Film-quality characters in real, photographed places, explaining ideas with hand-drawn 2D
objects that stand in the scene beside them. How to make a video is in [CRAFT.md](../../docs/CRAFT.md); this guide holds what is
particular to this theme.

![The cast](previews/cast.jpg)

Good for: explainers, product and brand stories, social campaigns, education, how-to, business.
Not for: anything that must pass as real news footage or real people.

## The feeling

A bright friend shows you something interesting on a good day. The world is real, so the joke, the surprise and the magic all
come from the drawn object. Keep the place calm and let the object perform.

## Cast

| Persona | Who | Give them |
|---|---|---|
| **Milo** | Curious boy, swept brown hair, blue hoodie | How does it work? Science, food, everyday mysteries |
| **Ivy** | Thoughtful storyteller, chestnut hair, coral sweatshirt | Why does it matter? People, places, brands, history |
| **Orbi** | Small hovering robot with a screen for a face | How much, how many, in what order? Numbers, steps, tools |

Only these three appear here. Milo and Ivy need the credit line in [CREDITS.md](../../CREDITS.md).

## Places

Each one is a real 360-degree photograph, and its own light falls on the characters.

![Places](previews/places.jpg)

| Place | What | It says |
|---|---|---|
| `park` | Autumn park, golden leaves | Wonder, a story begins |
| `lawn` | Misty morning grass | Calm, a clear thought, an ending |
| `oak` | A great old tree against low sun | Scale, awe, the big answer. Stand the persona near `[-1, -1.8]` and use `low` |
| `garden` | Sunny garden with flowers | Growth, care, home |
| `cafe` | Brick wall, framed prints | A chat between friends, food, lifestyle |
| `home` | Bright living room | Family, habits, products |
| `hall` | Modern hall, wooden floor | Learning, business, numbers |
| `square` | Italian square after rain | Travel, culture, mood |

If the idea needs another place, add it: choose an HDRI at polyhaven.com, add a line to `places.json`, and look at a check frame.
`yaw` turns the camera, `radius` is the distance to the walls (about 11 for a room, 60 outdoors), `wind` moves leaves, `motes`
adds dust in the light, `leaves` adds falling leaves, `sunMax` keeps the sun low enough for shadows to start at the feet. Use two to four places in a short video, never one per sentence.

## 2D objects

Like fine paper cut-outs: rounded, softly shaded, a gentle shadow, no black outlines. They stand at a real spot, about as tall as
the persona (`height` 2.4 to 3), so the persona can look at them and point. One object at a time. Let it build itself with
the words: draw, grow, pop, then rest.

Keep the light in the drawing coming from the same side as in the place. Use the theme's colours plus the object's true ones.

## Camera and rhythm

- Clean cuts only. No wipes, shakes, flashes or spins.
- `two` is the working shot: persona on one side, object on the other. Use `close` once or twice, for the turn and the ending.
- Slow, steady moves. The background stays softly out of focus in medium and close shots.

## Colour, type and sound

Sky blue `#3F8EE6`, coral `#F2896F`, warm white `#F7F5F0`, deep green-black for text. Outfit typeface, sentence case, one short
subtitle line. Music is light and stays under the voice. Birds, room tone, footsteps and small effects follow the picture.

## Three ways to use it

| Title | Persona, places | The object | The turn |
|---|---|---|---|
| There's a giant in this seed | Milo: park, garden, lawn | Seed → cutaway → leaf kitchen → tree | The leaf is a chef |
| Why your coffee goes cold | Milo: cafe, home | A mug seen from inside, heat leaving as small ribbons | A lid beats a thicker cup |
| What a brand really is | Ivy: square, cafe, home | A shop sign whose letters fade while the smell of bread stays | The name goes, the feeling stays |
