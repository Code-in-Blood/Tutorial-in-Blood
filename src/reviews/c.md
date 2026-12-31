---
title: The whole course
search: Blood exercises: the whole course
description: Mixed practice on everything in the Blood course, with failures, services, ownership and tests in one larger exercise.
lede: The last review. The final exercise is about as large as the word counter, and comes without a plan.
published: 2026-12-28
updated: 2026-12-31
---
{recall From memory, before you open the answers}
What does each part of this signature tell you? `fn save(path: str, mut log: Vec<str>) needs { std.sys.Fs } fails { std.sys.IoError }` || It reads `path`, may change `log`, uses the file system, can fail with an input or output error, and gives nothing back.
What is the difference between a trap and a failure? || A trap is a mistake in the program and stops it. A failure is something to expect. It stands in the signature and the caller answers it.
Which of these can return a view of its argument: a function that borrows it, or a function that takes it by `move`? || The one that borrows it. After a `move` the function is the owner, and what it owns ends with it unless it is returned whole.
Why should a calculation have no `needs`? || Its result then depends only on its arguments, and you can test it without providing anything.
{/recall}

## Two bills

{predict trace | Trace it}
`seen` is shared by both calls. `price` doesn't know `wax`.

{code trace}

- 10 0 [ink, paper] || The second call starts with `paper`, which has a price. It is written down before `wax` fails.
- 10 10 [ink, paper, paper, ink] || `?` leaves `bill` at `wax`. `ink` is never reached, and the sum so far is lost.
- 10 6 [ink, paper, paper] || When `bill` fails it gives no value at all, not even a partial sum. `??` puts in 0.
{/predict}

## A setting

{quiz Two problems}
{code settings @fn setting}

{output settings}

`starts_with` does what it does in Python. The refusal is about `needs`. A reviewer finds a second problem that the compiler doesn't mention. Which one?

- `line` is a view, so it must not be used inside `if`. || Using a view is what it is for. The clone is there because the result has to outlast the function.
* `?? ""` turns an unreadable file into "setting not found". || Someone whose file is missing would be sent looking for a missing line. Passing the file error on tells them what is wrong.
- `fail std.NotFound {}` should be a trap. || A setting that isn't there is something to expect, not a mistake in the program.
- `name` should be taken by `move`, because it is used in the loop. || It is only read, as often as you like.
{/quiz}

{try Repair it}
Repair `setting` so that both problems are gone and the part that searches can be tested without a file.

{hint}
Split it in two, as in chapter 8. Which of the two keeps `needs`, and which failures does each one have?
{/hint}
{solution}
{code settings_fixed}
{/solution}
{/try}

## Choose the signature

{quiz Which one?}
A function gets a list of names and adds a greeting to a log for each of them. It writes nothing to the terminal. Which signature is the most honest?

- `fn greet_all(move names: Vec<str>, move log: Vec<str>)` || The caller would lose both, and could never read the log.
- `fn greet_all(mut names: Vec<str>, mut log: Vec<str>)` || The names are only read. `mut` would make every caller expect a change to them.
* `fn greet_all(names: Vec<str>, mut log: Vec<str>)` || It reads one list and changes the other. The greetings are new text, so nothing has to be taken from the caller.
- `fn greet_all(names: Vec<str>, mut log: Vec<str>) needs { std.sys.Stdio }` || It would ask for a terminal it doesn't use.
{/quiz}

{try Write it: a ledger}
A file has one expense per line, an item and a cost, with a colon between them:

```
ink: 4
paper: 6

ink: 3
```

Write the part of a program that reads such a file and gives the total for each item. Blank lines are allowed. A line without a colon, or with a cost that is not a number, makes the whole thing fail, and the caller can find out which of the two it was and what the bad text was.

Make a plan like the one in chapter 9: which functions, and what each takes, gives, needs and fails with. Then write tests, and then the bodies.

{hint Hint 1}
Three functions are enough: one for a line, one for a text, one for a file.
{/hint}
{hint Hint 2}
The function for a line is close to `parse_score`. The function for the text adds numbers up in a map, as `tally` did.
{/hint}
{hint Hint 3}
The one for the file fails with three types of error: the two from `read_text` and your own.
{/hint}
{solution}
{code ledger}

If your version differs, compare the signatures before the bodies. They show most of what matters.
{/solution}
{/try}

That is the end of the course. To go further, see the last section of [chapter 9](../../chapters/09-word-counter/#where-to-go-from-here).
