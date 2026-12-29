# Stack

Free tools only. No paid services and no image or video generation models. `tools/setup.sh` installs all of it except
Python 3.13, Node 22 and ffmpeg.

| Job | Tool | Licence |
|---|---|---|
| 3D characters, sets, rendering | Blender 5.3.1 (`bpy`, Cycles on the processor) | GPL; it does not apply to what you render |
| 2D text and graphics | HyperFrames 0.10.81 | Apache 2.0 |
| 2D animation library | GSAP 3.15.0, loaded from a CDN when rendering | GSAP standard licence, free for commercial use |
| Voice | Kokoro 82M | Apache 2.0 |
| Word timings | Whisper base.en through faster-whisper | MIT |
| Lip sync | Rhubarb (`rhubarb-lip-sync-wasm`) | MIT |
| Music and effects | Our own Python code | Ours |
| Font | Outfit | SIL Open Font Licence |
| Assembly, mixing, export | ffmpeg | LGPL/GPL |

## Speed

Measured on 4 processor cores with no graphics card.

| Task | Time |
|---|---|
| Install everything | 25 seconds |
| Voice, timings and lip sync for a 5-second script | 13 seconds |
| One small still of the host | 2 to 5 seconds |

Animation is rendered at 720p, 12 drawings a second, then enlarged to 1080p. Text is drawn at full size. For sharper 3D
use `perform.py --scale 1`; expect roughly twice the render time.

## Limits

- No realistic people or live action. Film it, or use free stock footage, and edit it here.
- Kokoro cannot copy a real person's voice.

## Sources that are safe to add

Poly Haven (CC0 3D assets and textures), Pixabay (free licence; check each item), Google Fonts (mostly OFL).
