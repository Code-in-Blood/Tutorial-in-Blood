---
title: Tutorial in Blood
search: Tutorial in Blood: the Blood programming language for Python programmers
description: A free course in the Blood programming language for people who know Python. Learn to read Blood, fix ownership errors, and judge code written by AI agents.
lede: A course in the Blood programming language for people who know Python, or something like it, and have never had to think about memory. You learn to read Blood and to judge it, whether you, a colleague or an AI agent wrote it.
published: 2026-12-28
updated: 2026-12-31
---
[Blood](https://github.com/anomalyco/blood) is a compiled language with no garbage collector. Its compiler works out when each value can be freed, and refuses programs in which one part could change data that another is still reading. A function has to say in its signature what it may change, how it can fail and which outside services it uses. Here is a small one:

{code signature @fn add | }

It may change `scores`, only reads `line`, can fail in two ways, and doesn't touch a file or the terminal. After chapter 8 you will read a line like the first one as easily as a sentence.

<p><a href="chapters/00-setup/"><strong>Start with chapter 0</strong></a>, which installs Blood and runs a first program.</p>

## Why learn it?

A Blood signature answers questions that you would settle in Python by reading the body, and the compiler checks the answers. That is worth something when you read other people's code, and perhaps more when the code was written by an AI agent. Blood is also a gentle way into ownership, which Rust programmers use every day.

[Why Blood?](why/) compares it with Python, Go and Rust, looks at the case for AI agents, and says what speaks against it today.

## The course

Chapters 0 to 8 are about reading Blood: what a function may change, what it takes away, how it can fail, and whether a repair still does what was meant. At the end you review six changes of the kind an AI agent might hand you.

<ol class="toc">
<li><span class="n">Chapter 0</span><a href="chapters/00-setup/">Set up and run</a><p>Install Blood on Linux or Windows, run a test, read two errors.</p></li>
<li><span class="n">Chapter 1</span><a href="chapters/01-values/">Values and tests</a><p>Numbers with limits, text, lists, and tests that look for the edge.</p></li>
<li><span class="n">Chapter 2</span><a href="chapters/02-lending/">Lending a value</a><p>Reading and changing what belongs to someone else.</p></li>
<li><span class="n">Chapter 3</span><a href="chapters/03-shapes/">Shapes of data</a><p>Structs, enums, <code>match</code>, and <code>Option</code> in place of <code>None</code>.</p></li>
<li><span class="n">Review A</span><a href="reviews/a/">Chapters 0 to 3</a><p>Mixed problems, for another day.</p></li>
<li><span class="n">Chapter 4</span><a href="chapters/04-giving/">Giving a value away</a><p>Owners, moves, and when to copy.</p></li>
<li><span class="n">Chapter 5</span><a href="chapters/05-views/">Looking inside a value</a><p>Views, and finding the line where a borrow ends.</p></li>
<li><span class="n">Chapter 6</span><a href="chapters/06-fixing/">Fixing ownership errors</a><p>Four questions to ask before changing anything.</p></li>
<li><span class="n">Review B</span><a href="reviews/b/">Chapters 2 to 6</a><p>Lending, giving and looking, mixed together.</p></li>
<li><span class="n">Chapter 7</span><a href="chapters/07-failures/">When things fail</a><p><code>fails</code>, <code>?</code>, <code>??</code> and <code>catch</code> instead of exceptions.</p></li>
<li><span class="n">Chapter 8</span><a href="chapters/08-services/">Asking for services</a><p>Files and output as something a function must ask for, and a test can replace.</p></li>
<li><span class="n">Practice</span><a href="practice/agent/">Reviewing an agent's changes</a><p>Six changes that compile. Which would you accept?</p></li>
</ol>

## Going further

This part is for writing Blood yourself. The chapters above also have exercises marked "optional", in which you write functions from an empty file. Nothing in the main route depends on them. Do them first if you want to go on here.

<ol class="toc">
<li><span class="n">Chapter 9</span><a href="chapters/09-word-counter/">Build the word counter</a><p>A complete command-line program, with less help at each step.</p></li>
<li><span class="n">Practice</span><a href="practice/bill/">Splitting a bill</a><p>A second program, with rules for arguments and tests that make up their own input.</p></li>
<li><span class="n">Review C</span><a href="reviews/c/">The whole course</a><p>A last set of problems and one larger exercise.</p></li>
</ol>

## Looking something up

- [Blood for Python programmers](python/) puts common Python code next to the Blood equivalent, on one page.
- [Compiler errors in Blood](errors/) explains error codes such as `use_after_move` and `live_view`, each with its cause and its fix.

## Before you start

You should be able to write a Python program with functions, lists, dictionaries and loops. You don't need Rust or C. Terms such as *borrow* and *owner* are explained where they first come up.

You need a computer with Linux, or Windows 10 or 11 with Linux running inside it, which chapter 0 sets up. Blood also runs on Macs with Apple Silicon. This course has not been tried there, so follow Blood's own [installation notes](https://github.com/anomalyco/blood/blob/v0.0.26/README.md#get-started).

By the end you will be able to:

- read from a signature what a function can change, what it can touch and how it can fail
- say when a value is borrowed, changed or given away, and why the compiler objects
- repair an ownership error on purpose, without adding `.clone()` until it compiles
- tell whether someone else's repair kept the meaning of the program
- run the tests of a Blood program, and write one that catches a mistake

If you go further, you will also write, test and run a small command-line program of your own.

**Blood is early pre-alpha software.** Its authors promise no compatibility before version 1.0 and advise against using it in production. The course was written for version 0.0.26, and every program and message in it came from that version. Learn it out of curiosity, or for the ideas. Ownership and borrowing work in much the same way in Rust.

## How to work through it

Type the programs in and run them, even if you mean to leave the writing to an agent. When a page asks for a prediction, write one down before you look, even if it is a guess. Leave a day between a chapter and the questions at the start of the next, and at least a day before each review.

Your answers stay in your browser. Nothing is stored or sent, and there is nothing to sign up for.

## The research behind it

This course is based on lessons from two studies of how people learn Rust, whose ownership rules are close to Blood's:

- [A Grounded Conceptual Model for Ownership Types in Rust](https://doi.org/10.1145/3622841), by Will Crichton, Gavin Gray and Shriram Krishnamurthi (2023). Learners could often say why a program was refused, but not what would go wrong if it ran. So this course draws what happens in memory, and asks whether a refused program was dangerous or harmless.
- [Profiling Programming Language Learning](https://doi.org/10.1145/3649812), by Will Crichton and Shriram Krishnamurthi (2024). Many readers of a Rust textbook stopped at the chapter on ownership, and questions about *why* a program fails told strong and weak readers apart better than questions about *whether* it compiles. So ownership is spread over four chapters here, and the quizzes ask for reasons.

How we applied their findings to Blood is our own doing. The authors have not reviewed or endorsed this course. The [About page](about/) lists the other studies we used, and what the evidence does not show.

## Credit

Blood is the work of [the Blood project](https://github.com/anomalyco/blood) and its contributors, who publish it under the MIT license. This tutorial exists because they made the language. It is written independently of them, and is not an official or endorsed resource. For the language itself, go to the [repository](https://github.com/anomalyco/blood), the [guides](https://github.com/anomalyco/blood/blob/v0.0.26/docs/guide/README.md) and [blood-lang.org](https://blood-lang.org/). If you like what you find, a star on their repository helps other people find it too.
