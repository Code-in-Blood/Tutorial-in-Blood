---
title: Tutorial in Blood
description: A free course in the Blood programming language for people who know Python and have never managed memory, borrowed or owned a value.
lede: A course in the Blood programming language for people who know Python, or something like it, and have never had to think about memory.
---
[Blood](https://github.com/anomalyco/blood) is a compiled language with no garbage collector. Its compiler works out when each value can be freed, and refuses programs in which one part could change data that another is still reading. A function has to say in its signature what it may change, how it can fail and which outside services it uses. Here is a small one:

{code signature @fn add | }

It may change `scores`, only reads `line`, can fail in two ways, and doesn't touch a file or the terminal. After chapter 8 you will read a line like the first one as easily as a sentence.

<p><a href="chapters/00-setup/"><strong>Start with chapter 0</strong></a>, which installs Blood and runs a first program.</p>

## The chapters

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
<li><span class="n">Chapter 9</span><a href="chapters/09-word-counter/">Build the word counter</a><p>A complete command-line program, with less help at each step.</p></li>
<li><span class="n">Review C</span><a href="reviews/c/">The whole course</a><p>A last set of problems and one larger exercise.</p></li>
</ol>

## Before you start

You should be able to write a Python program with functions, lists, dictionaries and loops. You don't need Rust or C. Terms such as *borrow* and *owner* are explained where they first come up.

You need a computer with Linux, or Windows 10 or 11 with Linux running inside it, which chapter 0 sets up. Blood also runs on Macs with Apple Silicon. This course has not been tried there, so follow Blood's own [installation notes](https://github.com/anomalyco/blood/blob/v0.0.26/README.md#get-started).

By the end you will be able to:

- write, test and run a small command-line program in Blood
- say when a value is borrowed, changed or given away, and why the compiler objects
- repair an ownership error on purpose, without adding `.clone()` until it compiles
- read from a signature what a function can touch and how it can fail

**Blood is early pre-alpha software.** Its authors promise no compatibility before version 1.0 and advise against using it in production. The course was written for version 0.0.26, and every program and message in it came from that version. Learn it out of curiosity, or for the ideas. Ownership and borrowing work in much the same way in Rust.

## How to work through it

Type the programs in and run them. When a page asks for a prediction, write one down before you look, even if it is a guess. Leave a day between a chapter and the questions at the start of the next, and at least a day before each review.

Your answers stay in your browser. Nothing is stored or sent, and there is nothing to sign up for. The [About page](about/) explains why the course is built this way, and which research it draws on.

## Credit

Blood is the work of [the Blood project](https://github.com/anomalyco/blood) and its contributors, who publish it under the MIT license. This tutorial exists because they made the language. It is written independently of them, and is not an official or endorsed resource. For the language itself, go to the [repository](https://github.com/anomalyco/blood), the [guides](https://github.com/anomalyco/blood/blob/v0.0.26/docs/guide/README.md) and [blood-lang.org](https://blood-lang.org/). If you like what you find, a star on their repository helps other people find it too.
