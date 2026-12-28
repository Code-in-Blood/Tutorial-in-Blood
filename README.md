# Tutorial-in-Blood

A tutorial for the [Blood](https://blood-lang.org/) programming language, for people who already know Python or a similar language. No Rust or C experience is needed. It uses findings from cognitive science to explain ideas clearly and help you remember them.

Everything here targets **Blood 0.0.26**. Blood is a pre-alpha language, so other versions may behave differently.

## Read it

GitHub shows the source of a chapter, not the page. To read one, clone or download this repository and open the chapter's `index.html` in a browser. Quiz answers are not saved or sent anywhere.

| Chapter | Page | Status |
| --- | --- | --- |
| 0. Set up and run | [`chapters/00-setup/index.html`](chapters/00-setup/index.html) | Draft |

Chapters 1 to 9 are outlined in the [design document](docs/design.md) and not written yet.

The Ubuntu setup steps were run on clean copies of 24.04 and 26.04. The Windows steps, through WSL 2 or directly, have not been tried on a Windows PC yet.

## What is in this repository

- [`chapters/`](chapters): one folder per chapter, with the page and the solution to its exercise.
- [`docs/design.md`](docs/design.md): who the tutorial is for, the research behind it and the chapter outline.
- [`probes/`](probes): small programs that check how Blood really behaves. Most are meant to fail.
