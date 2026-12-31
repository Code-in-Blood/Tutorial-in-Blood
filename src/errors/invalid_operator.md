---
title: `invalid_operator`
search: Blood error invalid_operator: no + for str
description: What the Blood compiler error invalid_operator means, and how to join text in Blood without the plus sign.
lede: The operator does not exist for this type. The usual case is `+` between two texts: write `"$a$b"` or use `push` instead.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

In Blood, `+` adds numbers. It does not join text, as it does in Python.

## How to fix it

Put the value into the text with `$`, or add to the end of a text with `push`:

{code fixed}

{output fixed}

For anything longer than a name, use braces: `"${price + 1}"`. To join a list of texts, use `std.text.join(lines, "\n")`.

[Chapter 1](../../chapters/01-values/) has more on text.
