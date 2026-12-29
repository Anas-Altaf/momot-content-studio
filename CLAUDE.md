# Working in this repository

- **No paid services, and no image or video generation models.** Everything is made with code on the local machine.
  Local speech models (Kokoro, Whisper) are in use. Ask before adding any other kind of model.
- **Show, don't write.** Explain with props, diagrams, movement and places. Subtitles support the voice; they are never
  the main event.
- **Characters and themes are separate.** Looks, voice and behaviour of a persona live in `characters/<name>/`. Places,
  colours and music live in `themes/<name>/`. Never copy one into the other.
- One persona speaks per video unless Momot asks otherwise. Stay true to its `character.json`, above all `never`.
- Nobody stands still in front of a fixed background: change place, size, shot or set as the idea changes.
- Follow `docs/WORKFLOW.md`. Look at check frames before a full render, and at the finished file before delivering it.
- Default language is English in the persona's own voice.
- Check the licence of anything added (font, sound, model, footage) and record it in `docs/STACK.md`.
- Content types are not built as skills yet. Momot will say when.
- Rendered frames and working files are ignored by git. Files over 100 MB cannot be pushed to GitHub.
