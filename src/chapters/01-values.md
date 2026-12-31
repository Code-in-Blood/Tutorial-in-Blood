---
title: Values and tests
search: Blood numbers, text, lists and tests
description: Number types and their limits, text, lists and writing tests in Blood, for programmers who know Python.
lede: A Python integer grows until memory runs out. A Blood integer has a fixed size, and you choose it.
published: 2026-12-28
updated: 2026-12-31
summary: Blood numbers have a fixed size: `u64` is a whole number from 0 up, `i64` can be negative, and `f64` has a fraction. A calculation that does not fit its type stops the program with a trap, but a conversion such as `.to_u8()` silently keeps only the part that fits. Text is joined with `"$a$b"` and not with `+`, `len` and slices count bytes, and a list is a `Vec`.
---
Answer these from memory before you read on. They are from the setup chapter.

{recall}
You changed a function and `blood run` still works. What has that told you about your tests? || Nothing. `blood run` does not run them. Only `blood test` does.
Which command looks at functions that nothing calls? || `blood check`. `blood run` skips them.
Where in a function is its result? || It is the last value in the function.
{/recall}

Work in the `hello` project you already have. Each program in this course is a complete `main.blood`, so you can replace the whole file with it.

## Every value has a type

{code types}

{output types}

`u64` is a whole number that is never negative, and it takes up 64 bits. Use it for counting things. `i64` is the same size but can go below zero. `f64` is a number with a fraction, the same kind as a Python `float`. `str` is text, and `bool` is `true` or `false`.

Inside text, `$title` puts in a value. For anything longer than a name, use braces: `${price + 0.5}`.

In Python you would leave the types out. Blood can often work a type out too, but a bare number does not say how big it should be:

{code no_type}

{output no_type}

The first word after `rejected` is a code for the kind of mistake. Search for `untyped_literal` and you will find it in Blood's own guide. The numbered `expr` at the end is for the people who work on the compiler, so you can skip it.

`let pages: u64 = 320` settles the question. Once one side has a type, the other side follows: in `pages + 1`, the `1` becomes a `u64` too.

## Numbers with edges

Somebody marks one page too many as read.

{code below_zero}

{quiz Predict}
`pages` is 320 and `read` is 321, both `u64`. What happens?

- It prints `-1 pages left`. || Python would. A `u64` has no way to hold -1.
- It prints `0 pages left`, because a `u64` can't go lower. || Stopping at zero would hide the mistake. Blood does not guess that you wanted that.
- `blood check` refuses it, because the answer is negative. || The check looks at types, and both sides are `u64`. It does not work out the values.
* It builds and starts, then stops at the subtraction. || The types are fine, so the check passes. The subtraction has no `u64` answer, so the program stops there instead of carrying on with a wrong number.
{/quiz}

{output below_zero | See what it does}

Blood calls this a **trap**. The program ends at once, and nothing after that line runs. Your terminal also shows a list headed `backtrace`, which this course leaves out because its numbers change on every run.

The same thing happens at the top end. A `u8` holds 0 to 255, so adding 1 to 255 in a `u8` traps as well. With `u64` the top is about 18 quintillion, so in everyday code it is the bottom edge that catches you: any subtraction of two `u64` values can trap.

Numbers of different types don't mix:

{code mixed}

{output mixed}

The message proposes `.to_u8()`, because it reads the line from left to right and takes the first type as the one you wanted. Following that advice would be a mistake. See what `to_u8` does to 320:

{code shrink}

{output shrink}

320 does not fit in a `u8`, and a conversion does not trap. It keeps the part that fits, which is 320 - 256. So convert towards the larger type, `copies.to_u64() * pages`, and read a compiler's suggestion as one possible change, not as the answer.

{quiz Explain it}
`copies` is a `u8` and `pages` is a `u64`. Why is `copies.to_u64() * pages` the better fix?

- `u64` arithmetic is faster than `u8` arithmetic. || Speed is not the problem here. The answer would be wrong.
* Every `u8` value fits in a `u64`, so nothing can be lost. || Going the other way, any `pages` above 255 would silently turn into a different number.
- `.to_u8()` would trap on 320. || Arithmetic traps, but conversions don't. `.to_u8()` quietly gives 64, which is worse than a trap.
- The result of a multiplication must always be `u64`. || Two `u8` values multiply to a `u8`. The two sides only have to agree.
{/quiz}

## Text

`+` does not join text. Build it with `$`, or add to the end with `push`:

{code text}

{output text}

`push` changed `label` itself. In Python a string never changes, and `s += "!"` makes a new one. In Blood, text can grow in place the way a Python list does, and that will matter from the next chapter on.

{predict cafe | Predict the output}
`len` counts something other than letters here, and `word[0..3]` means "from position 0 up to, not including, 3".

{code cafe}

- 4 caf || The slice is right. The length is 5, because `len` counts bytes, and `é` takes two bytes.
- 5 café || The length is right. The slice stops before position 3, so it takes three bytes: `caf`.
- 4 café || Both parts differ. `len` counts bytes, and `é` takes two of them. The slice stops before position 3.
{/predict}

Text is stored as UTF-8, in which plain English letters take one byte and most others take two to four. `len` and slices both count bytes. Cutting through the middle of a character, as `word[0..4]` would here, is a trap with the code `utf8_boundary`.

## Lists and loops

A list is a `Vec`, short for vector, and it says what it holds. A `Vec<u64>` holds `u64` values and nothing else.

{code list}

{predict list | Trace it}
Write down `total` after each time round the loop, then the line it prints.

- 626 of 3 || That adds all three. The `if` skips 96.
- 530 of 2 || The total is right. `pages.len()` is the length of the whole list, not the number of values that were added.
{/predict}

`let total` can be changed later, as in Python. There is no `elif`; write `else if`. For `and`, `or` and `not`, write `&&`, `||` and `!`. A condition must be a `bool`, so `if pages.len()` is refused and you write `if pages.len() > 0`. `if` also gives a value: `let size = if p > 100 { "long" } else { "short" }`.

`pages[3]` asks for a fourth item. Blood cannot generally know the length before running, so this is a trap and not a refusal:

{output past_end}

Python's `pages[-1]` has no counterpart. The last item is `pages[pages.len() - 1]`, and on an empty list that subtraction traps.

## Write a test before you trust it

Here is a function that turns minutes into hours and minutes, with a test. Follow how the test was chosen, because you will do the next one yourself.

**Say what the function promises.** `clock(150)` gives `"2:30"`: hours, a colon, and minutes in two digits.

**Pick an ordinary case.** 150 has an exact answer you can work out by hand.

**Pick a case near an edge.** The promise says two digits, so choose minutes that need only one. 125 is two hours and five minutes.

{code clock_bug}

`minutes / 60` between two whole numbers gives a whole number, like `//` in Python, and `%` is the remainder.

**Run it.**

{output clock_bug}

The ordinary case passed. The edge found the mistake: `125 % 60` is 5, and 5 prints as one digit. The left side is what `clock` gave and the right side is what you asked for, as in chapter 0. The mended version decides what to put before a small number, and its tests also cover the smallest input and the step from 59 to 60:

{code clock @fn clock..test "under}

If a test has the same name as a function in the file, Blood refuses it with `duplicate_definition`, so describe the behaviour: `"under an hour"`, not `"clock"`.

{try Change it: pages left}
Write `pages_left(pages: u64, read: u64) -> u64`. It gives the number of pages still to read, and 0 when `read` is larger than `pages`. Test the ordinary case and both sides of the edge.

{hint Hint 1}
Run the subtraction only when it is safe. What do you need to compare first?
{/hint}
{hint Hint 2}
`if` gives a value, so the body can be a single `if read > pages { ... } else { ... }`. The edge lies between `read == pages` and `read == pages + 1`.
{/hint}
{solution}
{code pages_left}

Computing `pages - read` first and checking the result afterwards does not work. By then the program has already stopped.
{/solution}
{/try}

{try Write it: the longest word}
Write `longest_len(words: Vec<str>) -> u64`, which gives the length of the longest word in a list and 0 for an empty list. You can write a list straight into the test: `longest_len(["to", "the"])`.

{hint}
Keep the best length so far in a variable that starts at 0, and compare each word with it.
{/hint}
{solution}
{code longest_len}
{/solution}
{/try}

You will need `longest_len` again. In [chapter 5](../05-views/) it gives back the word itself, which turns out to be a more interesting problem.
