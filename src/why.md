---
title: Why Blood?
search: Why learn the Blood programming language? Compared with Rust, Go, Python
description: How Blood differs from Python, Go and Rust, why it is interesting for code written by AI agents, and what speaks against it today.
lede: Other languages have libraries, jobs and decades of answers to your questions. Blood has little of that so far. What it has is signatures that tell you a great deal, and a compiler that holds you to them.
published: 2026-12-29
updated: 2026-12-31
---
## Compared with languages you may know

| Question | Blood | Rust | Go | Python |
| --- | --- | --- | --- | --- |
| When memory is given back | Worked out by the compiler | Worked out by the compiler | While running, by a garbage collector | While running, by counting and a garbage collector |
| Can a function change the list you pass? | Only with `mut`, in the signature and at the call | Only with `&mut`, in the signature and at the call | It can change the elements, and nothing shows it | Yes, and nothing shows it |
| Does the signature say that it reads files? | Yes, with `needs` | No | No | No |
| Does the signature say how it can fail? | Yes, with `fails` | Yes, by returning a `Result` | That it can, by returning an `error` | No |
| Replacing the file system in a test | `provide`, for any function with `needs` | Pass in a substitute, if the code was written for it | Pass in a substitute, if the code was written for it | Patch it, or pass in a substitute |
| Libraries, tools and help | Small, and changing fast | Large | Large | Vast |

No single row is new. Rust made ownership popular, and research languages have tracked what functions do to the outside world for a long time. What makes Blood unusual is that all of it is in one small notation, and that it is on by default.

Here is what that means for a reader. This line comes from the [bill program](../practice/bill/):

```
fn read_total(path: str) -> u64 needs { std.sys.Fs } fails { std.sys.IoError, std.Malformed, std.Overflow }
```

It uses the file system and no other service. It leaves `path` as it is. It can fail in three ways, and a caller that ignores them does not compile. In Python you would have to read the body, and the body of everything it calls, to know as much.

## Compared with Rust

Rust is the closest relative, and for real work today it is the better choice. It is stable, well documented and widely used. Blood tries to ask less of you. One example is a function that returns one of two borrowed texts:

{code longer @fn longer}

The same function in Rust, `fn longer(a: &str, b: &str) -> &str`, is refused with "missing lifetime specifier". You have to write down how long the result stays valid:

```
fn longer<'a>(a: &'a str, b: &'a str) -> &'a str
```

Blood works that out by itself. Rust's version tells the reader more, and Rust's checker is far more mature: Blood's authors say that theirs [still accepts some unsafe programs](https://github.com/anomalyco/blood/blob/v0.0.26/.github/SECURITY.md#what-blood-does-and-doesnt-protect).

What you learn about ownership here carries over. Moving, borrowing and "many readers or one writer" work in much the same way in Rust.

## Code written by AI agents

An AI agent that programs works in a loop. It writes some code, runs a checker or the tests, reads the messages and tries again. Afterwards a person has to decide whether to trust the result. Blood is interesting for both halves of that.

**For the agent, more mistakes come back as messages.** A changed argument, a forgotten failure, a view that lives too long: `blood check` reports them with a file, a line and often a proposed fix, before anything runs. Tests can use a file system that exists only in memory, so they leave nothing behind.

**For the person, there is less to read before the important questions are answered.** The signatures show what the new code may change, how it can fail and what it touches. `caps` in `package.blood` sets a limit for the whole package.

Blood's authors have this use in mind. `blood new` puts a file with instructions for agents, `AGENTS.md`, into every project, and the repository contains a [longer guide for them](https://github.com/anomalyco/blood/blob/v0.0.26/skills/blood/SKILL.md). Their [working rules](https://github.com/anomalyco/blood/blob/v0.0.26/AGENTS.md) ask for changes to syntax and error messages to be tested on agents. We have not seen results of those tests.

There is some evidence from other languages that a strict compiler is useful in that loop:

- In TypeScript programs written by six language models, 94% of the errors that stopped compilation were type errors and only 6% were syntax errors ([Mündler and others, 2025](https://doi.org/10.1145/3729274)). The models knew the grammar. It took the type checker to find what was wrong.
- A tool that let a language model try again with the messages of the Rust compiler repaired up to 74% of the broken programs in one of its test sets ([Deligiannis and others, 2025](https://www.microsoft.com/en-us/research/publication/rustassistant-using-llms-to-fix-compilation-errors-in-rust-code/)).

There are also good reasons for doubt:

- Models have seen huge amounts of Python and hardly any Blood. A survey finds that they do worse in languages with little training data ([Joel and others, 2024](https://arxiv.org/abs/2410.03981)). They may well write Blood that looks like Rust.
- Blood changes from version to version, so what a model has learned goes out of date.
- A program that compiles can still do the wrong thing. In [chapter 6](../chapters/06-fixing/), a `.clone()` satisfies the compiler and loses the change that the function was written to make. An agent told to make the error go away can do the same.

We know of no study that has measured how well agents work with Blood. The case for it is a plausible argument, not a result. Whichever way it turns out, someone has to be able to read the signatures and ask whether the fix does what was meant, and that is what this course practises. It ends with [six changes to review](../practice/agent/).

## When not to use it

Don't build a product on Blood now. It is early pre-alpha software, its authors advise against production use, and any new version may break your program. Learn it because you want to understand ownership without a garbage collector, because you like to see where a language may be going, or because you want signatures you can trust. The course assumes only that you know some Python.

[Start with chapter 0](../chapters/00-setup/).
