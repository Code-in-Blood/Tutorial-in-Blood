# Tutorial in Blood

A free course in the [Blood programming language](https://github.com/anomalyco/blood) for people who know Python, or something like it, and have never had to think about memory. The main route teaches you to read Blood and to judge it, including code that an AI agent wrote. Writing whole programs comes after that, for those who want it.

**Read it at <https://code-in-blood.github.io/Tutorial-in-Blood/>.**

## Credit

Blood is made by [the Blood project](https://github.com/anomalyco/blood) and its contributors, and has its own site at [blood-lang.org](https://blood-lang.org/). This repository is an educational resource about their work. It does not contain the language, its compiler or its standard library, and it is not an official or endorsed part of the project.

Bugs in Blood belong in [their issue tracker](https://github.com/anomalyco/blood/issues). Mistakes in the course belong in [ours](https://github.com/Code-in-Blood/Tutorial-in-Blood/issues). If the course gets you interested in the language, consider giving [their repository](https://github.com/anomalyco/blood) a star.

## Research

The course is based on lessons from two studies of how people learn Rust: [A Grounded Conceptual Model for Ownership Types in Rust](https://doi.org/10.1145/3622841) (Crichton, Gray and Krishnamurthi, 2023) and [Profiling Programming Language Learning](https://doi.org/10.1145/3649812) (Crichton and Krishnamurthi, 2024). Their authors have not reviewed or endorsed it. All sources are on the [About page](about/).

## The course

| Chapter | |
| --- | --- |
| 0 | [Set up and run](chapters/00-setup/) |
| 1 | [Values and tests](chapters/01-values/) |
| 2 | [Lending a value](chapters/02-lending/) |
| 3 | [Shapes of data](chapters/03-shapes/) |
| | [Review A](reviews/a/) |
| 4 | [Giving a value away](chapters/04-giving/) |
| 5 | [Looking inside a value](chapters/05-views/) |
| 6 | [Fixing ownership errors](chapters/06-fixing/) |
| | [Review B](reviews/b/) |
| 7 | [When things fail](chapters/07-failures/) |
| 8 | [Asking for services](chapters/08-services/) |
| | [Practice: reviewing an agent's changes](practice/agent/) |
| | **Going further** |
| 9 | [Build the word counter](chapters/09-word-counter/) |
| | [Practice: splitting a bill](practice/bill/) |
| | [Review C](reviews/c/) |

[Why Blood?](why/) compares the language with Python, Go and Rust, and looks at the case for code written by AI agents.

Two pages are for looking things up: [Blood for Python programmers](python/) and [compiler errors in Blood](errors/).

On GitHub these links lead to folders. To read the course from a copy on your computer, open `index.html` in a browser.

Everything is written for **Blood 0.0.26**. Blood is early pre-alpha software, and other versions may behave differently.

## What has been checked

Every program in the course was run with Blood 0.0.26 on Linux, including the ones that are meant to fail. The compiler messages on the pages are the recorded output of those runs. The setup steps were run on clean copies of Ubuntu 24.04 and 26.04.

The Windows steps (WSL 2, or Blood directly on Windows) have not been tried on a Windows PC. macOS, ARM processors, Fedora and Arch have not been tried either.

The pages use no trackers and store no answers. The [Accessibility page](accessibility/) says what was tested and what was not. The research behind the course, with its limits, is on the [About page](about/).

## License

The text and diagrams are under [CC BY 4.0](LICENSE-TEXT): share and adapt them, and give credit. The example programs, scripts and styles are under the [MIT license](LICENSE). Blood itself has [its own license](https://github.com/anomalyco/blood/blob/v0.0.26/README.md#issues-and-license).

## Working on it

The text is in [`src/`](src). The HTML pages are built from it and committed, so the site needs no build step on the server. You need Python 3 and nothing else.

```
python3 tools/verify.py        # run every example with Blood 0.0.26
python3 tools/build.py         # rebuild the pages
python3 tools/check_site.py    # check links, headings, ids and labels
```

A fourth check opens every page in a browser and looks for accessibility problems. It needs Node and Chrome, and runs on every pull request:

```
cd tools/accessibility && npm ci && npm test
```

| Folder | Contents |
| --- | --- |
| [`src/`](src) | The text of every page |
| `*/examples/` in `chapters`, `errors`, `practice`, `python` and `reviews` | The programs, their recorded output, and a manifest saying how each should behave |
| [`tools/`](tools) | The page builder, the diagrams, the checkers, and the script that tells search engines which pages changed |
| [`assets/`](assets) | One style sheet and one script |
| [`top-level-site/`](top-level-site) | A small second site for `code-in-blood.github.io`, with the crawler rules |
| [`docs/design.md`](docs/design.md) | Who the course is for, and why it is built this way |
| [`docs/authoring.md`](docs/authoring.md) | How to write or change a page |
| [`probes/`](probes) | Small programs that show how Blood treats Python habits |
