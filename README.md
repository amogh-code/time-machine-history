# Time Machine History

**Plug into the past: https://amogh-code.github.io/time-machine-history/**

![The switchboard](pictures/board.jpg)

Thirty people from history, on a telephone switchboard. Drag the plug to a face and ask. They answer only in words they really left behind, each with its date, its source and the hands it passed through. No text is generated.

## What is inside

- 5.2 million words by 30 people, in 89,357 passages, from Project Gutenberg, Wikisource, Standard Ebooks and Wikipedia (Hultzsch's Ashoka).
- 245 answers picked by hand. The build fails if one is not word for word in its source.
- A search engine that runs in the browser: word search, then meaning (`mdbr-leaf-ir`), then a small reader (`ms-marco-TinyBERT-L2-v2`). Both models run in 80 lines of C compiled to WebAssembly (`engine/encoder.c`).
- Portraits drawn as wires that behave like strings.
- Four pages around the tool: [Home](https://amogh-code.github.io/time-machine-history/), [Product](https://amogh-code.github.io/time-machine-history/product.html), [About](https://amogh-code.github.io/time-machine-history/about.html) and [How it’s made](https://amogh-code.github.io/time-machine-history/made.html), where the real search runs in front of you.
- On a phone the plug sits by your thumb and a swipe rings the next person. On a laptop you can type a name, press Enter, pick questions with 1 to 9 and hang up with Escape.

## How well it works

| | |
|---|---|
| First passage is on the subject (267 questions, people held out) | 76% |
| One of the first three is (same questions) | 85% |
| Stays silent on questions nobody then could answer | 92% |
| Wrongly stays silent on fair questions | 14% |

"On the subject" is checked with a word pattern written for each question (`data/questions.json`), so it is looser than "the best possible answer". The questions and the hand-picked answers were written by the same person, and many of the questions overlap.

## Build

```
npm install
TMH_RAW=<folder of source texts> python pipeline/witnesses/pepys.py    # and the others: texts to dated documents
node build/passages.ts                                                 # cut into passages
python pipeline/vectors.py <leaf model folder>                         # meaning vectors
python pipeline/weights.py <models folder> 256                         # pack the models
sh engine/build.sh                                                     # C to WebAssembly
npm run build
npm test
```

`node build/bench.ts` prints the scores, and `node build/facts.ts` saves them for the How it’s made page. With `public/` served on port 8123, `node tools/pictures.mjs` retakes the screenshots, and `node test/pages.mjs` and `node test/toys.mjs` try every page in a real browser. `public/` is the finished site.

## Licences

Code: MIT. Texts: public domain. Models: Apache-2.0. Fonts: SIL Open Font License. Portrait credits are on the How it’s made page under "The portraits". The wire version of Cicero is CC BY-SA 4.0, after a photograph by José Luiz Bernardes Ribeiro.
