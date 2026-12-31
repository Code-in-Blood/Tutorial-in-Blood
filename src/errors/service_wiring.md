---
title: `service_wiring`
search: Blood error service_wiring: a call needs a service
description: What the Blood compiler error service_wiring means, and how to declare the terminal, files and other services with needs or provide.
lede: A function prints, reads a file or uses another outside service without saying so. Add `needs { ... }` with the service from the message to its signature.
published: 2026-12-31
updated: 2026-12-31
---
## A program that causes it

{code broken}

{output broken}

## Why Blood refuses it

`std.sys.Stdio` is the terminal. A function may use it only if its signature says so. That is how a reader can tell from the first line what a function touches. Every caller has to declare the service too, all the way up to `main`.

## How to fix it

**Declare the service** after the result type and before `fails`:

{code fixed}

{output fixed}

**Or take the service out.** A function that only builds the text needs nothing, and is easier to test. `main` does the printing:

{code pure}

{output pure}

## In a test

A test has to supply the service itself. For files, wrap the body in `provide { std.sys.MemFs } { ... }`, a file system that exists only in memory.

## If the message names `std.sys.Host`

Only `main` and tests may provide the whole machine. In any other function, use `needs` with the services it uses.

[Chapter 8](../../chapters/08-services/) explains `needs` and `provide`.
