---
title: `trait_impl`
search: Blood error trait_impl: no impl of std.Eq or std.Show
description: What the Blood compiler error trait_impl means, and how to compare and print your own types with derive.
lede: Your type can't be compared or printed yet. Put `@derive(std.Eq, std.Show)` on the line above it.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

`==` is not automatic for the types you define. A type gets such abilities, called **traits**, only when it asks for them. `Eq` is comparing with `==`, and `Show` is turning into text.

## How to fix it

Ask the compiler to write the comparison:

{code fixed}

{output fixed}

Printing a value needs `Show`. Without it, the message is the same with another name:

{code show}

{output show}

{code show_fixed}

{output show_fixed}

The short form `@derive(Eq, Show)` works too. You will want both for any type you use in tests, because a failed `assert` uses `Show` to print the two sides.

[Chapter 3](../../chapters/03-shapes/) uses this for enums and structs.
