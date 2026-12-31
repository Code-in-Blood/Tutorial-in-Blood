---
title: Build the word counter
search: Build a word counter in Blood
description: A guided project in Blood that combines the whole course into a tested command-line program that counts the words in a file.
lede: You have every piece you need. This chapter puts them into one program, and gives you less help with each step.
published: 2026-12-28
updated: 2026-12-31
summary: A guided project: a command-line program that reads a file and prints its most frequent words. It is split into small functions, each with tests, and only the function that reads the file needs `std.sys.Fs`. It uses `Map`, `split_whitespace`, `sort_by`, command-line arguments and an exit status.
---
This chapter is for readers who want to write Blood themselves. If you have skipped the optional exercises so far, do those of chapters 4 to 6 first.

{recall From memory, before you open the answers}
You want a function that is easy to test. What should its signature leave out? || `needs`. Then the result depends only on the arguments.
`for w in words` lends you each word. What must you do before a map can keep one? || Clone it, or loop with `move words` if the list isn't needed afterwards.
What do `sort` and `sort_by` do to the list they are called on? || They change its order. To keep the old order, sort a clone.
Which `main` ends with a status that says something went wrong? || One that returns a `u8` other than 0, or lets a failure through.
{/recall}

The program takes the name of a text file and prints the five most frequent words:

{output on_story}

It should treat `The` and `the` as one word, ignore the punctuation around words, and say something helpful when the file isn't there. Start a new project with `blood new counter`. `blood new` puts `namespace counter` at the top of the file. Leave that line as it is and put your code below it. The listings here say `namespace hello`.

## A plan in signatures

Before writing any bodies, decide what each part takes and gives. In Blood a signature says so much that this is most of the design:

| Function | Takes | Gives |
| --- | --- | --- |
| `count_words` | the text | a map from word to count |
| `tidy` | one word | the same word in lower case, without punctuation around it |
| `ranked` | the map | a list of entries, most frequent first |
| `report` | the list and how many to show | the text to print |
| `report_file` | a path and how many to show | the same text, or a failure |

{quiz Before you start}
How many of these functions need `std.sys.Fs`?

- All of them, since they all work on the contents of a file. || They work on text. Where it came from is not their concern.
* One, `report_file`. || The others get their input as arguments. They can be tested without a file, pretend or real.
- Two, `count_words` and `report_file`. || `count_words` takes the text itself, not a path.
- None, because `main` provides the file system. || `main` provides it, but the function that reads has to ask for it.
{/quiz}

## Step 1: count the words

This step is worked out in full. It starts from `tally` in chapter 4, with `split_views` from chapter 5 supplying the words. The second test is there because files have more than one line.

{code count_bug}

{output count_bug}

The assertion compares two `Option` values, and this time the message doesn't show them. When that happens, print or work out the value yourself.

{quiz Diagnose}
For `"the cat\nthe dog\n"`, what did `count_words` count?

- `the` twice, and also two empty words || There are no two spaces in a row here, so there are no empty pieces.
- `the` once, because the map keeps only the last count || The first test shows that counts add up.
* `the`, `cat\nthe` and `dog\n`, once each || The text is cut only at spaces. A line break stays inside the piece, so the second `the` was never seen as a word.
- `the`, `cat`, `the` and `dog`, with `the` as two keys || A map has one entry for each key. Equal text is the same key.
{/quiz}

`std.text.split_whitespace` cuts at spaces, tabs and line breaks alike, and leaves out empty pieces. It gives a `Vec<str>` of owned words, so inside the loop `word` is a borrowed `str` and the way to copy it is `.clone()`:

{code count @fn count_words}

{output count}

## Step 2: tidy each word

Two functions from `std.text` do most of the work: `word.lower()`, and `std.text.trim_matches(word, ".,;")`, which removes any of the listed characters from both ends. Here is the frame, with the tests:

```blood
fn tidy(word: str) -> str {
    // lower case first, then trim . , ; : ! ? ( ) " '
}

test "tidy ignores case and the punctuation around a word" {
    assert tidy("\"Stop!\"") == "stop"
    assert tidy("don't,") == "don't"
    assert tidy("...") == ""
}
```

Inside text, a double quote is written `\"`.

After that, use `tidy` in `count_words`. The last assertion shows why that takes more than one changed line. Add a test for `count_words` with a text that contains `...` on its own.

{hint}
`tidy("...")` is empty, and an empty word should not be counted. The body of the loop needs an `if`.
{/hint}
{solution}
{code word_counter @fn tidy..fn count_words}

The apostrophe in `don't` stays, because only the ends are trimmed. By the same rule a dash standing alone counts as a word. Whether it should is a decision about your program, not about Blood; add `-` to the list if you disagree.
{/solution}

## Step 3: put them in order

Write `ranked(counts: Map<str, u64>) -> Vec<Entry>`. Define the struct `Entry` with a word and a count, fill a list from `counts.keys_view()`, and sort it as you did in chapter 6.

Words with equal counts need a rule too, or the order would depend on where they first stood in the text. Use alphabetical order. For text, `a.word.cmp(b.word)` puts the earlier word first.

{hint Hint 1}
The keys you loop over are borrowed from the map, and an `Entry` owns its word.
{/hint}
{hint Hint 2}
The result of the closure can come from an `if`: when the counts are equal, compare the words, otherwise compare the counts.
{/hint}
{solution}
{code word_counter @fn ranked}

`counts.lookup(word) ?? 0` never uses the 0, since each word comes from the map itself. `lookup` can't know that, so you still have to answer.
{/solution}

## Step 4: write the report

`report(entries: Vec<Entry>, most: u64) -> str` gives one line for each entry, such as `6 the`, and at most `most` lines. Decide what should happen when there are fewer entries than that, and when there are none, and write those tests first.

{hint}
`entries[i]` traps past the end. How far may `i` go?
{/hint}
{solution}
{code word_counter @fn report(}

{code word_counter @test "most | main.blood, the test}
{/solution}

## Step 5: read the file

`report_file(path: str, most: u64) -> str` reads the file and passes the text through the other functions. Test it with a pretend file system.

No hint for this one. If you get stuck, look at `total_in` in chapter 8.

{solution}
{code word_counter @fn report_file}

{code word_counter @test "reads | main.blood, the test}
{/solution}

## Step 6: main

`main` has three endings. With no argument, it explains how to use the program and returns 2. If the file can't be read, it says so and returns 1. Otherwise it prints the report and returns 0.

An arm of a `catch` can be a block that returns from `main`. `std.sys.IoError` has two fields worth showing, `path` and `kind`.

{hint Hint 1}
The outline is `let text = try { report_file(args[0], 5)? } catch { ... }`, followed by one `write_out`. Which two errors can `report_file` give?
{/hint}
{hint Hint 2}
An arm looks like this: `std.sys.IoError { path, kind } => { ... }`. Print to the error output with `eprintln`, then `return 1`.
{/hint}
{solution}
{code word_counter @main}
{/solution}

Try it on a file of your own, then on a name that doesn't exist, then with no name:

{output on_missing}

{output on_nothing}

{solution The whole program}
{code word_counter}

The output at the top of the chapter comes from this program and [this small text](examples/harbour.txt).
{/solution}

## Read it once more

{quiz Follow one word}
How often is the text of a word copied on its way from the file to the report?

- Never. Everything is passed on as a view. || The map and the entries each own their words, and `split_whitespace` already gives owned text.
* Several times: when the text is split, when it is tidied, into the map and into an entry. || For a file you can read in an afternoon that is nothing to worry about. You know where each copy is made, and could remove some if it ever mattered.
- Once, when the file is read. || Reading the file gives one long text. Each word is cut out of it afterwards.
- Once for each function that takes it as a parameter. || Parameters borrow. Passing a word to `tidy` copies nothing.
{/quiz}

{quiz Change of plan}
Someone wants to count the words they paste into the terminal. Which functions have to change?

- All of them, because the text no longer comes from a file. || Four of the five never knew that there was a file.
- `count_words`, because terminal input arrives line by line. || Once you have the text, it is text. `count_words` handles any number of lines.
* None. You add a function that reads from the terminal, and `main` decides which one to call. || This is what the plan was for. Only the edge of the program knows where the text comes from.
- `report`, because it decides what is printed. || It decides how a result looks, which stays the same.
{/quiz}

## Where to go from here

Change the program into something you would use. A few directions, each of which needs only what you already know:

- Take the number of words to show as a second argument. What should happen when it isn't a number?
- Leave out common words such as `the` and `a`. Where should that list come from, and who should own it?
- Print each word's share of the total. Watch out for an empty file.

After that, go to the source. The [Blood repository](https://github.com/anomalyco/blood) has [guides](https://github.com/anomalyco/blood/blob/v0.0.26/docs/guide/README.md), [examples](https://github.com/anomalyco/blood/tree/v0.0.26/examples) and the standard library itself, which is written in Blood. `blood guide ownership` states the rules of chapters 2 to 6 in one page, and you should now be able to read it. Concurrency, generics and building for the web are covered there and not in this course.

Blood is made by a small project at an early stage. If this course was useful to you, [their repository](https://github.com/anomalyco/blood) is the place to follow the language, report a problem or leave a star.

A second program, [splitting a bill](../../practice/bill/), adds rules for arguments and tests that make up their own input. [Review C](../../reviews/c/) covers the whole course. Give it a few days.
