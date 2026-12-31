---
title: Traps: errors while the program runs
search: Blood trap: integer_overflow, bounds_check and other runtime errors
description: What a blood trap is, and how to fix integer_overflow, bounds_check, division_by_zero, utf8_boundary and requires_violation.
lede: A trap stops the program at once, because going on would mean using a wrong value. You can't catch a trap. Fix the cause, or check the value first.
published: 2026-12-31
updated: 2026-12-31
---
The message gives the code, the function and the line. Your terminal also shows a list headed `backtrace`, which is left out here because its numbers change on every run.

## integer_overflow

The result of a calculation does not fit its number type. The usual cause is a subtraction that would go below zero in a `u64`:

{code overflow}

{output overflow}

Compare before you subtract:

{code overflow_fixed}

{output overflow_fixed}

If the number may be negative, use `i64` instead. Conversions such as `.to_u8()` don't trap. They silently keep the part that fits.

## bounds_check

The program asked for a position that the list doesn't have. A list of two has the positions 0 and 1:

{code bounds}

{output bounds}

Use `get` for a position that may not exist. It fails instead of trapping, so you can answer it:

{code bounds_fixed}

{output bounds_fixed}

Python's `names[-1]` has no counterpart. The last item is `names[names.len() - 1]`, which traps with `integer_overflow` if the list is empty.

## division_by_zero

{code division @fn average}

{output division}

Decide what the answer should be when there is nothing to divide by, and check for it before the division.

## utf8_boundary

Slices count bytes, and a letter such as `é` takes two. This one cuts it in half:

{code utf8}

{output utf8}

Slice at a position you got from `find`, or go through the letters with `chars()`.

## requires_violation

A function has a rule about its arguments, and a call broke it:

{code requires}

{output requires}

`blood blame` names the caller, because that is where the mistake is. Check the value before the call. If the compiler can see the bad value in advance, it refuses the program with [`contract_violation_static`](../contract_violation_static/) instead.

[Chapter 1](../../chapters/01-values/) introduces traps, and [chapter 7](../../chapters/07-failures/) explains how they differ from failures.
