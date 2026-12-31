# Script file and commands

The reference. How to think is in [CRAFT.md](CRAFT.md).

| Step | Do | Command |
|---|---|---|
| 1. Brief, script, storyboard | See [CRAFT.md](CRAFT.md) | Write `episodes/<name>/episode.json` |
| 2. Voice | Words and timings. Fix names in the theme's `pronunciation.json` | `tools/make.sh episodes/<name> landscape voice` |
| 3. Check frames | One look at every shot | see below |
| 4. Draft | The whole video, small and rough, in minutes | `tools/make.sh episodes/<name> landscape draft` |
| 5. Render | Long, but it can be stopped and continued | `tools/make.sh episodes/<name> landscape render` |
| 6. Finish | Adds diagrams, subtitles, music and effects. About a minute | `tools/make.sh episodes/<name> landscape finish` |
| 7. Check | Watch with sound, then without. Read every word on screen | |
| 8. Publish | Caption, thumbnail, AI label if needed | A person posts it |

Check frames, at chosen seconds:

```bash
.studio/py/bin/python engine/stage.py episodes/lift-a-rock landscape --check 0.5,1.5,3
```

A proof sheet shows chosen moments exactly as the viewer will see them, with art, labels and subtitles. Use it before every full
render. It is saved as `proof-landscape.jpg` in the episode folder:

```bash
.studio/py/bin/python tools/proof.py episodes/lift-a-rock 1.6,4.1,5.9,7.5,11.3,14.6,18
```

After changing the script or the performance, delete the episode's `frames-*` folder before rendering again. Subtitles,
diagrams and sound only need step 6. Formats: `landscape` 16:9, `vertical` 9:16, `square` 1:1, `portrait` 4:5. Each
format is rendered separately.

## The script file

```json
{
  "theme": "canopy", "character": "kai", "title": "How a flower wakes up",
  "text": "The exact words to be spoken.",
  "lead": 0.5, "tail": 1.5, "captions": true,
  "shots":  [ { "at": 0, "set": "meadow", "view": "wide", "move": "push" },
              { "at": "words", "set": "studio", "view": "two", "cut": "leaves" } ],
  "host":   [ { "at": 0, "to": "off-left" }, { "at": 0.1, "to": "center" },
              { "at": "spoken", "to": "right", "scale": 0.8 } ],
  "acts":   [ { "at": 0, "mood": "happy" }, { "at": "words", "mood": "explain", "aim": "sprout" } ],
  "props":  [ { "id": "sprout", "kind": "sprout", "at": "words", "where": "right", "play": [["words", 0], ["spoken", 1]] } ],
  "graphics": [ { "type": "label", "at": "spoken", "on": "sprout", "text": "It grows!" } ]
}
```

**Moments.** Anything with `at` or `until` takes seconds (`2.5`), a spoken word (`"seed"`), its second use (`"seed#2"`), an
offset (`"seed-0.2"`), or the end (`"end-1"`). Words keep everything in step when the voice changes.
Capitals count: `"One"` is the word that starts a sentence, `"one"` the first small one. With `#2`, every use is counted.

**Pauses.** `"pauses": [["this.", 1.3]]` adds 1.3 seconds of silence after a word, written exactly as in the text. Give the best image
room to breathe.

**Places on stage.** `far-left` `left` `center` `right` `far-right` `back-left` `back` `back-right` `front` `off-left`
`off-right`, or exact `[x, y]`. Characters stand about 3 units tall; y grows away from the viewer.

### shots

| Setting | Values |
|---|---|
| `set` | A place from the theme |
| `view` | `wide` `full` `medium` `close` `low` `high` `side` `two` (persona and prop) `prop` |
| `move` | `drift` `push` `pull` `orbit` `pan` `crane`, with `amount` from 0 to about 1.5 |
| `cut` | Leave out for a straight cut, or `leaves` for the leaf wipe (Canopy only) |
| `on` | The prop to frame, for `two` and `prop` |
| `shift` `rise` `zoom` | Small framing changes. `shift` 1.5 leaves room on the right; `rise` -0.2 lifts feet clear of the subtitles |
| `turn` | Walk the camera round, in degrees |

### host

The first entry is where the persona starts. After that, `to` sends them walking (or flying, or hovering) there. `scale`
changes their size. Optional: `dur` seconds, `how: "jump"`, `face` degrees, and `cut: true` to appear there at once, for use
with a new shot.

### acts

`mood` from the list in [CHARACTERS.md](CHARACTERS.md). `aim` a prop to look and point at it; add `"point": false` to only look.
`hold` puts both hands on
a prop and keeps them there while it moves; `"hands": "R"` uses one. A prop can offer parts: `"aim": "lever:rock"`. `hop: true` adds a hop. `set` adjusts single controls, described at the top of `engine/rig.py`.

### props

Props explain by changing. `play` lists moments and progress from 0 to 1.

| `kind` | Shows | `options` |
|---|---|---|
| `lever` | A heavy rock lifted with a long plank. Parts: `rock`, `push`, `pull` | |
| `sweep` | Two arrows comparing how far each end of the lever moves | |
| `sprout` | A seed growing into a flower | `color` |
| `bulb` | An idea lighting up | |
| `bars` | A chart rising | `values` 0 to 1, `colors` |
| `gears` | Parts working together | |
| `clock` | Time passing | `hours` |
| `coins` | Savings building up | `stacks` |
| `steps` | Progress to a goal | `steps` |
| `rocket` | A launch | |
| `globe` | The world, travel | |
| `blocks` | Building on foundations | `count` |

`until` removes it, `scale` and `where` place it, and `cutIn: true` has it already there when a shot begins.

### art (2D illustrations in the scene)

Put an SVG in `episodes/<name>/art/`, give the parts an `id`, and pin it to a spot:

```json
"art": [ { "id": "soil", "file": "soil.svg", "at": "water", "until": "leaf", "where": "right", "height": 2.8,
           "steps": [ { "show": "root", "how": "draw", "at": "root" }, { "show": ["l1", "l2"], "how": "pop", "at": "leaves" } ] } ]
```

`how`: `draw` a line, `grow` from the base, `pop`, `fade`, `rise`, `fall`, `fly` in, `hide`, and the continuous `sway`, `spin`,
`pulse`, `float`. Characters can `aim` at an art `id`, and shots can frame it with `on`. Example:
`episodes/a-giant-in-a-seed`.

### graphics

| `type` | Shows | Settings |
|---|---|---|
| `flow` | Icons joined by signs | `items`: `[icon, text, moment]`; `joins`: `["+", "="]` |
| `cycle` | A loop | `items`, as above |
| `checklist` | Points ticked off | `title`, `items`: `[text, moment]` |
| `compare` | Two sides | `left` and `right`: `icon`, `title`, `items`, `at` |
| `counter` | A number counting up | `to`, `from`, `prefix`, `suffix`, `decimals`, `text` |
| `label` | A tag that follows a prop | `on`, `text` |
| `title` | A headline | `text`, `sub` |

All take `at`, `until` and `side` (`left`, `right`, `center`, `top`). Icons: `sun` `drop` `wind` `cube` `leaf` `tree` `bulb`
`coin` `clock` `gear` `heart` `star` `check` `cross` `person` `chart` `globe` `lock` `book` `flag` `chat` `phone`.

## Films without characters (Signal)

How to think is in [Signal's guide](../themes/signal/THEME.md). An episode holds:

| File | Holds |
|---|---|
| `direction.md` | The invented look, with reasons and sources. Write it before drawing |
| `episode.json` | Words, narrator, `subtheme`, music energy. With `auto-subtheme` also fonts, libraries and the whole band |
| `film.html` | The film: a `<style>`, any markup, and a `<script>` |
| `assets/` | Optional files, reached as `assets/...` |

```json
{ "theme": "signal", "narrator": "ellis", "title": "...", "text": "The spoken words.", "lead": 0.7, "tail": 1.8,
  "pauses": [["stops.", 1.1]],
  "fonts": ["@fontsource-variable/newsreader", "@fontsource-variable/anybody/standard.css"],
  "libs": ["d3-array", "d3-geo"], "data": { "land": "world-atlas/land-110m.json" },
  "music": { "bpm": 92, "chords": ["Dm9", "Bbmaj7", "Fmaj7", "C6"], "energy": [[0, 0.3], ["breaks", 0], ["Now", 0.6]],
             "layers": [ { "play": "pad", "level": 0.4 }, { "play": "pluck", "steps": "x..x..x.", "notes": "arp", "from": 0.4 } ] } }
```

Fonts and libraries are npm packages, fetched the first time they are used. In CSS and canvas a variable font is called
`"Newsreader Variable"`. Library data arrives in `S.data.land`.

| Do | Command |
|---|---|
| Record the narrator | `tools/make.sh episodes/<name> landscape voice` |
| See moments on one sheet | `tools/look.sh episodes/<name> 0.5,2,4.5,7 [vertical]` |
| See movement, ten frames a second | `tools/strip.sh <video.mp4> <start second> [seconds]` |
| Draft with sound | `tools/make.sh episodes/<name> landscape draft` |
| Final film | `tools/make.sh episodes/<name> landscape render` |
| Only the sound or export again | `tools/make.sh episodes/<name> landscape finish` |

### Fixing a few seconds

Changed something small in a rendered film? `tools/patch.sh episodes/<name> landscape 62 71` redraws only seconds 62 to 71 and makes the sound again.

### Sub-themes

`"subtheme": "tech-world"` loads a fixed look: `S.look` draws with it. Tools and rules:
[subthemes](../themes/signal/subthemes/README.md). Leave it out, or write `auto-subtheme`, to bring your own look. After changing a kit or
adding an icon, redraw the pictures: `tools/subtheme-sheet.sh <name>`.

### The kit

`film.html` runs after the kit has loaded. It must draw the same picture for the same time: no timers, no `Math.random`, no
transitions in CSS. Everything is in `engine/motion/kit.js`, with comments.

| Tool | Does |
|---|---|
| `S.at("word")` `S.after("word")` | The second a word starts or ends. Also `"word+0.3"`, `"end-1"`, and `"one#4"`: the fourth use, counting *One* and *one* alike. Check with `cues-<format>.json` when a word is common, like *and* |
| `S.tl` | The GSAP timeline: `S.tl.to(thing, { x: 5, duration: 1 }, S.at("word"))`. `thing` may be a plain object |
| `S.frame(t => ...)` | Draw one frame |
| `S.canvas()` `S.svg()` | A surface the size of the film (`S.W`, `S.H`; `S.tall` for vertical) |
| `S.go(t, a, b, ease)` `S.spring(seconds, time, bounce)` | Progress between two moments; a natural overshoot |
| `S.mix` `S.clamp` `S.smooth` `S.drift` `S.rnd(seed)` | Numbers. `rnd` gives chance that repeats exactly |
| `S.mixc` `S.ramp` `S.tone` | Colours mixed the way eyes see them: between two, along several, lighter or darker |
| `S.camera(x, y, zoom)` | `.to({ x, y, z, even: true }, when, seconds)`, where `even` keeps a long zoom steady; `.cut`, `.shake`, `.apply(ctx)`, `.view(x, y)` |
| `S.track(path)` `S.births(from, to, rate)` | A route with even pace; the moments when many things set off |
| `S.iso(size)` | Isometric blocks, shadows and flat drawing on any side |
| `S.glow` `S.grain` `S.text` `S.split` `S.draw` | Soft light, film grain, tracked canvas text, words to stagger, lines that draw themselves |
| `S.subtitles()` | Subtitles in `#subs p`, which you style. The spoken word has the class `now` |
| `S.cue(kind, when, { d, p, v, pan })` | A sound: length, pitch, volume, left or right |

**Sounds:** `tick` `tock` `click` `pop` `blip` `type` `ping` `chime` `whoosh` `zoom` `riser` `drop` `thud` `land` `powerup`
`powerdown` `alarm` `heat` `hum` `flow` `paper` `scribble` `water`.
**Instruments:** `pad` `strings` `keys` `pluck` `marimba` `bell` `synth` `bass` `kick` `snare` `clap` `hat` `openhat` `shaker` `rim`
`clock`. A layer plays when `energy` reaches its `from`. All settings are at the top of `engine/score.py`; add an instrument or a
sound there when a film needs one.

## Platform rules

- Label realistic AI video or audio on YouTube, Instagram, Facebook and TikTok. Clearly animated content is generally
  exempt, but a synthetic voice may still need a label: check the platform's current rules before posting.
- YouTube does not monetise repetitive, mass-produced AI videos. Every piece needs its own idea and script.
- Content made for children has extra rules on YouTube. Decide the audience setting for each video.
- A person approves everything before it is posted.
