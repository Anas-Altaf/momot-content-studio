# From a title to a finished video

This is the guideline for the model that makes the video. You are given a title or an idea, sometimes nothing more. You are
the writer, director, illustrator and editor. The themes give you a world, a cast and a workshop; they do not give you the
video. **Every video is crafted for its own idea.** If a video could keep its pictures and take another title, it is not
finished.

| Step | You decide | You produce |
|---|---|---|
| 1. Understand | The one thing the viewer should remember | A brief of five lines |
| 2. Choose | Theme, persona, format, length | One line, with the reason |
| 3. Write | Hook, turns, ending | The spoken words |
| 4. Picture | What is seen for every phrase | A storyboard table |
| 5. Build | The objects this idea needs | New illustrations or props |
| 6. Direct | Places, shots, movement, acting | `episode.json` |
| 7. Check | Is it clear, alive, clean? | Check frames, then fixes |
| 8. Finish | Render, sound, review | The video and its caption |

Do all of it without asking, unless the title could mean two very different things. State your choices when you deliver.

## 1. Understand the title

Write these five lines before anything else:

- **Promise:** what the title makes the viewer expect.
- **One idea:** the single thing they will remember tomorrow. If there are two, make two videos.
- **Surprise:** the fact, image or turn they did not see coming.
- **Viewer:** who they are, what they know already, where they are watching.
- **Proof:** where each fact comes from. Check every number. If it cannot be checked, leave it out.

> *"There's a giant in this seed."* Promise: something huge is hidden in something small. One idea: a tree builds itself from
> sunlight, water and air. Surprise: leaves are kitchens. Viewer: curious, 8 to 80, on a phone. Proof: school biology.

## 2. Choose the world and the persona

| The idea is | Theme |
|---|---|
| Playful, for children, imaginary, about nature or how things work | [Canopy](../themes/canopy/THEME.md) |
| About real life, places, people, products, brands, business, habits | [Everyday](../themes/everyday/THEME.md) |
| How something works: technology, system design, science, study concepts, numbers. No character needed | [Signal](../themes/signal/THEME.md) |

**Signal works differently.** It has no persona. Its sub-theme decides the look: follow its guide for steps 2 and 4 to 6, and this page for the
rest. Its brief, storyboard and look all go in `direction.md`.

Pick the persona whose `role` in `character.json` fits the idea, and write in the way they `speak`. One persona per video.

| Kind of video | Length | Words |
|---|---|---|
| Hook, teaser, announcement | 8 to 15 s | 20 to 35 |
| Reel or short, one idea | 20 to 35 s | 50 to 85 |
| Explainer | 45 to 75 s | 110 to 180 |
| Lesson or story | 90 s and up | About 2.5 words a second |

## 3. Write for the ear

**The first two seconds decide everything.** Open on the surprise, already moving. Never open with a greeting, the channel's
name, "In this video" or "Did you know".

| Opening | Example |
|---|---|
| A strange truth | "This tiny seed is hiding a giant." |
| A question they want answered | "Why is your coffee cold in five minutes?" |
| A small mystery in the picture | "Something is wrong with this chair." |
| A promise with a number | "Three taps, and your phone lasts all day." |

Then choose the shape that fits. Do not use the same one every time.

| Shape | Turns |
|---|---|
| **Reveal** | Strange truth → how it works, step by step → the full picture → what it means for you |
| **Problem** | Something fails → why, really → the small change → the result |
| **Journey** | Here is one thing → follow it through three places → it comes back changed |
| **Count** | One, two, three, each smaller to say and bigger to see → the one that matters |
| **Mistake** | What everyone does → what happens inside → the better way |

Rules for the words:

- Short sentences. One picture in each. Mix lengths: five words, then twelve, then three.
- Real verbs: dives, folds, leaks, waits. Drop *very*, *really*, *amazing*, *unlock*, *journey*, *in today's world*.
- Say what the picture cannot show. If the picture already shows it, cut the words.
- Write numbers as spoken: "one in five", not "20.3%".
- Leave air. A full stop is a breath, and the best image deserves half a second of silence.
- End on a thought or a small action, never on "like and subscribe".
- Read it aloud. Rewrite anything you trip on.

### News, technology, business: the adult voice

For real events and anything for a grown-up audience, do not teach and do not tell a gentle parable. The reference Momot gives is Fireship: fast, dry, exact.

- **Name things.** Which bank, which date, how much, who says so. The viewer came for what happened, how and why.
- **Every sentence is a fact, or a joke about a fact.** No metaphors that need explaining, no "imagine", no morals, no life lessons.
- **Voice:** Momot chose **Tano** for this style (`"narrator": "tano"`, `"voice": {"speed": 1.2}`); any persona's voice can narrate this way.
- **About 3 words a second,** pauses of 0.3 to 0.6 s, a new picture every two to three seconds.
- **Say what is not known.** "No exploit has been named" is news. Attribute claims, show figures that disagree side by side, never link events no source links.
- **Joke about institutions and bugs,** never about victims. End on one useful line.

Example: `episodes/pakistan-bank-hacks`.

## 4. Draw the storyboard

One row for every phrase. If the "seen" column says only "Milo talks", there is no shot yet.

| Words | Seen | Place and shot | Persona | Heard |
|---|---|---|---|---|
| This tiny seed is hiding a giant. | A seed; a tree sketches itself around it, far too big for the frame | Park, full → two | Walks in, stops, looks up | Leaves, a soft pop |
| Give it water, and it wakes up. | A cutaway of soil; drops sink; the seed cracks | Garden, two, slow push | Points, leans in | Drip |
| First, a root dives down. | The root draws itself downwards on "dives" | Same place, closer | Follows it with their eyes | |

- **Show it happening.** Growth grows, heat rises, money stacks. A thing appearing next to its name explains nothing.
- **Find the picture for the abstract.** Interest is a snowball. A habit is a path worn in grass. Memory is a drawer.
- **Change something every two to four seconds:** the object, the shot, the place or the persona's position.
- **Carry one object through.** The seed in the first shot is the tree in the last.
- **Never the same view twice in a row.** Go wide to close, not close to slightly closer.
- **The picture lands with its word**, or just before it. Never after.
- **Words on screen are the last resort.** A number or a two-word label, never a sentence.

## 5. Build what this idea needs

Draw new objects for every video. Reuse one only when it is truly the same thing.

- **Everyday:** 2D illustrations as SVG, standing in the real place. Copy `episodes/a-giant-in-a-seed/art/draw.py` as a start.
- **Canopy:** 3D props. Use the ones in [WORKFLOW.md](WORKFLOW.md) when they fit. Otherwise add a new class to
  `engine/props.py`, modelled on `Sprout`, with one `update` from 0 to 1.

Hands should really touch things: use `hold` when the persona pushes, lifts or carries.

Drawing well:

1. Start from the outline. The object must be known by its silhouette alone.
2. Three depths for each part: a base colour, a soft shade on one side, a small light on the other.
3. Rounded corners, slightly uneven lines, four to six colours from the theme, one accent.
4. Give every part that moves its own `id`, and put its origin where it would really turn or grow.
5. Leave out what does not explain: no faces on objects, no sparkles, no arrows if movement can say it.
6. Look at it at phone size. If it is not clear in half a second, make it simpler and bigger.

## 6. Direct

All settings are in [WORKFLOW.md](WORKFLOW.md). Tie every moment to a spoken word, so nothing drifts when the voice changes.

**Camera.** `wide` to say where, `full` for movement, `two` for persona and object, `medium` for talking, `close` for feeling.
Push in when it matters, drift when it does not. A new place means a new thought.

**Acting.** Think of what the persona wants in each shot, then choose the mood: `curious` before the answer, `surprised` at the
turn, `proud` at the result. They look at the object first, then at the viewer. Two or three moods in ten seconds are plenty.
They enter by moving, and stand to one side so the object has room.

**Voice.** The persona's voice is fixed. You direct it with the writing: commas slow it, full stops rest it, a question mark
lifts it, an exclamation mark adds energy (one per video). Never change the pitch and never add effects. Spell difficult names
the way they sound in `pronunciation.json`.

## 7. Check before the long render

Make a proof sheet (`tools/proof.py`, see [WORKFLOW.md](WORKFLOW.md)) with the middle of each shot and every action, and **look at
every picture**:

- [ ] With the sound off, is the idea still clear?
- [ ] Is the first frame worth stopping for?
- [ ] Does anything cover a face, a hand, the object or the subtitle?
- [ ] Is the object big enough, fully in frame and touching the ground?
- [ ] Do the eyes look at what is being talked about?
- [ ] Do the feet stand on the ground, with the shadow starting at the shoes? Zoom in.
- [ ] Do hands or clothes pass through anything? Look at the shoulders when an arm crosses the body.
- [ ] Is there one clear thing to look at?
- [ ] Would a stranger guess the title from three of these frames?

A film is only as good as its worst frame. If one is wrong, find the cause and fix it for every film, not just for that frame.

Then make a draft video (`tools/make.sh episodes/<name> landscape draft`) and check the rhythm. Change the script or storyboard
now; it costs minutes. After the full render it costs hours.

## 8. Finish and deliver

Look at the **whole** finished file, a frame for every second at least, before anyone else sees it. Then deliver:

- the video
- a caption in the persona's spirit, with the credit line if [CREDITS.md](../CREDITS.md) asks for one
- one line each: the idea, the theme and persona, the sources of any facts
- anything you are not satisfied with, said plainly

A person approves it before it is published.

## Three examples to study

| Video | Theme, persona | Look at |
|---|---|---|
| `episodes/lift-a-rock` | Canopy, Kai | One object tells the whole story. He fails twice before he wins. Two arrows replace a sentence |
| `episodes/a-giant-in-a-seed` | Everyday, Milo | The promise of the first line returns as a real tree, in silence |
| `episodes/why-coffee-goes-cold` | Everyday, Ivy | The heat is something you can see. The wrong answer is shown before the right one |

Study how they think. Do not copy their shots.

## What makes it look cheap

| Seen | Instead |
|---|---|
| A character talking in front of a background | The character reacts to something that happens |
| Icons popping up in a row | One object that changes |
| A list read aloud | One item shown fully, the others in passing |
| Everything moves all the time | One movement at a time; the rest holds still |
| Cheering at every sentence | Calm, with one real moment of joy |
| The same opening as last time | A new first image for every video |
