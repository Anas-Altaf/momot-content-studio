# What we learned

Not rules to copy: ways of thinking that went wrong, and the question that would have caught each. The answers will be different in every film; the questions are not. Read this before planning a film, and again before a render.

| What went wrong | Why it happened | Ask yourself |
|---|---|---|
| Glass racks for "how did they get in?" | A shape was borrowed from a reference without its meaning | What does this thing *mean* here? With the words covered, what would a stranger say it shows? |
| Boxes and squares in every scene | The reference was copied instead of understood: its look was the point, not its objects | If I had never seen the reference, which object would I choose for this sentence? |
| Tally marks for attacks on banks | The easiest way to show a number, not the way to show what happened | Am I showing the event, or only counting it? Would a professional be proud of this? |
| A small icon at the top, nothing below | Each scene was checked for being right, not for being beautiful | Where does the eye go, and is there anything there? |
| Objects made on the way, unseen, one with a home button from 2015 | Making and judging happened at the same time | Have I looked at every object alone, before it had a job to do? |
| English at 190 words a minute, like a book read aloud | The script was written to be correct, and the voice was made faster to be lively | Would I say this sentence to a friend? Liveliness is in the words, not in the speed |
| Urdu to show off Urdu | The language was treated as a subject, not as how people talk | Who says it like this, and when did I last hear it? |
| A suspect behind bars | The strongest picture was taken, not the true one | Does the picture claim more than the source? |
| Pictures ahead of the voice, or a black gap at the best joke | Timing was trusted because it was computed | Have I looked at the moments around every pause? |
| Urdu that stopped for breath after one small word | Long pauses were only made shorter; nobody asked whether a pause belongs there | Would a person breathe here? Breath belongs to the end of a thought |
| Well-known apps shown as our own blank phones | The kit could draw a phone, so nobody asked how the real one looks | Who is named here, and what do their own users see every day? |
| Every scene cut off and built from nothing | Scenes were planned one by one, from a table | What from this picture does the next sentence still talk about? Can it stay and change? |
| One big red cross over five apps, for "no confirmed link" | The mark was put in the middle because there was room | What exactly is denied? Put the mark on that, and on nothing else |
| A cross that was still being drawn when its scene left, only in Urdu | The timing was tuned on one language; the other speaks faster | Does it still fit when somebody says this in half the time? Tie things to moments, never to seconds that happened to work |
| Background music, tried three times, disturbed every time | It was added because films usually have it, by somebody who cannot hear it | Does this film need it, or do I only expect it? What is not there cannot disturb |
| A ship sailing through the scene before its own | It waited just outside the picture, and the view travelled over it | Where is each thing before its moment? If it can be seen, it is not waiting |
| Two scenes in the same place, with a journey between them | Every sentence got its own scene | Is this still the same place? Then let it stay, and change only what the sentence changes |
| A repair for English that broke Urdu, seen only on the finished sheet | It was tested on the film that showed the fault, not on the others | Who else uses this? Let a script compare every film before and after, in every language |
| Drops floating over the cup, only in the wide Urdu version | The cup was mirrored for right-to-left, the drops around it were not | What stands near it? Mirror things that belong together, or none of them |
| Urdu labels touching the subtitles in square, and the check said "nothing to see" | The reviewer hid the subtitles before it measured the words | What does the check NOT look at? Show it a known mistake and see it fail; then run it over the films already made |
| A cheerful "done" about something that had not started | The step was assumed, not checked | What have I seen with my own eyes? |

**The habit behind all of them:** make, then step back and look as a stranger who owes us nothing. Then change the weakest thing and look again. A film is finished when the weakest thing is good.

## When something new goes wrong

1. Find the *thinking* that led to it, not only the scene.
2. Write one row here, with a question that fits other films too. If a row only fits one film, it belongs in that film's `direction.md`.
3. Can a machine see it? Then teach it to `engine/motion/review.py`, so that nobody has to remember. Show it the old film once: it must complain about it.
4. Remove rows that have become a habit or that a check now covers fully. This page must stay short enough to be read.

## What the machine watches

`tools/review.sh <episode>` looks at a film once a second, and `render` runs it first. It reports, with the second it happens: half of the stage empty · a picture that stands still · something in the place of the
subtitles · words too small to read · words that run into each other · speech too fast · a voice that stops inside a sentence. It stops the render. If a finding is on purpose, say why in `episode.json`: `"accept": [{"at": 21, "why": "the joke needs a second of black"}]`.
It cannot see meaning, truth or beauty. That stays with you.
