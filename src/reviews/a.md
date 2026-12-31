---
title: Chapters 0 to 3
search: Blood exercises: values, borrowing, structs and enums
description: Mixed practice on tests, numbers, borrowing, structs, enums and Option in Blood.
lede: Five problems in no particular order. Part of the exercise is noticing which chapter each one needs.
published: 2026-12-28
updated: 2026-12-31
---
Come back to this page tomorrow, again a few days later, and once more after a week or so. What you half forget and then recall is what stays. Don't look things up until you have committed to an answer.

{recall}
Which command finds a type mistake in a function that nothing calls? || `blood check`.
What are the two ways to use the value in an `Option` without a `match`? || `if x is .Some(v) { ... }` and `x ?? fallback`.
What does a signature promise with `scores: Vec<u64>`, without `mut`? || That the function only reads the list, and changes nothing in it.
What has to be on a type before two of its values can be compared with `==`? || `@derive(Eq)`.
{/recall}

## A jar of coins

{predict trace | Trace it}
Keep track of `jar.coins` line by line. There are two borrows and one `Option`.

{code trace}

- 8 16 8 || `twice` was worked out before `add` ran. It is a number of its own and does not follow the jar.
- 5 10 5 || `add` borrows the jar with `mut`, so its change stays after the call.
- 8 10 0 || `last` is `.None`, so `??` uses the value on its right, `jar.coins`.
{/predict}

## A shop that can't sell

{quiz Diagnose a real error}
{code stock}

{output stock}

Which repair does what the author meant?

- `let copy = item.clone()` in `sell`, and then `copy.left -= 1` || It compiles. The ink in `main` stays at 2, because the sale happened to a copy.
- `fn sell(mut item: Item)` and nothing else || `main` would then be refused with `convention_mismatch`, because its call doesn't say `mut`.
* `fn sell(mut item: Item)` and `sell(mut ink)` || The function asks to change the item, and the caller agrees to it.
- `let mut ink = ...` in `main` || Blood has no `let mut`. A variable can always be changed by its owner. What counts is how it is lent.
{/quiz}

## An average

{quiz Find the edge}
This function passes its first test, and the second stops the run:

{code average}

{output average}

What is the best conclusion?

- The test is wrong. An empty list has no average. || That may be so, but then the function needs a way to say it. At the moment it stops the program.
- `sum` should be an `f64`, so that dividing by zero is allowed. || That would trade a stop for a meaningless number.
* The function has to decide what an empty list means, for example by returning an `Option<u64>`. || The test found a question the function had not answered. With `.None`, the caller has to answer it too.
- `blood check` should have found this. || The check doesn't know how long a list will be. That is why the edge needs a test.
{/quiz}

## One variant more

{quiz Think ahead}
An enum `Light` has the variants `Red`, `Amber` and `Green`. Two functions use it. `go` has a `match` with three named arms, and `name` has a `match` with two named arms and a `_`. You add the variant `Flashing`. What does the compiler say?

- It refuses both functions. || `name` has `_`, which already covers `Flashing`.
* It refuses `go` only. || That is the reminder you get for naming every variant. You have to remember to look at `name` yourself.
- It refuses `name` only, because `_` is now ambiguous. || `_` takes whatever is left, however much that is.
- It accepts both, and `go` traps when it meets `Flashing`. || A `match` with a missing variant never gets as far as running.
{/quiz}

{try Write it: the shop again}
Improve the shop. `sell` should lower the stock by one and say how many are left, or say that the item is sold out and leave the stock at 0. Return an enum for this and not a number. Then write `sold_out(items: Vec<Item>) -> u64`, which counts the items with nothing left.

Start with the tests. There is an edge in `sell`, and going past it would trap.

{hint Hint 1}
The enum needs two variants. Only one of them has something to tell.
{/hint}
{hint Hint 2}
Check for zero before you subtract. `return .SoldOut` leaves the function early.
{/hint}
{hint Hint 3}
A test compares the result with `==` and prints it if it is wrong. What does the enum need for that?
{/hint}
{solution}
{code stock_solution}
{/solution}
{/try}
