---
title: `cannot_mutate_immutable_borrow`
search: Blood error cannot_mutate_immutable_borrow: changing a parameter that is only read
description: What the Blood compiler error cannot_mutate_immutable_borrow means, and how to let a function change its argument with mut.
lede: A function changes a parameter that its signature says it only reads. Add `mut` in front of the parameter, and in front of the argument at every call.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

`guests: Vec<str>` without `mut` is a promise that the function only reads the list. `push` changes it. In Python every function you pass a list to can change it. In Blood the signature has to say so, which lets a caller see it without reading the body.

## How to fix it

**Write `mut` in both places,** in the signature and at the call:

{code fixed}

{output fixed}

If the function passes the value on to another one that changes it, both signatures need `mut`.

## The fix to avoid

The message also offers `.clone()`. If you wanted the caller's list to change, that is wrong. This program compiles, and the new guest is lost:

{code lost}

{output lost}

A clone is right only if the function needs a changed copy for itself.

[Chapter 2](../../chapters/02-lending/) covers `mut` from the beginning.
