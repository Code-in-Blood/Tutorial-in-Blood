---
title: `non_exhaustive_match`
search: Blood error non_exhaustive_match: a case is not handled
description: What the Blood compiler error non_exhaustive_match means in a match or a catch, and when to use a catch-all arm.
lede: A `match` or `catch` leaves out a possible case, which the message names. Add an arm for it, or an arm `_` for everything else.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

`light` can be `.Amber`, and the program doesn't say what to do then. The check pays off later: when you add a variant to an enum, the compiler takes you to every `match` that has to think about it.

## How to fix it

**Add the missing arm:**

{code fixed}

{output fixed}

**Or use `_` for all the rest:**

{code rest}

{output rest}

`_` is shorter, but it also accepts variants that somebody adds later, without telling you. Name the cases unless the rest really should all be treated alike.

## In a `catch`

A `catch` must cover every way in which the block can fail. `_ => ?` passes on the failures you haven't named. That is often better than a made-up value.

[Chapter 3](../../chapters/03-shapes/) covers `match`, and [chapter 7](../../chapters/07-failures/) covers `catch`.
