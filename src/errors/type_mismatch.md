---
title: `type_mismatch`
search: Blood error type_mismatch: expected one type, found another
description: What the Blood compiler error type_mismatch means, with fixes for mixed number types, Option values and empty lists.
lede: A value has another type than the one this place needs. Blood never converts by itself, so convert the value, or correct the type you wrote.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Numbers of different sizes

`each` is a `u64` and `boxes` is a `u8`. Convert towards the larger type, because every `u8` fits in a `u64`:

{code fixed}

{output fixed}

Check the direction before you follow the message. If the smaller type stands on the left, it suggests converting to that one. A conversion never stops the program: 320 turned into a `u8` silently becomes 64.

## An `Option` used as a plain value

A function that may find nothing returns an `Option`, and that is not a number yet:

{code optional}

{output optional}

Say what should happen when there is nothing. `??` supplies a value for that case, and `match` handles both:

{code optional_fixed}

{output optional_fixed}

## Other common causes

- **An empty list without a type.** `let names = []` is refused with "type variable is still open". Write `let names: Vec<str> = []`.
- **A number as a condition.** Python accepts `if names:`. In Blood, write `if names.len() > 0`.
- **A number where text is expected.** Put it into a text: `"$n"`.

[Chapter 1](../../chapters/01-values/) covers number types, and [chapter 3](../../chapters/03-shapes/) covers `Option`.
