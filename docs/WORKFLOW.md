# Workflow

| Step | Do | Result |
|---|---|---|
| 1. Brief | Goal, audience, platform, length, theme | Agreed in a few lines |
| 2. Script | Hook, one idea, call to action. Read it aloud | `text` in `episode.json` |
| 3. Voice | `tools/speak.py <theme> <episode>` | `voice.wav`, `speech.json` |
| 4. Acting | Add beats, then render check frames | Approved poses |
| 5. Render | `perform.py <episode> <format>` | Frames; can be interrupted and resumed |
| 6. Assemble | `tools/finish.sh <theme> <episode> <format>` | Finished MP4 |
| 7. Check | Watch it with sound, then without. Check the text for typos | Pass, or back to the step at fault |
| 8. Publish | Caption, thumbnail, AI label if needed | Posted by a person |

After changing the script, run step 3 again and delete the episode's `frames-*` folder. Changing only captions or music
needs step 6 alone, which is quick.

Run the Python tools with `.studio/py/bin/python`.

## episode.json

```json
{
  "title": "Meet Momo",
  "text": "The exact words to be spoken.",
  "lead": 0.35,
  "tail": 1.7,
  "beats": [
    { "at": 0, "mood": "happy" },
    { "word": "words", "mood": "explain", "hop": true, "set": { "wingL": 60 } }
  ],
  "captions": ["The exact|words", "to be|spoken."],
  "graphic": { "type": "branch", "word": "spoken", "labels": ["Look", "Think", "Do"] }
}
```

- **lead / tail:** seconds of quiet before and after the voice.
- **beats:** when the host changes mood. Start with one at `"at": 0`. Use `at` (seconds) or `word`, with `nth` if the word
  repeats. `set` adjusts single controls; `hop` adds a jump.
- **captions:** every word of the script, in order. `|` splits the small line from the big line.
- **graphic:** optional, shown with the last caption. `branch` with three labels is the only type so far.

## Check frames

```bash
.studio/py/bin/python themes/canopy/blender/perform.py work/my-episode vertical --check 1,40,80 --scale .35
```

## Platform rules

- Label realistic AI video or audio on YouTube, Instagram, Facebook and TikTok. Clearly animated content is generally
  exempt, but a synthetic voice may still need a label: check the platform's current rules before posting.
- YouTube does not monetise repetitive, mass-produced AI videos. Every piece needs its own idea and script.
- A person approves everything before it is posted.
