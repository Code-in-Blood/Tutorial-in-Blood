---
title: When things fail
search: Error handling in Blood: fails, ? and catch
description: Failures in Blood, with fails, the question mark, the double question mark and catch, compared with Python exceptions.
lede: A Python exception can come out of any line. In Blood, a function that can fail says so in its signature, and the caller has to answer.
published: 2026-12-28
updated: 2026-12-31
summary: A Blood function lists its possible failures after `fails`, and the caller must answer them. `??` replaces a failure with a value, `?` passes it on, and `try` with `catch` handles each kind. A failure is something a correct program expects, such as a missing file. A trap means the program has a mistake, and can't be caught.
---
{recall From memory, before you open the answers}
What are the four questions for an ownership error? || Who owns it, who is borrowing it, where is the last use, and what did you want to happen?
A refused program might have been harmless. Name one that was. || Swapping two elements through two `mut` arguments, or changing one element while viewing another.
`position` returns `Option<u64>`. What does `position(...) ?? 0` give? || The number inside `.Some`, or 0 for `.None`.
When may a function return a `view str`? || When the text it looks at belongs to the caller and not to the function.
{/recall}

You have been copying `fails { std.sys.IoError }` and the `?` after `write_out` since chapter 0. This chapter explains them.

## A call that can fail

`std.num.parse_u64` turns text into a number. Not every text is a number, and some numbers are too large for a `u64`. In Python, `int("forty")` raises an exception, and nothing where you call `int` reminds you of that. Here is the same carelessness in Blood:

{code ignored}

{output ignored}

The text is `"42"` and would convert without trouble. As with `Option`, the check goes by the signature. `parse_u64` lists two failures, `std.Malformed` for text that isn't a number and `std.Overflow` for a number that is too large, and `main` has said nothing about either.

You can answer a failure in three ways: replace it with a value, pass it on, or look at what went wrong.

## Replace it, or pass it on

{code passed_on}

{output passed_on}

`??` you know from `Option`. It works the same way here: if the call on its left fails, use the value on its right.

The `?` in `sum_of` passes a failure on. If `parse_u64` fails, `sum_of` stops there and fails with the same error, and its caller has to answer in turn. For that to be allowed, `sum_of` lists both errors after `fails`. So you can read in a signature what may come out of a function, and `?` marks each place where it may leave early.

{predict order | Trace it}
`check` writes down each number it sees and fails on 2. What does `main` print?

{code order}

- 7 [1, 2, 3] || The `?` after `check(2, ...)` leaves `all_three` at once. The third call never happens.
- 7 [1] || `check` pushes the number before it tests it, so 2 is written down before the failure.
- 7 [] || A failure does not undo anything. What was pushed before it stays.
- 40 [1, 2, 3] || When one step fails there is no total. `all_three` gives no value at all, and `??` supplies the 7.
{/predict}

The list keeps what was pushed before the failure. If a function has changed something and then fails, the change remains, which matters when you decide what to do first.

If a failure is passed on all the way out of `main`, the program ends with it:

{code uncaught}

{output uncaught}

This is what `main` in chapter 0 had been saying all along: writing to the terminal can fail, and if it does, end the program.

## Failures of your own

Suppose each line of a file holds a name and a score, such as `Ada 42`. Two things can be wrong with a line, so the error is an enum:

{code parse @enum BadLine..fn parse_score}

`fail .NoSpace` ends the function with that error. The type comes from the `fails` list, so a leading dot is enough.

`line.find(" ")` fails with `std.NotFound` when there is no space. That error would mean little to a caller who has never seen the inside of `parse_score`, so `catch` turns it into one that says something about the line. Inside the braces are arms, like those of a `match`. `_` stands for either of the two errors from `parse_u64`, since the difference doesn't matter here.

`.trim()` gives a new text without the spaces at either end. The struct at the end owns its name. `line` is only borrowed, so a clone is needed, as in chapter 5.

{quiz Why this way?}
`parse_score` could have ended with `let points = std.num.parse_u64(text) ?? 0`, without the second error. What would be lost?

- Nothing. A score that can't be read counts as 0. || Sometimes that is the right rule. Here nobody could tell a player with 0 points from a typing mistake.
* The caller could no longer tell a real 0 from a line that is wrong. || `??` throws the reason away. Use it when the replacement really is a correct answer, and not only to satisfy the compiler.
- The function would stop with a trap for bad text. || `??` handles the failure, so nothing stops. That is the trouble: the mistake makes no noise.
- `points` would then have the type `Option<u64>`. || `??` always gives the plain value, here a `u64`.
{/quiz}

The same mistake can sit in a program for a long time:

{predict quiet_default | Predict the output}
Read the list closely. The second entry was typed by hand.

{code quiet_default}

- 52 || The second text is `1O`, with a capital letter O. It isn't a number, so `?? 0` counts it as nothing.
- 50 || The last entry counts too, and the second one does not: it is `1O` with a letter O.
{/predict}

## Looking at what went wrong

`try` runs a block, and `catch` has an arm for each way it can fail:

{code explain @fn explain}

{output explain}

In `catch`, write the name of the type as well, `BadLine.NoSpace`, because a block can fail with errors of several types.

Leave one out and you are told, just as with `match`:

{code arm_missing @fn number}

{output arm_missing}

The message offers `_ => ?`, which passes on everything you haven't named. That is often better than `_ => 0`, which would also catch failures that somebody adds later.

{quiz Explain it}
`number` handles `std.Malformed`. Why isn't that enough?

- `catch` must always end with `_`. || It may name every error instead. `explain` has no `_`.
- `"42"` could be read as text or as a number. || The type of the argument is `str` and there is no doubt about it.
* `parse_u64` can also fail with `std.Overflow`, and `number` promises to handle everything, since it has no `fails`. || Adding `fails { std.Overflow }` and `_ => ?` would do too. Then the promise is a different one.
- The arms of a `catch` must stand in the same order as in the signature. || Their order only matters when an earlier arm covers a later one.
{/quiz}

## A failure is not a trap

In chapter 1, `pages - read` stopped the program. You can't catch that. A trap means that the program itself has a mistake, such as a position beyond the end of a list. A failure is something a correct program has to expect: a missing file, a typing mistake, a full disk.

| Question | Trap | Failure |
| --- | --- | --- |
| Example | `pages[3]` in a list of three | `pages.get(3)` |
| In the signature | No | Yes, after `fails` |
| What the caller can do | Nothing; the program stops | `??`, `?` or `catch` |

The two examples ask for the same element. Use `pages[i]` where the position must be right, as in a loop up to `len()`, and `pages.get(i)` where it comes from outside, because it fails with `std.NotFound` instead.

## Testing failures

A `?` in a test needs no `fails` list. If the call fails, so does the test. To check that something does fail, put `try` in front of the call. That gives a value you can ask `is_err()`:

{code testing}

{try Write it: hours and minutes}
In chapter 1 you turned 125 into `"2:05"`. Write the way back: `parse_minutes(text: str) -> u64`. It fails when there is no colon, when either part is not a number, and when there are more than 59 minutes. The caller should be able to tell the three apart.

Write a test for one good time first, then the function, then a test for each failure.

{hint Hint 1}
Start with the error type: an enum with three variants. None of them needs to carry data.
{/hint}
{hint Hint 2}
`parse_score` has the steps you need: `find` with a `catch`, two slices, and `parse_u64` with a `catch`. The slices are `text[0..colon]` and `text[colon + 1..text.len()]`.
{/hint}
{hint Hint 3}
To test which failure you got, write a small function that turns each one into a text, like `explain`.
{/hint}
{solution}
{code minutes}

`"2:"` deserves its own assertion. The part after the colon is empty, and empty text is not a number.
{/solution}
{/try}
