# Stack

Free tools only. No paid services and no image or video generation models. `tools/setup.sh` installs all of it except
Python 3.13, Node 22 and ffmpeg.

| Job | Tool | Licence |
|---|---|---|
| 3D characters, sets, rendering | Blender 5.3.1 (`bpy`, Cycles on the processor) | GPL; it does not apply to what you render |
| 2D text and graphics | HyperFrames 0.10.81 | Apache 2.0 |
| 2D animation library | GSAP 3.15.0 with its DrawSVG, MorphSVG, MotionPath and SplitText plugins | GSAP standard licence, free for commercial use |
| Films without characters | Our own kit and frame renderer, drawn by Chrome through `puppeteer-core` | Ours; Apache 2.0 |
| Maps | `d3-geo`, `topojson-client`, `world-atlas` (Natural Earth) | ISC; map data is public domain |
| Voices | Qwen3-TTS 1.7B, on this machine | Apache 2.0 |
| Urdu voice | Chatterbox Multilingual, Hindi model, on this machine. It puts an inaudible mark in the sound that says it was made by a machine | MIT |
| Urdu letters | Gulzar, from Fontsource | OFL 1.1 |
| Solid objects | Blender (bpy) with Cycles, on the processor; svgelements reads the paths | GPL (the pictures are ours), MIT |
| Faces and bodies of the children | Ellie and Snow rigs, Blender Studio | CC-BY: [credit required](../CREDITS.md) |
| Real places, light, fabrics | Poly Haven photographs and scans | CC0 |
| Compositing | OpenCV | Apache 2.0 |
| Sculpting maths | SciPy, scikit-image | BSD |
| Word timings | Whisper base.en through faster-whisper | MIT |
| Lip sync | Rhubarb (`rhubarb-lip-sync-wasm`) | MIT |
| Characters, sets, props | Our own Python code | Ours |
| Cloth | Our own simulation | Ours |
| Music, ambience, effects | Our own Python code | Ours |
| Fonts | Outfit; for Signal, any family from Fontsource. Check its licence; nearly all are SIL Open Font Licence | SIL Open Font Licence |
| Assembly, mixing, export | ffmpeg | LGPL/GPL |

## Speed

Measured on 4 processor cores with no graphics card.

| Task | Time |
|---|---|
| Install everything (about 7 GB) | Depends on your internet speed |
| Voice, timings and lip sync for a 20-second script | 2 to 3 minutes |
| One small check frame | 3 to 8 seconds, plus about 10 to start |
| One finished Canopy frame (720p, enlarged to 1080p) | 6 to 9 seconds |
| One finished Everyday frame (characters 720p, place 1080p) | 6 to 9 seconds |
| **One minute of finished video** | **About two and a half to three and a half hours** |
| Changing only subtitles, diagrams or sound | About a minute |
| Signal: a sheet of 12 moments | About 3 seconds |
| Signal: a 50-second draft with sound | 1 to 2 minutes |
| **Signal: 50 seconds finished, 1080p at 30 frames a second** | **2 to 4 minutes** |

Animation runs at a full 24 frames a second. Text and diagrams are drawn at 1080p. For sharper 3D, set `renderScale` to 1 in
`theme.json`; expect a little over twice the render time. For a quick draft, set `characterStep` to 2.

## Limits

- Characters are stylised, even in real places. For real people, film them or use free stock footage.
- The voice model could copy a real person's voice. Do not: use only the designed voices.
- One persona speaks per video. Two on screen together is not built yet.

## Links

- Voice model: <https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base>
- Safe free sources: Poly Haven (CC0 3D assets), Pixabay (free licence; check each item), Google Fonts (mostly OFL)
