# Writing and changing pages

Edit the files in `src/`, never the HTML. `python3 tools/build.py` turns them into pages.

## Changing an example

1. Edit or add a `.blood` file in the chapter's `examples/` folder.
2. Give it a line in `manifest.txt`: its name, how it should behave, and the error code if there is one.
3. Run `python3 tools/verify.py --record chapters/05` to run that chapter's examples and save their output.
4. Read the changes to the `.out` files. If a message changed, the text around it may be wrong now.
5. Run `python3 tools/build.py`.

Without `--record`, `verify.py` changes nothing and fails if any output differs. The modes are described at the top of [`tools/verify.py`](../tools/verify.py). A program may only be described as running, or as refused, if the manifest says so.

## The source format

A page starts with a title, a search title, a description and a lede between two `---` lines. The search title is what browser tabs and search results show, so it should make sense to someone who has not seen the course and contain the word Blood. The build also writes `sitemap.xml`. To prove to Google or Bing that the site is yours, add `google: CODE` or `bing: CODE` to the top of `src/index.md`; a verification file goes in the top folder of the repository. The rest is a small part of Markdown: `##` and `###` headings, paragraphs, lists, tables, fenced blocks, links, bold, italics and inline code. Lines that start with an HTML tag are passed through. These directives each stand on a line of their own:

| Directive | Result |
| --- | --- |
| `{code NAME}` | The whole of `NAME.blood` |
| `{code NAME @fn one..fn two}` | From the item that starts with `fn one` to the end of the one that starts with `fn two` |
| `{output NAME}` | The recorded output of that example |
| `{output NAME \| TITLE}` | The same, closed until the reader opens it. Use it after a question that it would answer |
| `{figure NAME}` … `{/figure}` | A drawing from `tools/figures.py`, with its caption |
| `{recall TITLE}` … `{/recall}` | One question per line, written `question \|\| answer` |
| `{quiz TITLE}` … `{/quiz}` | A question, then `- wrong \|\| why` lines and one `* right \|\| why` |
| `{predict NAME \| TITLE}` … `{/predict}` | The reader types the output of `NAME`. Expected mistakes follow as `- output \|\| why` |
| `{try TITLE}`, `{hint}`, `{solution}`, `{optional TITLE}` | An exercise, and parts that stay closed until opened |
| `{deeper TITLE}` … `{/deeper}` | An exercise off the main route. It stays closed until opened and is marked optional |

A fenced block marked `copy` gets a copy button. One marked `blood` is coloured but **not checked by any tool**, so use it only for fragments that can't stand alone.

## Rules for the text

- Say only what a run has shown, and name the version when a behaviour looks like it may change.
- Use a feature only after it has been explained, or tell the reader to copy it for now and say which chapter explains it.
- Each wrong answer in a quiz should be something a reader might really think, and its feedback should answer that thought.
- Say whether a refused program was unsafe or harmless.
- Cite a study only for what it found. What the course makes of it is a separate sentence.
- Draw something only if it shows what the text can't.

## Moving to a newer Blood

Change `VERSION` in `tools/verify.py`, run it, and go through every difference. Then update the version in chapter 0, the README, the home page, the About page and the links that contain `v0.0.26`, and run the setup steps again on a clean system.
