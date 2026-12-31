---
title: `unbound_name`
search: Blood error unbound_name: is not bound
description: What the Blood compiler error unbound_name means: a misspelled name, a Python name that Blood lacks, or a variable from an inner block.
lede: Nothing has this name here. Check the spelling, and check that the variable was created in this block or one around it.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## A misspelling

The message often proposes the name you meant:

{code fixed}

{output fixed}

Blood reports this before the program runs, even in a function that nothing calls. Python would notice only when it reached the line.

## A variable from an inner block

A variable exists only inside the braces where it was created. In Python, `label` would still be there after the `if`:

{code block}

{output block}

Create it outside, and let the `if` give it a value:

{code block_fixed}

{output block_fixed}

## Python names that Blood doesn't have

- `print("hi")` is `std.sys.Stdio.write_out("hi\n")?`, in a function that has `needs { std.sys.Stdio }`.
- `None` is `.None`, and only for a value of an `Option` type.

[Chapter 0](../../chapters/00-setup/) walks through a first error of this kind. The page [Blood for Python programmers](../../python/) lists more pairs.
