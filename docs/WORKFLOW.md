# Workflow

| Step | Do | Command |
|---|---|---|
| 1. Brief | Goal, audience, platform, length, theme, persona | |
| 2. Script | Hook, one idea, one next step. Read it aloud | Write `episodes/<name>/episode.json` |
| 3. Voice | Listen to `voice.wav`. Fix names in the theme's `pronunciation.json` | `tools/make.sh episodes/<name> landscape voice` |
| 4. Direct | Plan places, shots, movement, props. Look at check frames | see below |
| 5. Render | Long, but it can be stopped and continued | `tools/make.sh episodes/<name> landscape render` |
| 6. Finish | Adds diagrams, subtitles, music and effects. About a minute | `tools/make.sh episodes/<name> landscape finish` |
| 7. Check | Watch with sound, then without. Read every word on screen | |
| 8. Publish | Caption, thumbnail, AI label if needed | A person posts it |

Check frames, at chosen seconds:

```bash
.studio/py/bin/python engine/stage.py episodes/meet-kai landscape --check 0.5,1.5,3
```

After changing the script or the performance, delete the episode's `frames-*` folder before rendering again. Subtitles,
diagrams and sound only need step 6. Formats: `landscape` 16:9, `vertical` 9:16, `square` 1:1, `portrait` 4:5. Each
format is rendered separately.

## The script file

```json
{
  "theme": "canopy", "character": "kai", "title": "From seed to tree",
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
| `shift` `rise` `zoom` | Small framing changes. `shift` 1.5 leaves room for a diagram on the right |

### host

The first entry is where the persona starts. After that, `to` sends them walking (or flying, or hovering) there. `scale`
changes their size. Optional: `dur` seconds, `how: "jump"`, `face` degrees, and `cut: true` to appear there at once, for use
with a new shot.

### acts

`mood` from the list in [CHARACTERS.md](CHARACTERS.md). `aim` a prop to look and point at it; add `"point": false` to only look.
`hop: true` adds a hop. `set` adjusts single controls, described at the top of `engine/rig.py`.

### props

Props explain by changing. `play` lists moments and progress from 0 to 1.

| `kind` | Shows | `options` |
|---|---|---|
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

## Directing well

- Change something about every two to four seconds: the shot, the place, the prop or the persona's position.
- Enter by walking or flying in, rather than already standing there.
- Show the idea with a prop first, a diagram second, words last.
- Point only when there is something to point at.
- Use a place for a reason: outside for stories, the workshop for how things work, the clean stage for diagrams.

## Platform rules

- Label realistic AI video or audio on YouTube, Instagram, Facebook and TikTok. Clearly animated content is generally
  exempt, but a synthetic voice may still need a label: check the platform's current rules before posting.
- YouTube does not monetise repetitive, mass-produced AI videos. Every piece needs its own idea and script.
- Content made for children has extra rules on YouTube. Decide the audience setting for each video.
- A person approves everything before it is posted.
