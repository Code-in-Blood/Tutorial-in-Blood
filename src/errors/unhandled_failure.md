---
title: `unhandled_failure`
search: Blood error unhandled_failure: a call can fail
description: What the Blood compiler error unhandled_failure means, and how to answer a failure with ??, ? or catch.
lede: The call can fail, and your code doesn't say what should happen then. Use `??` for a replacement value, `?` to pass the failure on, or `catch` to handle it.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

`parse_u64` lists two failures in its signature. The text here is fine, but the check goes by the signature, not by the value. In Python nothing at the call would remind you that `int("forty")` raises an exception.

## How to fix it

**Replace the failure with a value,** if the replacement is a correct answer:

{code fixed}

{output fixed}

Be careful with `?? 0`. It also turns a typing mistake into a believable number.

**Pass it on with `?`.** The function stops there and fails with the same error, so its signature must list it after `fails`. The caller can then use `catch` to decide what each failure means:

{code passed}

{output passed}

The text there is `4l`, with a letter at the end.

In a test, `?` needs no `fails`. If the call fails, the test fails.

[Chapter 7](../../chapters/07-failures/) covers all three answers.
