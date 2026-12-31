# Sub-themes of Signal

A sub-theme is a **fixed look**. Two videos in the same sub-theme must look as if one person made them on the same day, even when
their topics, stories and scenes have nothing in common.

| Sub-theme | In one line | Reach for it when the topic is |
|---|---|---|
| [tech-world](tech-world/LOOK.md) | Glowing machines on dark solid islands seen from a low front camera, minimal icons on tiles | Web, apps, servers, networks, AI, security, system design |
| [paper-atlas](paper-atlas/LOOK.md) | Ink and cut paper, one red, everything measured | Science, study concepts, geography, space, history, everyday machines |
| [pop-theatre](pop-theatre/LOOK.md) | A pastel stage seen from the front, props and tickets | Ideas that need a comparison, business, money, services, beginners |
| [soft-craft](soft-craft/LOOK.md) | Embroidery on yellow cotton, buttons and thread | Habits, health, learning, family, slow and human subjects |
| [night-board](night-board/LOOK.md) | Marker, dark panels and line icons on a black board | System design, cloud, AI, hacks, step-by-step processes, vertical shorts |
| **auto-subtheme** | A new look invented for this one video | A one-off that should look like nothing else |

![The same scene in every sub-theme](overview.jpg)

**Which one?** If the request names a sub-theme, use exactly that. If the video belongs to a series or a channel that already has one,
keep it. If nothing is named, use `auto-subtheme`, and say so when you deliver.

## How it works

`"subtheme": "tech-world"` in `episode.json` loads the kit: colours, fonts, icons, interface parts, movement, sounds, band and
subtitles. The film then draws **with the kit**:

```js
const L = S.look, { at } = S;
L.frame(t => {
  const wire = L.link([[430, 470], [800, 470]], { on: 1, k: S.go(t, at("sends"), at("sends") + .5) });
  L.icon("phone", 300, 470, 260, { k: L.in(t, "phone"), state: "on", label: "you" });
  const q = wire.at(S.go(t, at("travels"), at("travels") + 1)); L.packet(q[0], q[1]);
});
L.say("appear", "phone"); L.say("send", "travels"); S.subtitles();
```

Every kit has the same tools under the same names; the list is at the top of `base.js`. All icons are in `icons.js` and in each
`sheet.jpg`. Start with the sheet: it shows everything the kit can draw.

## A kit is a base

A kit fixes the hand (line, light, type, colour roles, movement) and nothing else. It must carry a subject nobody has thought of yet. So: no subject words, no finished scenes, no typed positions in
a kit; tools that take any content and any size; everything optional. `tools/range.sh <name>` draws a kit's `range.html`, unrelated subjects in both formats, as the test of that.

**The kit never chooses the picture; the sentence does.** For each sentence, find the one object that says it, draw it in the hand of the kit, and leave the rest of the board empty. Cover the labels: if
the picture no longer says the sentence, change the picture. See [night-board](night-board/LOOK.md#the-picture-is-the-sentence).

## The rules that keep it one studio

1. **Draw with the kit.** If the kit has it, never draw your own version: no second kind of button, window, arrow, tick or phone.
2. **Take colours only from `L.color`**, each for its own role. No new colours, not even "slightly lighter".
3. **Only the kit's fonts.** Only the kit's subtitles. Only `L.say` for ordinary sounds, and the kit's band: a film chooses tempo within
   10%, chords and `energy`, never other instruments.
4. **Need something the kit lacks?** Draw it so it could have been there from the start: same light, same corners, same line, same shadow,
   same three tones. If a second film could use it, add it to the kit: an icon to `icons.js`, a part to every `look.js`. Then redraw the
   sheets with `tools/subtheme-sheet.sh <name>`.
5. **Do not call `S.canvas` or `S.grain`.** The kit has done it. Move `L.cam` (`L.cam.to`, or `L.go` in tech-world) on the
   timeline: a change made inside `L.frame` comes one step too late.
6. **Compare before you finish.** Put your sheet of moments beside `sheet.jpg` and beside the last film in the same sub-theme. If you can
   tell which one is new, something is wrong.

**What stays free:** the story, the comparison, the hero object, the layout of each shot, the order of things, the joke. A sub-theme
keeps the hand the same; it must not make every video the same video.

## A new sub-theme

Good looks are born in `auto-subtheme`. When Momot likes one and wants more like it: copy the kit closest to it, move the look into
`look.js`, `look.css` and `look.json` with the same tool names, write its `LOOK.md`, draw its sheet, add it to the table above. Agree
the name first.
