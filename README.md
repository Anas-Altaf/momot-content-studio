# Momot Content Studio

A complete guideline, cast and workshop that lets a model like Claude craft a professional animated video from a title.
Everything is made with code, on one ordinary computer, with free tools: no paid services and no image or video generation
models.

**How it is used:** give the model a title, for example *"Pakistan's bank hacks, for YouTube Shorts"*. It checks the facts, writes the story, chooses and makes the objects, records the voice, directs, renders, checks and
delivers. A person approves.

## Start

```bash
./studio setup      # once; ./studio setup urdu adds the Urdu voice
./studio doctor     # is everything there?
./studio new my-first-film
```

The new folder already holds a tiny film that works. Take it from there:

```bash
./studio real my-first-film           # whom does the script name? their real logos, icons and screens
./studio assets my-first-film         # the things it shows, on one sheet
./studio voice my-first-film
./studio look my-first-film 1,3,5     # some moments, in seconds
./studio render my-first-film         # reviewed first, then finished
```

`./studio` alone lists every command. With Claude Code, open this folder and say what you want; `CLAUDE.md` tells it how the studio works.

![Everyday cast](themes/everyday/previews/cast.jpg)

![Canopy cast](themes/canopy/previews/cast.jpg)

![The same scene in every Signal sub-theme](themes/signal/subthemes/overview.jpg)

![The things of one night-board film, made from code](episodes/bank-hacks-on-the-board/assets.jpg)

| Read | For |
|---|---|
| [docs/CRAFT.md](docs/CRAFT.md) | **From a title to a finished video.** Start here |
| [themes/canopy](themes/canopy/THEME.md) · [themes/everyday](themes/everyday/THEME.md) · [themes/signal](themes/signal/THEME.md) | Two worlds with characters, and one way of explaining without any |
| [night-board](themes/signal/subthemes/night-board/LOOK.md) | The studio's look for technology, money and news: the whole way from facts to film, with a checklist |
| [docs/LANGUAGES.md](docs/LANGUAGES.md) | One film, any voice, any screen: English, Urdu, or both |
| [docs/CHARACTERS.md](docs/CHARACTERS.md) | The cast, and how to add to it |
| [docs/WORKFLOW.md](docs/WORKFLOW.md) | Reference: every setting of the script file, and the commands |
| [docs/THEMES.md](docs/THEMES.md) | What a theme holds and how to make a new one |
| [docs/STACK.md](docs/STACK.md) · [docs/SETUP.md](docs/SETUP.md) | Tools, licences, speed; preparing a machine |
| [CREDITS.md](CREDITS.md) | **The credit line some videos must carry** |

| Folder | Holds |
|---|---|
| `characters/` | How each persona looks, sounds, moves and behaves |
| `narrators/` | Voices for films without a character |
| `themes/` | The worlds: places, light, colour, type, music |
| `episodes/` | The videos made so far: script, art and voice |
| `engine/` | The workshop every video shares |
