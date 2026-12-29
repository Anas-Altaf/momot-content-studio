# Characters

A persona is a whole character: look, voice, personality and way of moving. Personas belong to no single theme. A theme
lists the ones that suit it under `cast` in its `theme.json`, so a theme can have one persona or many, and the same persona
can appear in many themes and stay recognisably the same.

![Canopy cast](../themes/canopy/previews/cast.jpg)

![Everyday cast](../themes/everyday/previews/cast.jpg)

| Persona | Who | Moves | Voice | Best for |
|---|---|---|---|---|
| **Momo** | Motmot bird, the host. Warm, curious, playful | Flies and hops | Warm, playful, American | Introductions, stories, big ideas |
| **Kai** | Slim boy, about 13, the builder. Eager, practical, a bit clumsy | Walks fast, jumps | Friendly teenager, American | How-to, science, technology |
| **Lila** | Girl, about 13, the explorer. Observant, brave, thoughtful | Walks | Soft, kind, American | Nature, places, discovery |
| **Tano** | Old tortoise with round glasses. Patient, dry humour | Walks slowly | Gentle grandfather, British | History, money, habits, advice |
| **Pip** | Small floating robot. Precise, cheerful, literal | Hovers | Quick, tidy, gently funny | Data, step by step, software |

### Film cast (for themes in real places)

| Persona | Who | Moves | Voice | Best for |
|---|---|---|---|---|
| **Milo** | Curious boy, about 10, warm and a little cheeky | Walks | Curious boy, American | Explainers, science, how-to |
| **Ivy** | Bright, thoughtful girl, about 10, the storyteller | Walks | Warm storyteller, American | Stories, people, places, brands |
| **Orbi** | Small robot, precise and cheerful | Hovers | Calm, clear, helpful | Numbers, steps, technology |

A persona's look lives in `model.py` (storybook) or `film.py` (real places). The theme's `look` decides which is used. The four
children share professional film rigs that need a credit line: see [CREDITS.md](../CREDITS.md).

`characters/<name>/character.json` is the full profile: traits, how they speak, what they never do, their catchphrase,
voice settings, size, walking speed and gesture energy. Read it before writing for them.

## What every persona can do

They all answer to the same controls, so any persona can play any script.

- **Moods:** `neutral` `happy` `wave` `curious` `surprised` `thinking` `explain` `present` `proud` `worried` `cheer`
- **On their own:** blink, breathe, shift weight, glance around, look at the viewer, and gesture on longer words
- **On request:** walk or fly between places, change size, hop, jump, point at a prop, watch it move
- **Speech:** real lip sync with lips, teeth and tongue; a beak for Momo; a lit screen for Pip

![Moods](../characters/milo/moods.jpg)

## Adding a persona

1. Agree with Momot: name, who they are, three traits, what they never do, voice, and how they move.
2. Copy the closest folder in `characters/` and edit `character.json`.
3. Build the look. **For a person,** copy `characters/kai/model.py` or `characters/milo/film.py`. Six lines set everything: body
   proportions, skin, brows, hair, clothes and colours. The body is a real one, and tops are cut to fit and simulated as cloth, so
   they fold by themselves. Hairstyles are in `engine/hairdo.py`, clothes in `engine/wardrobe.py`. For anything else, start from
   `Persona` in `engine/rig.py`.
4. Design the voice once. Write a line they would say in `voice.txt` and a description in `voice-brief.txt`: age, warmth, pitch (ask
   for medium), pace, accent. Bright or cute voices turn shrill, so ask for calm and warm. Then:

   ```bash
   tools/setup.sh voice-design && .studio/voice/bin/python engine/voice.py design characters/<name>/voice.txt characters/<name>/voice-brief.txt characters/<name>/voice.wav
   ```

   Every script is then spoken in that voice. Never copy a real person's voice.
5. Look at them: `.studio/py/bin/python tools/portrait.py <name>`
6. Add the name to a theme's `cast` and craft a first short video for them.

Never copy a real person's face or voice, or another company's character.
