---
title: `aliased_loop_source`
search: Blood error aliased_loop_source: cannot mutate a list while iterating over it
description: What the Blood compiler error aliased_loop_source means, and how to add to or remove from a list that you are looping over.
lede: You are changing a list inside a loop that is walking through it. Collect the changes in a second list and apply them after the loop, or use `retain` to remove elements.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

The loop borrows `words` until the last time round. A `push` can move the list to new memory, and the loop would go on reading the old place. Python allows this program, where a list that grows during its own loop may never finish.

## How to fix it

**To add elements,** collect them first and add them after the loop:

{code fixed}

{output fixed}

`for w in move extra` gives the new texts away one by one, so nothing has to be cloned.

**To remove elements,** use `retain`, which keeps those that pass a test:

{code removed}

{output removed}

**To change each value where it is,** write `for s in mut scores`. That moves nothing, so it is allowed.

[Chapter 2](../../chapters/02-lending/) shows what happens in memory, and [chapter 6](../../chapters/06-fixing/) has a longer example.
