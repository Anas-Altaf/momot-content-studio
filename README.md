# Momot Content Studio

Animated videos made entirely with code, on one ordinary computer, with free tools.
No paid services and no image or video generation models.

| Folder | Holds |
|---|---|
| `characters/` | The personas: how each one looks, sounds, moves and behaves. They belong to no single theme |
| `themes/` | The worlds: places, light, colour, type, music. Each theme lists the personas in its cast |
| `episodes/` | The videos: one small script file each |
| `engine/` | The machinery that all of them share |
| `docs/` | The guides |

| Read | For |
|---|---|
| [docs/RUN_ON_YOUR_COMPUTER.md](docs/RUN_ON_YOUR_COMPUTER.md) | **Installing it and testing both themes** |
| [docs/WORKFLOW.md](docs/WORKFLOW.md) | Making a video, and everything a script file can say |
| [docs/CHARACTERS.md](docs/CHARACTERS.md) | Meeting the cast, choosing a persona, adding one |
| [docs/THEMES.md](docs/THEMES.md) | What a theme is and how to add one |
| [docs/STACK.md](docs/STACK.md) | Tools, licences, speed, limits |
| [CREDITS.md](CREDITS.md) | **The credit line some videos must carry** |

![The cast](characters/cast.jpg)

## Quick start

```bash
tools/setup.sh
```

```bash
tools/make.sh episodes/meet-kai landscape
```
