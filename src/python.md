---
title: Blood for Python programmers
search: Blood for Python programmers: Python and Blood side by side
description: A one-page reference that puts common Python code next to the Blood equivalent: text, lists, dictionaries, functions, errors, files and tests.
lede: Python on the left, Blood on the right, and what to watch for. To learn the ideas behind it, start with chapter 0.
published: 2026-12-31
updated: 2026-12-31
---
The Blood fragments are based on a [test program](examples/quick.blood) that passes with Blood 0.0.26, and on the programs in the chapters.

## Values and text

| Python | Blood | Note |
| --- | --- | --- |
| `n = 5` | `let n: u64 = 5` | A number needs a type: `u64`, `i64` for negative ones, `f64` for fractions. [Chapter 1](../chapters/01-values/) |
| `f"hello, {name}"` | `"hello, $name"` | Use `${...}` for more than a name |
| `a + b` for text | `"$a$b"` | `+` works only for numbers. See [`invalid_operator`](../errors/invalid_operator/) |
| `s += "!"` | `line.push("!")` | This changes the text itself |
| `s[0:5]` | `line[0..5]` | Counts bytes, not letters |
| `len(s)` | `line.len()` | Bytes again: `"café"` has 5 |
| `s.split()` | `std.text.split_whitespace(s)` | |
| `7 // 2`, `7 % 2` | `7 / 2`, `7 % 2` | `/` between whole numbers drops the rest |
| `and`, `or`, `not` | `&&`, `\|\|`, `!` | A condition must be a `bool` |
| `"long" if n > 60 else "short"` | `if n > 60 { "long" } else { "short" }` | |

## Lists and dictionaries

| Python | Blood | Note |
| --- | --- | --- |
| `xs = [3, 1, 2]` | `let xs: Vec<u64> = [3, 1, 2]` | One type of item for the whole list |
| `xs.append(9)` | `xs.push(9)` | |
| `xs[-1]` | `xs[xs.len() - 1]` | Traps if the list is empty |
| `[x * 2 for x in xs]` | `xs.map { x => x * 2 }` | |
| `xs = [x for x in xs if x > 1]` | `xs.retain { x => x > 1 }` | This changes the list itself |
| `ys = xs[:]` | `let ys = xs.clone()` | `let ys = xs` never gives two lists. [Chapter 4](../chapters/04-giving/) |
| `ages = {}` | `let ages: Map<str, u64> = Map.new()` | |
| `ages["Ada"] = 36` | `ages.insert("Ada", 36)` | |
| `ages.get("Ada", 0)` | `ages.lookup("Ada") ?? 0` | |
| `for i in range(4):` | `for i in 0..4 { }` | |

## Functions, types and failures

| Python | Blood | Note |
| --- | --- | --- |
| `def describe(book):` | `fn describe(book: Book) -> str { }` | The last value is the result |
| A function that changes its argument | `fn add_all(mut target: Vec<u64>, extra: Vec<u64>)` | Called as `add_all(mut xs, ys)`. [Chapter 2](../chapters/02-lending/) |
| `@dataclass class Book:` | `struct Book { title: str pages: u64 }` | Each field on its own line. [Chapter 3](../chapters/03-shapes/) |
| `None` | `.None`, in an `Option<u64>` | You have to say what happens when nothing is there |
| `int("42")` | `std.num.parse_u64("42")?` | `?` passes a failure on. [Chapter 7](../chapters/07-failures/) |
| `try: ... except ValueError:` | `try { ... } catch { std.Malformed { .. } => ... }` | Every failure must be covered |

## Outside the program

| Python | Blood | Note |
| --- | --- | --- |
| `print("hi")` | `std.sys.Stdio.write_out("hi\n")?` | The function needs `needs { std.sys.Stdio }`. [Chapter 8](../chapters/08-services/) |
| `open(p).read()` | `std.sys.Fs.read_text(p)?` | Needs `std.sys.Fs` |
| `sys.argv[1:]` | `std.os.args()` | Needs `std.sys.Env` |
| `assert x == 1` in a test | `test "name" { assert x == 1 }` | Run with `blood test` |
| Patching `open` in a test | `provide { std.sys.MemFs } { ... }` | Files that exist only in memory |

## Three habits to change

- **Passing a list does not let a function change it.** The signature and the call both have to say `mut`.
- **`let b = a` never gives you a list with two names that can both change it.** Either `b` borrows `a`, or the list moves to `b`.
- **Nothing raises an exception by surprise.** A signature lists the failures, and the compiler asks you to answer each one.

{try See it all run}
This is the test program that most of the fragments are based on.

{code quick}

{output quick}
{/try}
