---
title: `convention_mismatch`
search: Blood error convention_mismatch: missing mut or move
description: What the Blood compiler error convention_mismatch means, and when to write mut, move or clone for an argument.
lede: The function wants to change or keep the argument, and the call only lends it to be read. Write `mut` if it changes the value. If it keeps the value, give it away with `move` or pass a clone.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## If the message says "by `mut`"

The function changes the caller's variable, and Blood wants that to be visible where it is called. Write `mut` before the argument:

{code fixed}

{output fixed}

## If the message says "by `move`"

The function keeps the value, so it has to own it. This happens most often with `push` and `insert`:

{code keep}

{output keep}

`remember` was only lent `note`, so it can't give it to the list. Ask for ownership in the signature:

{code keep_fixed}

{output keep_fixed}

Or leave the signature alone and push `note.clone()`, if the caller should keep its text.

## Pieces from `split_views`

A `Vec<str>` owns its texts, so pushing a `view str` is refused with this code as well. Use `.to_owned()` there. The message suggests `.clone()`, but on a `view str` that copies only the view.

[Chapter 2](../../chapters/02-lending/) explains `mut`, and [chapter 4](../../chapters/04-giving/) explains `move`.
