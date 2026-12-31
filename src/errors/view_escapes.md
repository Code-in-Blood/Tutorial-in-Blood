---
title: `view_escapes`
search: Blood error view_escapes: borrowed view outlives its value
description: What the Blood compiler error view_escapes means, why a function cannot return a view of its own local value, and how to return an owned value instead.
lede: A function is returning a view of something it created itself, and that value is gone once the function ends. Return the value, not a view of it.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

`loud` is created inside `shout` and belongs to it. When `shout` returns, `loud` is finished and its memory is given back. The caller would receive a view of text that no longer exists. No order of lines can repair that.

## How to fix it

**Return an owned value.** Change the result type from `view str` to `str`, and return the text itself:

{code fixed}

{output fixed}

To return only part of a local text, copy that part: `loud[0..1].clone()`, again with the result type `str`.

**A view is fine when the caller owns the value.** `word` belongs to `main` here, and is still there after the call:

{code borrowed}

{output borrowed}

## How to tell the two apart

Ask who owns the text once the function has returned. If it is the caller, you can return a view. If it was the function, you can't.

[Chapter 5](../../chapters/05-views/) has a drawing of this case.
