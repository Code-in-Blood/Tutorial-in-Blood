---
title: `untyped_literal`
search: Blood error untyped_literal: a number without a type
description: What the Blood compiler error untyped_literal means, and how to give a number a type in Blood.
lede: Blood can't tell which kind of number you mean. Write the type after the name, as in `let count: u64 = 0`, or after the number, as in `0u64`.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

Python has one kind of whole number. Blood has several, with different sizes and limits, such as `u8`, `u64` and `i64`. Nothing in this program says which one `count` is.

## How to fix it

Both forms work:

{code fixed}

{output fixed}

Use `u64` to count things, `i64` if the number can go below zero, and `f64` for fractions.

You need this less often than it may seem. Once one side of a calculation has a type, the other side follows: in `count + 1`, the `1` becomes a `u64` too.

## An empty list

`let names = []` has the same problem, but Blood 0.0.26 reports it as `type_mismatch`:

{output empty}

The fix is the same:

{code empty_fixed}

[Chapter 1](../../chapters/01-values/) explains the number types and their limits.
