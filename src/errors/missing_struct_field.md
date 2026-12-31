---
title: `missing_struct_field`
search: Blood error missing_struct_field: a field has no value
description: What the Blood compiler error missing_struct_field means, and how to create a struct with all its fields.
lede: You created a struct without giving every field a value. The word after the error code is the name of the missing field.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

Every field must have a value from the start. Python would let you forget `done` and fail later, wherever the program first asks for it.

## How to fix it

Give the field a value:

{code fixed}

{output fixed}

If most tasks start the same way, write a function that fills in the usual values:

{code maker}

{output maker}

`Task { name, done: false }` is short for `Task { name: name, done: false }`.

If a field really can be empty, make it an `Option` and start with `.None`.

[Chapter 3](../../chapters/03-shapes/) introduces structs.
