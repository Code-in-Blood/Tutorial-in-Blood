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

A page starts with a title, a search title, a description and a lede between two `---` lines. The search title is what browser tabs and search results show, so it should make sense to someone who has not seen the course and contain the word Blood. `published` and `updated` are dates. **Set `updated` to today when you change what a page says**: it is shown on the page and tells search engines to look again. A chapter also has a `summary` of three to five sentences that makes sense without the rest of the course. The build also writes `sitemap.xml` and `llms.txt`. To prove to Google or Bing that the site is yours, add `google: CODE` or `bing: CODE` to the top of `src/index.md`; a verification file goes in the top folder of the repository. The rest is a small part of Markdown: `##` and `###` headings, paragraphs, lists, tables, fenced blocks, links, bold, italics and inline code. Lines that start with an HTML tag are passed through. These directives each stand on a line of their own:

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
| `{errors}` … `{/errors}` | The list of error pages |
| `{try TITLE}`, `{hint}`, `{solution}`, `{optional TITLE}` | An exercise, and parts that stay closed until opened |
| `{deeper TITLE}` … `{/deeper}` | An exercise off the main route. It stays closed until opened and is marked optional |

A fenced block marked `copy` gets a copy button. One marked `blood` is coloured but **not checked by any tool**, so use it only for fragments that can't stand alone.

## Adding a compiler error

1. Make `errors/CODE/examples/` with a `broken.blood` that is refused with that code, a fixed version, and a manifest.
2. Write `src/errors/CODE.md`. Start with the answer, then show the program and its message, the reason, and the fix.
3. Add the code to `ERRORS` in `tools/build.py`. The list, the sitemap and the links under each chapter follow from that.

## Keeping it accessible

- Every column of a table needs a heading. With three columns or more, the first one names the row.
- `panel` and `timeline` in `tools/figures.py` need a `desc`. It is shown under the drawing as text, so it must say everything the drawing says.
- Don't let colour alone carry a meaning.
- Run `npm test` in `tools/accessibility` after a change to the templates, styles or script.

## Rules for the text

- Say only what a run has shown, and name the version when a behaviour looks like it may change.
- Use a feature only after it has been explained, or tell the reader to copy it for now and say which chapter explains it.
- Each wrong answer in a quiz should be something a reader might really think, and its feedback should answer that thought.
- Say whether a refused program was unsafe or harmless.
- Cite a study only for what it found. What the course makes of it is a separate sentence.
- Draw something only if it shows what the text can't.

## Moving to a newer Blood

Change `VERSION` in `tools/verify.py`, run it, and go through every difference. Then update `VERSION` in `tools/build.py`, the version in chapter 0, the README, the home page, the About page and the links that contain `v0.0.26`, and run the setup steps again on a clean system.
