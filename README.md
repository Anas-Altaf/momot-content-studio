# Momot Content Studio

Themes, tools and guides for making Momot's content: reels, long videos, carousels, thumbnails and more.
Everything is made with code, on one ordinary computer, with free tools.

| Read | For |
|---|---|
| [docs/WORKFLOW.md](docs/WORKFLOW.md) | Making a piece of content, step by step |
| [docs/THEMES.md](docs/THEMES.md) | What a theme is, how to use one, how to add one |
| [docs/STACK.md](docs/STACK.md) | The tools, their licences and their speed |

## Themes

| Theme | Look | Status |
|---|---|---|
| [Canopy](themes/canopy/THEME.md) | 3D host in a warm forest set, with 2D text and graphics | v1.0.0, awaiting Momot's approval |

## Quick start

```bash
tools/setup.sh
```

```bash
.studio/py/bin/python tools/speak.py themes/canopy themes/canopy/sample
```

```bash
.studio/py/bin/python themes/canopy/blender/perform.py themes/canopy/sample landscape
```

```bash
tools/finish.sh themes/canopy themes/canopy/sample landscape
```
