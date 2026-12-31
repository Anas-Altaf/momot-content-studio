# Languages

English is the default. A film in another language is written in that language from the first line, never translated word by word.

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

- Write as an educated Pakistani speaks: short, direct, with the English words people really use (بینک، ایپ، سسٹم، ہیکر). Bookish Urdu and Hindi words (such as *समाचार*, *धन्यवाद*) both sound wrong.
- Money in **lakh and crore**, not million: 320 million is 32 کروڑ. Digits on screen stay 0 to 9.
- The adult voice of `CRAFT.md` holds: names, dates, amounts, who says so.

**The picture**

- Every font of a sub-theme gets the letters of Noto Nastaliq Urdu by itself. Name no other font.
- Nastaliq is tall and slants. Leave more room above and below than for English, use larger sizes, never letter-spacing, and never build a word letter by letter: Urdu letters join.
- Code that lays out words one by one asks `S.rtl(text)`. In `night-board`, titles and panels turn round by themselves. **`pop-theatre` and `soft-craft` build their titles from single English letters and cannot write Urdu titles yet.**
- Let a story run from right to left where it is a row of steps.

**Before it goes out,** someone who speaks Urdu must listen to it. The machine check only shows that no word is missing, not that the accent is right.
