---
title: `aliased_call_arguments`
search: Blood error aliased_call_arguments: two arguments reach the same value
description: What the Blood compiler error aliased_call_arguments means, why one value cannot be passed twice when one side may change it, and how to fix it.
lede: One call uses the same value twice, and at least one of the two may change it. Clone one side first, or use an operation that does the whole job in one call, such as `swap`.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

Inside `append`, `target` and `extra` would be the same list. A `push` through `target` can move the list to new memory while the loop is still reading `extra`. The rule is that a value can have many readers or one writer, but not both at once.

## How to fix it

**Clone the side that is only read,** before the call:

{code fixed}

{output fixed}

## Two elements of one list

This is refused with the same code, although it would work:

{code elements}

{output elements}

The compiler sees two `mut` borrows of `days` and does not compare the positions. A clone would be the wrong fix, because the change would go to the copy and be lost. Lists have an operation for it:

{code swapped}

{output swapped}

[Chapter 2](../../chapters/02-lending/) explains the rule, and [chapter 6](../../chapters/06-fixing/) how to tell an unsafe program from one that is merely refused.
