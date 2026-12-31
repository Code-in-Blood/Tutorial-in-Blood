---
title: Asking for services
search: Files, output and testing in Blood: needs and provide
description: How Blood functions declare the files, terminal and other services they use with needs, and how provide replaces them in tests.
lede: A Python function can read a file, print or check the clock without its caller knowing. A Blood function has to ask.
published: 2026-12-28
updated: 2026-12-31
summary: A Blood function that uses the terminal, files or another service declares it with `needs`, and so does every caller up to `main`. A test supplies a stand-in with `provide`, such as `std.sys.MemFs`, a file system in memory. Only `main` and tests may provide the real machine. Keep calculations in functions without `needs`, so they are easy to test.
---
{recall From memory, before you open the answers}
What does the `?` in `parse_u64(a)?` do when the call fails? || It leaves the function at once and passes the same error to the caller. The error has to be in the `fails` list.
When is `?? 0` the wrong answer to a failure? || When the caller needs to tell a real 0 from something that went wrong.
Can `catch` handle an `integer_overflow`? || No. That is a trap, and it stops the program.
What does `mut` at a call tell the reader? || That the function may change this argument.
{/recall}

A signature already tells you what a function takes, what it may change and how it can fail. One thing is still missing: what it does to the world outside the program.

## needs

{code undeclared}

{output undeclared}

`write_out` belongs to `std.sys.Stdio`, which stands for the terminal. Blood calls something like this a **service**. `main` says `needs { std.sys.Stdio }`, but `greet` does not, so `greet` is not allowed to print. Add `needs { std.sys.Stdio }` before `fails` and it works.

The requirement carries over to every caller. `std.sys.Fs` is the file system, and `read_text` gives the contents of a file as one text. `load` calls it, and `count_lines` only calls `load`. `lines()` cuts a text into its lines:

{code chain @fn load..fn count_lines}

{output chain}

{quiz Explain it}
`count_lines` never mentions the file system itself. Why does it have to declare it?

- Every function that has a `fails` list also needs a `needs` list. || The two are independent. `parse_score` in the last chapter could fail and needed nothing.
- `load` should have declared `pub`. || Visibility has nothing to do with it. The call is found and understood.
* Calling `count_lines` reads the disk, whoever does the reading, and its signature has to admit it. || This makes the signature reliable. A function without `needs` doesn't touch files, at any depth.
- `lines()` reads from the file. || `lines()` works on text that has already been loaded.
{/quiz}

Turn that around and it becomes useful. When a signature has no `needs`, you know that its result depends only on its arguments. You can call it twice, or in a test, without wondering what else it did.

## provide

Someone has to supply the services. In a test you can supply a pretend version:

{code total}

`provide { std.sys.MemFs } { ... }` runs the block with a file system that exists only in memory. It starts empty, so the second test first writes the file it wants to read. `total_in` is the same function in both worlds. It asked for a file system, and does not know which one it got.

`std.sys.MemFs` is called a **layer**: one particular implementation of a service. In Python you would patch `open` in a test and hope to have caught every place that uses it. Here the compiler knows every place, and you can't forget one:

{code no_provide @fn total_in..test}

{output no_provide}

{predict separate | Predict the output}
Each `provide` sets up its layer afresh. What does `main` print?

{code separate}

- buy ink\nbuy ink || The note was written to the first pretend file system, which ended with its block. The second one starts empty.
- no note\nno note || Within the first block, writing and reading go to the same file system.
{/predict}

## The real thing

`main` gets the real file system in one of two ways. It can declare the services it needs, as it has done for the terminal all along, and then Blood supplies the real ones when the program starts. Or it can provide `std.sys.Host`, which covers all the usual services of the machine at once:

{code real @fn total_in..main}

With a file `scores.txt` next to `main.blood` that holds `40` and `2` on separate lines, it prints:

{output real}

Only `main` and tests may provide `Host`. A helper that tries is refused:

{code host_in_helper @fn size}

{output host_in_helper}

If it were allowed, `size` could read any file while its signature said nothing about files, and the `needs` lists would be worth nothing.

## Keep the calculation separate

Look at the two functions in the test program again. `total` works on text and needs no services. `total_in` reads the file and hands the text over, and has nothing else in it that could go wrong. Most of the tests can then go to `total`, where they need no `provide` at all, and one or two are enough for `total_in`.

{quiz Choose a design}
You need a function that finds the longest line of a file. Which signatures would you choose?

- `longest_line(path: str) -> str needs { std.sys.Fs } fails { ... }` || It works, but every test about line lengths has to create a file first.
* `longest_line(text: str) -> view str`, and a second function that reads the file || The first is easy to test and useful for text from any source. The second is so short that it can hardly be wrong.
- `longest_line(path: str) -> str`, with `provide { std.sys.Host }` inside || The compiler refuses this, and for a good reason: the signature would hide that it reads files.
- `longest_line(text: str) -> str needs { std.sys.Fs }`, in case it has to read a file later || It would ask for something it doesn't use, and every caller would have to supply it. `blood lint` points out such a service as `unused_needs`.
{/quiz}

Output can be tested as well. `std.sys.Stdio.Capture` keeps what the program prints, and `CaptureControl` lets the test see it:

{code captured}

## Arguments from the command line

What the user types after the program's name is a service too, `std.sys.Env`. `std.os.args()` gives it as a list:

{code arguments}

Blood passes on what comes after `--`:

{output arguments}

`args[0]` is the first argument and not the name of the program, which stands first in Python's `sys.argv`. With no arguments the program explains itself:

{output arguments_none}

`eprintln` writes to the error output, so the message stays out of the way when someone sends the result to a file. This `main` returns a `u8`, its exit status. By convention 0 means success and anything else means that something went wrong.

Here is the first program again, now with a name that the user may leave out:

{code greet}

{output greet}

`greet` takes a text and gives a text back, so its test needs no terminal. Only `main` deals with the outside. The clone gives `name` a text of its own. Blood accepts the program without it too, because nothing changes `args` while `name` is in use. Text in a `///` line describes the function below it.

{optional a service of your own}
You can define a service yourself. `service` lists what it can do, and `layer` gives one way of doing it. This is useful for anything you want to exchange in tests, such as a price list that normally comes from a server:

{code own_service}

`Prices.Flat` takes an argument, the one price it uses for everything. The rest of the course doesn't use services of its own.
{/optional}

{try Write it: tidy a file}
Write a program part that reads one file, removes blank lines and spaces at both ends of each line, and writes the result to a second file. The first file stays as it is. `std.sys.write_text(path, text)` writes, and `std.text.join(lines, "\n")` puts a list of texts back together.

Divide the work as described above, and test both parts.

{hint Hint 1}
Two functions: `without_blanks(text: str) -> str`, and `tidy_file(source: str, target: str)`. Only one of them needs anything.
{/hint}
{hint Hint 2}
`line.trim()` gives owned text without the outer spaces, so you can push it onto a `Vec<str>`. `is_empty()` tells you whether anything is left.
{/hint}
{hint Hint 3}
`tidy_file` both reads and writes. The compiler will tell you which failures to list.
{/hint}
{solution}
{code tidy_file}

`let line = line.trim()` reuses the name for the shorter text, which is allowed. The test for `tidy_file` checks both files, because "keeps the first" is part of what was asked.
{/solution}
{/try}
