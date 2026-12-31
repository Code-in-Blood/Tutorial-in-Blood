---
title: `live_view`
search: Blood error live_view: cannot mutate or move while a view borrows it
description: What the Blood compiler error live_view means, how to find where a borrow ends, and how to fix it by moving a line or cloning.
lede: You are changing a value while another variable is still looking inside it. Make the change before the view is created or after its last use, or clone the part you need.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

`let next = queue[0]` copies nothing. `next` is a **view** of the text inside the list. If the list is full, `push` moves its values to a larger piece of memory and gives the old piece back. `next` would then look at memory the list no longer has.

A borrow lasts from the line that creates the view to **the last line that uses it**. The change on line 6 falls between the two.

## How to fix it

**Move a line.** Here the view can be created after the push. This costs nothing, so try it first:

{code fixed}

{output fixed}

**Clone the part you need,** if you want the old value after the change. Here the first name is replaced and still printed:

{code cloned}

{output cloned}

## When it is less obvious

- **A function result can be a view.** If a function returns `view str`, the value you passed in stays borrowed while you use the result.
- **Changing another element is refused too.** The compiler does not follow which element a view belongs to, so the whole list counts as borrowed. The program may have been harmless, but it still has to be rewritten.
- **Another field of a struct is fine.** You can change `book.read` while a view of `book.title` is in use.
- **For a value of type `view str`,** `.clone()` copies only the view. Use `.to_owned()` to get text of your own.

[Chapter 5](../../chapters/05-views/) draws what happens in memory. [Chapter 6](../../chapters/06-fixing/) gives a method for errors like this one.
