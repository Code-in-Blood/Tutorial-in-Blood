---
title: `use_after_move`
search: Blood error use_after_move: use of moved value
description: What the Blood compiler error use_after_move means, why a moved value cannot be used again, and how to choose between borrowing, cloning and reordering.
lede: The value was given away earlier, so this variable no longer has it. Let the function borrow it instead, use it before you give it away, or give away a clone.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

Every value has one owner. `send` takes `letter` by `move`, so after the call the text belongs to `send`, and its memory may already have been given back. Reading `letter` then could read memory that is no longer yours.

The message shows two places: the line that uses the value, and further down the line where it moved. Look at the second one first, because that is where the decision was made.

## How to fix it

**If the function only reads the value, let it borrow.** `send` just measures the letter, so it had no reason to take it. Remove `move` from the signature and from the call:

{code fixed}

{output fixed}

**If the function keeps the value and you still need yours, give it a clone.** This makes a second, independent text:

{code cloned}

{output cloned}

**If you don't need the value afterwards,** do your last reading before the move.

## When it is less obvious

- **There may be no `move` at the call.** Blood 0.0.26 also accepts `send(letter)` when the signature says `move letter`, and the value is just as gone. Check the signature of each function the value was passed to.
- **A `move` inside a loop** is refused because the second time round there is nothing left to give. Clone inside the loop, or move after it.
- **A `move` in one branch of an `if`** counts for the code after it, because the compiler can't tell which branch will run.
- **`let b = a`** is a move if `b` is changed later. Write `a.clone()` for two separate values.

[Chapter 4](../../chapters/04-giving/) explains owners and moves from the beginning.
