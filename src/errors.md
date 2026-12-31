---
title: Compiler errors in Blood
search: Blood compiler errors explained: causes and fixes for each error code
description: A list of Blood compiler error codes such as use_after_move, live_view and type_mismatch, each with a tested example, its cause and its fix.
lede: Find the word after `rejected` in your message. Each page has a small program that causes the error, says why Blood refuses it, and shows how to fix it.
published: 2026-12-31
updated: 2026-12-31
---
A message starts like this one, where the code is `use_after_move`:

{output sample}

Below it are the file, the line and the column. The numbers after `expr` are for people who work on the compiler.

{errors The codes}
{/errors}

These are the errors that readers of this course are most likely to meet, not all that Blood has. `blood guide traps` and `blood guide effects` list others.

## How to read any of them

1. **Find the place.** `main.blood:10:35` is line 10, character 35.
2. **Look for a second place.** For ownership errors, the message also shows where the value was borrowed or moved. The decision was usually made there.
3. **Decide what you wanted to happen.** The hint is one possible change, not always the right one. A `.clone()` can satisfy the compiler and lose the change you meant to make.
4. **Change one thing and run `blood check` again.**

[Chapter 6](../chapters/06-fixing/) teaches this for ownership errors, with exercises.
