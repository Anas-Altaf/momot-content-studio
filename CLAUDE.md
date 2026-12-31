# Working in this repository

You are given a title or an idea. You craft the video: story, pictures, direction, everything.

**This repository is a guideline and a workshop for models like you, not an app that people run.** The themes hold a world, a
cast, a voice and a standard. They never hold the video. Read, in this order:

1. [docs/CRAFT.md](docs/CRAFT.md): from a title to a finished video. Follow it every time
2. The theme's `THEME.md`, then the persona's `character.json`
3. [docs/WORKFLOW.md](docs/WORKFLOW.md): everything the script file can say

## Rules

- **No paid services, and no image or video generation models.** Everything is made with code on the local machine. Local
  speech models are in use. Ask before adding any other kind of model.
- **Craft for the idea.** New objects, a new opening and a new shape for every video. Never fill in an old episode's pattern.
- **Show, don't write.** Subtitles support the voice; they are never the main event.
- **Characters and themes are separate.** Looks, voice and behaviour live in `characters/<name>/`. Places, colours and music
  live in `themes/<name>/`.
- One persona speaks per video unless Momot asks otherwise. Stay true to its `character.json`, above all `never`. Signal uses
  a voice from `narrators/` instead.
- **Never change a voice's pitch or add effects to it.** That is what makes a voice sound wrong.
- **People have real bodies.** Natural proportions, clothes that fold, hands with purpose. Never tubes for limbs.
- Three themes exist: Canopy (storybook), Everyday (real places) and Signal (motion graphics, no characters). Never mix the casts,
  and never put a character in Signal.
- **Real events and tech topics get the adult voice:** fast, dry, named facts, no lessons and no parables. See "the adult voice" in `docs/CRAFT.md`.
- **Signal has sub-themes.** A named one (`tech-world`, `paper-atlas`, `pop-theatre`, `soft-craft`, `night-board`) is a fixed look: use its kit and
  nothing else, so that all its videos look like one hand. With `auto-subtheme`, or when none is named, invent a new look and write the
  reasons in `direction.md`. See `themes/signal/subthemes/README.md`.
- Look at check frames before a full render, and at the **whole** finished file before anyone else sees it.
- **One command for everything:** `./studio` (new, real, assets, voice, look, review, render, all, films, setup, doctor). Start a film with `./studio new <film>`; do not copy an old one.
- **Start here for a new film in night-board:** `themes/signal/subthemes/night-board/LOOK.md`, from the facts to the finished file, with a checklist to pass before every render. Model film: `episodes/bank-hacks-on-the-board`.
- **Assets first.** What a film shows is chosen for that film, written in `assets.json` with what each thing says, made and looked at on one sheet, before any scene is drawn. Never reuse a thing only because it exists.
- **Learn, do not memorise.** Read `docs/LESSONS.md` before planning a film and before a render: the questions there fit every film. When something new goes wrong, find the thinking behind it, add one row, and if a machine can see it teach `engine/motion/review.py`.
- Commit and push as the work goes on.
- Default language is English. Urdu is ready too, alone or paired with an English screen: see `docs/LANGUAGES.md`.
  Put every word on the screen through `tr("...")`, so any film can get another language later.
- Check the licence of anything added and record it in `docs/STACK.md`. Videos with Kai, Lila, Milo or Ivy must carry the
  credit line in `CREDITS.md`.
- Content types are not built as skills yet. Momot will say when.
- Rendered frames and working files are ignored by git. Files over 100 MB cannot be pushed to GitHub.
