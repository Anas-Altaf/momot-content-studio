# Working in this repository

- **No paid services, and no image or video generation models.** Everything is made with code on the local machine.
  Local speech models (Kokoro, Whisper) are in use. Ask before adding any other kind of model.
- Pick a theme first and stay inside it: read its `THEME.md`, take every value from its `theme.json`. Never hard-code a
  colour, font, voice or size that the theme defines.
- Default language is English in the theme's voice.
- Follow `docs/WORKFLOW.md`. Look at check frames before a full render, and at the finished file before delivering it.
- Check the licence of anything added (font, sound, model, footage) and record it in `docs/STACK.md`.
- Episodes in progress live in `work/`, which git ignores. Files over 100 MB cannot be pushed to GitHub.
- A change to a theme's look raises the version in its `theme.json`.
