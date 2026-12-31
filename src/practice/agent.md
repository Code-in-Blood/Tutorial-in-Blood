---
title: Reviewing an agent's changes
search: Reviewing AI-written code in Blood: six changes to judge
description: How to review Blood code written by an AI agent: four questions, what blood lint finds and misses, and six changes to accept or refuse.
lede: An agent has written the code. It compiles and its tests pass. This page is about what is left for you to decide.
published: 2026-12-31
updated: 2026-12-31
---
{recall From memory, before you open the answers}
A signature says `mut log: Vec<str>, move note: str`. What does the caller still have after the call? || `log`, possibly changed. `note` was given away, even if the call doesn't say `move`.
What does `?` do with a failure, and what does `?? 0` do with it? || `?` passes it to the caller, and the signature has to list it. `?? 0` puts a 0 in its place, and nobody hears of the failure.
Why should a calculation have no `needs`? || Its result then depends only on its arguments, and a test can call it without providing anything.
When is a clone right? || When you want a second value that is independent of the first.
{/recall}

An agent gets the compiler's messages and tries until they stop. That makes "it compiles" a weak argument for accepting its work. The compiler has checked how values are shared and that no failure is forgotten. Whether the program does what you asked for is something it can't know.

## Four questions for code that compiles

In [chapter 6](../../chapters/06-fixing/) you had four questions for a program that was refused. These are for one that was accepted. The first three are about the signature, so you can ask them before you read the body.

1. **Who owns each value afterwards?** `move` on a parameter means that the caller gives the value up. Read this from the signature and not from the call, because a call may leave `move` out.
2. **What may it change?** Whatever has `mut`, and nothing else.
3. **What can go wrong, and what does it touch?** `fails` and `needs` say so. Ask whether each entry belongs to the job.
4. **Does it do what was asked?** This one needs the body and the tests. It is the last question of chapter 6 again: what did you want to happen?

Whether a view outlives the value it looks at is not on the list. `blood check` refuses the cases it recognises. It is not perfect, as chapter 6 says at the end, but you don't have to search every change for them.

## Let the linter go first

`blood lint` reports code that is allowed but probably not meant. This program asks for a service and a failure it doesn't use, and copies a list to read it:

{code shortcuts}

{output shortcuts_lint}

Everything after `fix:` is right here. But the linter looks at how the code is written, and not at what you wanted. This is what we found when we tried common shortcuts with Blood 0.0.26:

| Shortcut | What it does | `blood lint` |
| --- | --- | --- |
| `.clone()` for a function that only reads | Copies for nothing | Reports it |
| A service or failure that is listed and never used | Every caller has to list it as well, or deal with it | Reports it |
| `.clone()`, then changing the copy | The change is lost | Says nothing |
| `mut` on a parameter that is only read | Callers must write `mut` and expect a change | Says nothing |
| `move` on a parameter that is only read | The caller loses the value, or clones it first | Says nothing |
| `?? 0` where the failure mattered | Bad input becomes a believable number | Says nothing |

The lower four are yours to find.

## Six changes

They belong to a small shop program with this type:

{code total @struct Item}

We wrote these changes for practice. No agent produced them, and we don't know how often agents do such things in Blood. All six pass `blood check`, their own tests and `blood lint` without a word. Some are fine and some are not. Decide before you look at the answers, and say to yourself why.

{quiz Change 1}
You asked for the total of a basket.

{code total @fn total}

{code total @test}

- Accept it. The total is right and tested. || It is right today. But `mut` tells every caller that the basket may change, and allows a later version to change it without anyone noticing.
* Ask for `mut` to be taken out. || The function only reads. With `basket: Vec<Item>`, the compiler guarantees that it stays that way, and the call becomes `total(basket)`.
- Ask for `move basket`, so that nobody else can change it meanwhile. || Then the caller would lose the basket because it was added up.
- Ask for a clone in the first line, to protect the caller's basket. || Without `mut` there is nothing to protect it from.
{/quiz}

{quiz Change 2}
You asked for a list of the items by price, cheapest first. The basket itself should stay in the order in which it was filled.

{code cheapest @fn cheapest_first}

{code cheapest @test}

* Accept it. || Sorting changes a list, and the basket must not change. That needs a second list, and a clone makes one. The test checks both halves of what was asked.
- Refuse it. The clone was only put in to satisfy the compiler. || Without it the basket itself would be sorted. Here the copy is the point.
- Ask for `mut basket`, and sort the basket itself. || That avoids the copy and does the one thing you asked it not to do.
- Ask for `view Vec<Item>` as the result, to save copying the names. || `sorted` ends with the function, so a view of it could not leave.
{/quiz}

{quiz Change 3}
You asked for the sum of a day's takings, from a text with one amount per line.

{code takings @fn takings}

{code takings @test "adds}

{code takings @test "a line}

- Accept it. No line can stop the program, and that is tested. || The second test shows what happens instead. The letter `o` was typed for a zero, 90 cents are missing, and nobody is told.
* Refuse it. A line that can't be read should be a failure and not a 0. || `?? 0` hid the failure, so the signature looks simpler than the job is. With `?` and `fails { std.Malformed, std.Overflow }` the caller finds out. The second test describes the mistake as if it were wanted.
- Ask for the 0 to be printed as a warning. || Then a calculation would need `std.sys.Stdio`, and its caller would still get a wrong sum.
- Ask for `mut text`, so that the function can repair the line. || Nothing here wants to change the text, and no one can say what the line should have been.
{/quiz}

{quiz Change 4}
You asked for a discount on every item in a basket. The first version was refused, and the agent reports: "Fixed the borrow error. All tests pass."

{code discount @fn discount}

{code discount @test}

- Accept it. The rule about 0 is handled, and there is a test for it. || The arithmetic is right. Follow the basket, though: which list do the new prices end up in?
- Accept it, but the clone is slow for large baskets. || Speed is the smaller problem. Ask what the caller's basket looks like afterwards.
* Refuse it. The caller's prices don't change. || The function changes a copy and throws it away. The signature says so before you read the body: there is no `mut`, so this function can't change a basket for anybody.
- Refuse it. It should take the basket by `move`. || Then the basket would be gone as well. It has to be lent, so that it can be changed.
{/quiz}

{quiz Change 5}
You asked for a function that reads the takings from a file.

{code load @fn load_takings}

{code load @test "adds}

{code load @test "a bad}

- Refuse it. Three failures in a signature are too many, and the function should deal with them itself. || What should it do about a missing file? It can't know. Its caller may want to stop, ask again or skip the day.
* Accept it. || It reads a file, so it needs `Fs` and can fail with `IoError`. It reads numbers from text, so that can fail too. Each entry belongs to the job, and the tests cover a good file and a bad one.
- Ask for `?? 0` after `parse_u64`, to get rid of two of the failures. || That is the mistake of change 3. The signature gets shorter by hiding something.
- Ask for the file system to be passed in some other way, so that `needs` can go. || `needs` is what let the tests use a file system in memory.
{/quiz}

{quiz Change 6}
You asked which coins to give back for an amount of change.

{code change @fn change}

{output change | See what it prints for 285}

- Accept it. The coins are right. || They are. But whoever wants to know the coins now gets lines on the terminal too, and has to list `Stdio` and `IoError`, all the way up to `main`.
- Ask for `?? ()` after `write_out`, so that `fails` can go. || That hides a failure and leaves the calculation tied to the terminal.
* Ask for the printing to be moved out. || The coins depend only on the amount, so the signature should be `fn change(cents: u64) -> Vec<u64>`. Then a test can call it with nothing but a number, and the caller prints what it likes.
- Ask for `provide` inside `change`, so that callers don't see the service. || Only `main` and tests can hand out the real terminal. The function would have to print to somewhere else, and it has no reason to print at all.
{/quiz}

{optional After you have answered all six}
Changes 2 and 5 are fine as they are. They look more suspicious than some of the others, with a clone in one and a long signature in the other. Changes 1, 3, 4 and 6 should go back.

If you accepted change 4, go through chapters [4](../../chapters/04-giving/), [5](../../chapters/05-views/) and [6](../../chapters/06-fixing/) again, this time with the optional exercises. For change 3, look at [chapter 7](../../chapters/07-failures/), and for 5 or 6 at [chapter 8](../../chapters/08-services/). Change 1 is about [chapter 2](../../chapters/02-lending/).
{/optional}

## The test that was missing

Change 4 came with a test that passes. It checks that the basket still has one item, which would be true if `discount` did nothing at all.

{try Write it: the missing test}
Write a test for `discount` that fails for the agent's version and passes for a correct one. Then repair the function.

{hint Hint 1}
What should be different in the caller's basket after the call?
{/hint}
{hint Hint 2}
Compare the prices, with one item above the discount and one below it.
{/hint}
{solution}
{code discount_caught @test}

With the agent's version, the first assertion fails with `450 != 350`:

{output discount_caught}

The repaired function borrows the basket in order to change it, and needs no copy. The test then has to write `mut` as well, and that is how a caller learns what the function does:

{code discount_fixed @fn discount}

{code discount_fixed @test}
{/solution}
{/try}

You can turn this around and write the test before you ask for the function. An agent that has to make your test pass can't get by with a lost change.

## Where to stop, and where to go on

This is the end of the main route. You can read what a Blood function promises, and judge whether a change keeps its promise and does the job.

Two parts of the next pages are useful even if you never write Blood yourself. They are on the page about [splitting a bill](../bill/): `requires`, which puts [a rule for the arguments](../bill/#a-rule-for-the-arguments) into a signature, and `caps`, which limits [what the whole program may touch](../bill/#what-the-whole-program-may-touch).

If you do want to write it, go on to [chapter 9](../../chapters/09-word-counter/) and do the optional exercises in the earlier chapters first.
