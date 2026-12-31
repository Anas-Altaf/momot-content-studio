# Languages

English is the default. A script in another language is written in that language from the first line, never translated word by word.

## Pairs: one film, any voice, any screen

A film is drawn once. What is **spoken** and what is **read** are chosen apart, as a pair `<spoken>-<screen>`:

| Pair | Voice | Words on the screen and subtitles | For |
|---|---|---|---|
| `en-en` | English | English | Everyone |
| `ur-en` | Urdu | English | Pakistanis who read English more easily; also viewers who do not speak Urdu |
| `ur-ur` | Urdu | Urdu, and the picture turns round to read from the right | A fully Urdu channel |
| `en-ur` | English | Urdu | Possible the same way; needs `captions` in Urdu |

```
./studio voice <film> ur                     # record Urdu once; every pair that speaks it shares the recording
./studio look <film> 3,9,20 ur-en            # look at some moments
./studio render <film> ur-ur                 # the film
./studio all <film> vertical en-en ur-en ur-ur   # all three, one after another
```

**What a film needs**

1. In `film.html`, every word on the screen goes through `tr("Your move")`; a value goes in like `tr("{m} min remaining", { m: 5 })`.
2. For a screen read from the right, `S.mirror` is true: turn rows, sides and directions round with it. Example: `episodes/bank-hacks-on-the-board/film.html`.
3. `langs/<language>.json` beside it, with `text`, `say` and `pauses` (the script), `marks` (which of its words stands for the word the film waits for), `screen` (the words on the screen)
   and `captions` (the same sentences in another language, one for one). The tool stops and names what is missing.

**A new language** is one file in `languages/` (name, direction, narrator, pace), a voice that can speak it, and letters if the fonts lack them.

## Urdu

Needs `tools/setup.sh urdu` once. In `episode.json`:

```json
{ "language": "ur",
  "text": "نہ کوئی نقاب، نہ فرار کی گاڑی۔",
  "say":  "न कोई नक़ाब, न फ़रार की गाड़ी।" }
```

- **`text`** is what the viewer reads: Urdu script, Urdu punctuation (۔ ، ؟).
- **`say`** is the sound of the same words in Hindi letters, because the speech model reads those. It must match `text` **word for word**: the recorder stops if the counts differ. It is never shown.
  Keep the Urdu sounds with the dotted letters: ق क़ · خ ख़ · غ ग़ · ز ذ ض ظ ज़ · ف फ़. Write English words as they are spoken in Pakistan: سسٹم सिस्टम.

Everything else works as in English: `S.at("بینک")` finds a word, `pauses` take a word as it stands in `text`, and `S.subtitles()` runs from right to left.

**The words**

- **Write as Pakistanis really talk, not to show off Urdu.** English words stay English: سٹاف، ٹارگٹ، ٹرانسفر، پرسنٹ، کسٹمر، اپڈیٹ، ٹینشن، سمپل. Momot turned down a script with عملہ, نقاب, اعتراف and وضاحتیں.
  "ٹینشن والی بات یہ ہے", not "اصل پریشانی کی بات یہ ہے". Hindi words that Pakistanis do not use sound just as wrong.
- Money in **lakh and crore**, not million: 320 million is 32 کروڑ. Digits on screen stay 0 to 9.
- The adult voice of `CRAFT.md` holds: names, dates, amounts, who says so.

**The picture**

- Every font of a sub-theme gets the letters of **Gulzar** by itself: round, upright and easy to read, close to the Jameel style, and open source. Name no other font.
- Nastaliq is tall and slants. Leave more room above and below than for English, use larger sizes, never letter-spacing, and never build a word letter by letter: Urdu letters join.
- Code that lays out words one by one asks `S.rtl(text)`. In `night-board`, titles and panels turn round by themselves. **`pop-theatre` and `soft-craft` build their titles from single English letters and cannot write Urdu titles yet.**
- Let a story run from right to left where it is a row of steps.

**Before it goes out,** someone who speaks Urdu must listen to it. The machine check only shows that no word is missing, not that the accent is right.
