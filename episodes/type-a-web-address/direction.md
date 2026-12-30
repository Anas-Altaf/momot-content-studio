# Direction: What happens when you type a web address?

**Promise:** the hidden trip behind one press of a key. **One idea:** you type a name, but machines need a number first. **Surprise:** what
comes back is not a page; the browser builds it on your side. **Viewer:** curious, no programming, on YouTube.

**What moves:** the address itself, twelve tiles. **What happens to it:** a name turns into a number, the number becomes the bridge, and at
the end it walks home and is a name again. **What breaks:** the question runs to the edge of the island and finds only dark. **What it is
like:** islands at night, and no road until you know the number. **How it ends:** the same row of letters, the empty window now full.

**Sub-theme:** `tech-world`, as it is. Drawn for this film: the tile that turns over, the see-through tunnel, the owl. Everything else is the kit.
The one variable is what a thing says: paper is asked, mint is answered. Red is used once, for the one who listens in.

| Words | Seen | Heard |
|---|---|---|
| You type a web address, and press enter. | Letters stand up in the address bar, an empty window behind them | Keys, a click |
| But your computer has a problem. | The question rolls to the edge of the island and stops | A small bump |
| It has no idea where that is. | Pull back: a night full of identical islands. **Stillness, no music** | Nothing |
| Names are for people. Machines find each other by numbers. | Every island shows its number | Blips |
| So it asks the directory, called DNS. | Twenty index cards; one rises | Cards |
| And back comes a number. | Twelve letters turn over into twelve digits | Twelve clicks |
| Now there is a way across. | The digits run out over the dark and lie down as a bridge | Twelve landings |
| Your browser knocks. The server answers. | Over, back, over: the bridge dips under each | Two knocks |
| A secret code; nobody in between can read | A tunnel closes, a lock lands where it meets. A red eye watches | A lock, a buzz |
| Only then does it ask for the page. | The request turns to nonsense inside; the eye gives up | Power down |
| It's pieces. Words. Colours. Pictures. | Sealed slabs come back, each becomes itself on its word | Pops |
| Your browser builds it | Bare words, then colour, then the owl | Landings, a chime |
| All of that, in about one second. | The whole world; one light runs the whole route in exactly one second | A rush |
| And all you did was type a name. | The bridge walks home and turns back into letters. The owl blinks | Clicks |

**Smile:** the eye that gives up; the button that says Hoot; the owl's double blink. **Music:** the kit's band, 100 bpm, Am9 Fmaj7 Cmaj7 G6.

## Facts

Name lookup, connection, encryption, request, response, building the page, in this order:
[MDN, How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work). DNS: RFC 1034. The three messages of a
new connection: RFC 9293. TLS 1.3: RFC 8446. Requests: RFC 9110. `.example` is reserved for examples (RFC 2606), and all the numbers shown come from
the three ranges reserved for documentation (RFC 5737), so nobody's real address is on screen.

**Made simpler, on purpose**

- The browser first looks in its own memory and the computer's; often no question to DNS is needed. This is a first visit.
- "The directory" is really a chain: a resolver asks the root, then `.example`, then the owner of the name. The road to it is already there because a
  computer is told the resolver's number when it joins a network.
- The number is not the road itself. Routers find the way, hop by hop. Without the number they cannot start.
- The knock is TCP. With HTTP/3 the knock and the secret code happen together.
- The number stays visible outside the tunnel on purpose: encryption hides what is said, not which machine you talk to.
- While agreeing on the code, the server also proves who it is, with a certificate. Not shown.
- The words come first and *ask* for the colours and pictures; they do not all arrive from one request.
- About one second is an ordinary good first visit, not a measurement: [good is under 1.8 s](https://web.dev/articles/fcp). The light makes one round; a
  real visit crosses the bridge several times.
