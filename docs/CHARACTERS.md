# Characters

A persona is a whole character: look, voice, personality and way of moving. Personas belong to no single theme. A theme
lists the ones that suit it under `cast` in its `theme.json`, so a theme can have one persona or many, and the same persona
can appear in many themes and stay recognisably the same.

![The cast](../characters/cast.jpg)

| Persona | Who | Moves | Voice | Best for |
|---|---|---|---|---|
| **Momo** | Motmot bird, the host. Warm, curious, playful | Flies and hops | American, bright | Introductions, stories, big ideas |
| **Kai** | Slim boy, about 10, the builder. Eager, practical, a bit clumsy | Walks fast, jumps | American, young | How-to, science, technology |
| **Lila** | Girl, about 9, the explorer. Observant, brave, thoughtful | Walks | American, young, clear | Nature, places, discovery |
| **Tano** | Old tortoise with round glasses. Patient, dry humour | Walks slowly | British, deep | History, money, habits, advice |
| **Pip** | Small floating robot. Precise, cheerful, literal | Hovers | Light robot tone | Data, step by step, software |

### Film cast (for themes in real places)

| Persona | Who | Moves | Voice | Best for |
|---|---|---|---|---|
| **Milo** | Curious boy, about 10, warm and a little cheeky | Walks | Young American | Explainers, science, how-to |
| **Ivy** | Bright, thoughtful girl, about 10, the storyteller | Walks | Clear, young American | Stories, people, places, brands |
| **Orbi** | Small robot, precise and cheerful | Hovers | Light robot tone | Numbers, steps, technology |

A persona's look lives in `model.py` (storybook) or `film.py` (film quality). The theme's `look` decides which is used. Milo
and Ivy are built on a professional rig that needs a credit line: see [CREDITS.md](../CREDITS.md).

`characters/<name>/character.json` is the full profile: traits, how they speak, what they never do, their catchphrase,
voice settings, size, walking speed and gesture energy. Read it before writing for them.

## What every persona can do

They all answer to the same controls, so any persona can play any script.

- **Moods:** `neutral` `happy` `wave` `curious` `surprised` `thinking` `explain` `present` `proud` `worried` `cheer`
- **On their own:** blink, breathe, shift weight, glance around, look at the viewer, and gesture on longer words
- **On request:** walk or fly between places, change size, hop, jump, point at a prop, watch it move
- **Speech:** real lip sync with lips, teeth and tongue; a beak for Momo; a lit screen for Pip

![Moods](../characters/moods.jpg)

## Adding a persona

1. Agree with Momot: name, who they are, three traits, what they never do, voice, and how they move.
2. Copy the closest folder in `characters/` and edit `character.json`.
3. Build the look in `model.py`. For a person, start from `Human` in `engine/human.py`: set skin, eyes and hair, then add
   clothes. For anything else, start from `Persona` in `engine/rig.py`.
   For a film-quality person, copy `characters/milo/film.py`: hair, clothes, brows and proportions are all set there.
4. Voices are listed at the Kokoro page linked in [STACK.md](STACK.md). `pitch` above 1 sounds younger and smaller, below 1
   older and bigger. Run `tools/setup.sh` again to fetch a new voice.
5. Look at them: `.studio/py/bin/python tools/portrait.py name`
6. Write a short `episodes/meet-<name>` and render it. Add the name to a theme's `cast`.

Never copy a real person's face or voice, or another company's character.
