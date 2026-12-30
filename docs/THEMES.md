# Themes

A theme is a world: its places, light, colours, type, music and pace. Content made in one theme should be recognisable with
the logo covered. Characters are separate; see [CHARACTERS.md](CHARACTERS.md). **Signal is the exception:** it holds a way of deciding
instead of a look, so its `theme.json` has no colours, fonts or places.

| File | Holds |
|---|---|
| `theme.json` | Every value the engine reads: colours, fonts, music, loudness, cast, sets, formats |
| `narrators` in `theme.json` | Voices without a character, kept in `narrators/<name>/` (Signal) |
| `sets.py` | Built places (storybook themes), each with its own sky, light and moving parts |
| `places.json` | Real photographed places (themes with `"look": "film"`) |
| `pronunciation.json` | Words the voice gets wrong, with a spelling that sounds right |
| `THEME.md` | The guideline for the model that makes the video: feeling, cast, places, objects, camera, colour, examples |

## Themes so far

| Theme | World | Status |
|---|---|---|
| [Canopy](../themes/canopy/THEME.md) | Storybook 3D: nature and a treehouse workshop | v2.0.0, approved 30 December 2026 |
| [Everyday](../themes/everyday/THEME.md) | Film-quality characters in real photographed places | v1.0.0, approved 30 December 2026 |
| [Signal](../themes/signal/THEME.md) | Motion graphics that explain. No characters. Four fixed [sub-themes](../themes/signal/subthemes/README.md), or a new look with auto-subtheme | v1.0.0, approved 30 December 2026 |

## Adding a theme

Agree with Momot first: name, mood in three or four words, audience, places, colours, fonts, music, cast, and what to avoid.

1. Copy `themes/canopy/` to `themes/<name>/` and change `theme.json`.
2. Build at least three places in `sets.py`. Keep the ground flat within about 4 units of the centre, where characters walk.
   Something should always be moving: clouds, leaves, light, water.
3. Render a still of every place with one of the cast. Fix the look here, where a frame takes seconds.
4. Make a short episode from start to finish.
5. Write `THEME.md`, list the theme above, and get approval.
