---
title: `contract_violation_static`
search: Blood error contract_violation_static: breaks a requires or where rule
description: What the Blood compiler error contract_violation_static means, and how requires and where rules limit values in Blood.
lede: A value in your code always breaks a rule that a function or type has set. Pass a value that meets the rule, or correct the rule.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

`share` says `requires people > 0`, and the call passes 0. The compiler can see both numbers, so it reports the mistake before the program runs.

## How to fix it

Pass a value that meets the rule:

{code fixed}

{output fixed}

If the rule itself is wrong, change it where the function is defined.

## A type with a limit

A type can carry a rule as well, after `where`:

{code limited}

{output limited}

## When the value isn't known yet

If the number comes from a file or a calculation, the compiler can't check it. The rule is then checked while the program runs, and a bad value stops it with the trap [`requires_violation`](../traps/#requires-violation).

The practice page [Splitting a bill](../../practice/bill/) uses `requires` in a complete program.
