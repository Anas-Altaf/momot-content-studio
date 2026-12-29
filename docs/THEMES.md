# Themes

A theme is the full set of decisions behind a family of content: look, host, voice, language, sound, motion and formats.
Content made with one theme should be recognisable with the logo covered.

## What is in a theme folder

| File | Holds |
|---|---|
| `theme.json` | Every value the tools read: colours, fonts, voice, loudness, timing, camera per format |
| `THEME.md` | The guide for people: mood, dos and don'ts, how the host behaves, how scripts sound |
| `blender/` | The host, the set, lighting, named moods, and the script that performs an episode |
| `motion/` | The 2D layer: captions and graphics |
| `audio/` | The music generator and the pronunciation list |
| `sample/` | A small episode that proves the theme works |
| `previews/` | Pictures and a clip for choosing a theme quickly |

## Using a theme

1. Read `THEME.md`.
2. Make an episode folder with an `episode.json` (see [WORKFLOW.md](WORKFLOW.md)).
3. Run the tools with the theme folder and the episode folder.

## Adding a theme

Agree these nine points with Momot before building anything:

1. **Identity:** name, mood in three or four words, audience, what to avoid
2. **Visuals:** 2D, 3D or mixed; colours; fonts; lighting; camera
3. **Host:** who, how they look, how they behave, or no host
4. **Voice:** speaker, accent, speed, pronunciations
5. **Language:** tone, script shape, hooks, calls to action
6. **Sound:** music style, effects, loudness
7. **Motion:** pace, transitions, captions, intro and outro
8. **Formats:** 16:9, 9:16, 1:1, 4:5 and where things sit in each
9. **Compliance:** licences and AI labels

Then:

1. Copy the closest theme's folder to `themes/<name>/` and change `theme.json`.
2. Render stills of every mood and every format. Fix the look here, where a frame takes seconds.
3. Make the sample episode from start to finish.
4. Write `THEME.md`, add the previews, list the theme in the main `README.md`.
5. Get approval, then use it.
