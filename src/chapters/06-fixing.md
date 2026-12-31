---
title: Fixing ownership errors
search: Fixing ownership errors in Blood
description: A four-step method for ownership errors in Blood, telling unsafe programs from ones the compiler merely refuses, and when clone is the right fix.
lede: You know the rules. This chapter is about what to do when a program you care about breaks one of them.
published: 2026-12-28
updated: 2026-12-31
summary: For any ownership error, ask four questions: who owns the value, who is borrowing it, where is the last use, and what did you want to happen? Some refused programs are unsafe, and others are harmless but beyond what the compiler can prove. Try moving a line first. A `.clone()` can satisfy the compiler and lose the change you meant to make, and `blood lint` doesn't notice that.
---
{recall From memory, before you open the answers}
Where does the borrow made by `let first = names[0]` end? || At the last line that uses `first`.
A function builds some text and wants to return part of it as a `view str`. What will the compiler say, and why? || `view_escapes`. The text belongs to the function and is gone once it returns.
`let b = books[0]`, then `b.read = 30`. What does `books[0].read` hold now? || What it held before. The assignment went to a private copy.
A signature says `mut log: Vec<str>, move note: str`. Which variable does the caller still have afterwards? || `log`, possibly changed. `note` was given away.
{/recall}

When researchers asked people learning Rust to repair functions that the compiler had refused, most could say why it was refused, but fewer than half of the repairs were right. Some used `.clone()` in a way that satisfied the compiler and gave a function that did the wrong thing ([Crichton and others, 2023](https://doi.org/10.1145/3622841)). That was Rust, but Blood's rules are similar enough to take the lesson.

So work out what is wrong before changing anything. Four questions are enough, and the rest of this chapter asks them in the same order every time.

1. **Who owns it?** Find the variable, field or list that the value belongs to.
2. **Who is borrowing it?** The message names the view, or the call that borrows.
3. **Where is the last use?** Draw the bar from chapter 5.
4. **What did you want to happen?** Choose the fix that says that.

## Worked example: a queue

{code welcome}

{output welcome}

**Who owns it?** `queue` owns the names.

**Who is borrowing it?** `next`, a view of the first one, made on line 5.

**Where is the last use?** On line 7. The push on line 6 lies between the two.

**What did you want to happen?** Print the name at the front, along with the length after someone has joined. The name doesn't have to be looked up before the push, so make the view later:

{code welcome_moved}

{output welcome_moved}

This fix costs nothing and changes no signature. `queue[0].clone()` would have worked as well, at the price of a copy the program has no use for. Moving a line is the first thing to try whenever a view is involved.

## Unsafe, or only refused

The queue program was unsafe. With a full list, the push would have left `next` looking at old memory. Compare it with this one, which trades two scores:

{code swap}

{output swap}

{quiz Unsafe or only refused?}
What would happen if the compiler let this call through?

- One parameter could be left looking at memory the list has given back. || Nothing here can make the list move. `trade` can only write to the two numbers it was lent.
- Both scores would end up as 9. || `old` keeps the first number while the second is written. You can trace it by hand.
* It would work, and print `[9, 7]`. || The two elements are different places. The compiler sees two `mut` borrows of `scores` and does not compare the positions, so it refuses.
- It would trap, because a list can't be lent twice. || Borrows are checked before the program runs. Nothing checks them while it is running.
{/quiz}

The compiler has to answer for every program, and some questions it can't settle. `trade(mut scores[i], mut scores[j])` is fine when `i` and `j` differ and not when they are equal, and in general it can't know. So it refuses anything it can't show to be safe. Being refused means one of two things:

| Question | Unsafe | Only refused |
| --- | --- | --- |
| What would happen | A view would be used after its memory was given back or changed | Nothing bad |
| What you need | A different order, a different signature or a separate value | Another way to write the same thing |
| Seen in | `welcome`, `escape` in chapter 5 | `swap`, `element_locked` in chapter 5 |

For the second kind, look for an operation that does the whole job in one call. Lists have `swap`:

{code swap_fixed}

{output swap_fixed}

It borrows the list once and gets the two positions as plain numbers.

## Changing a list you are walking through

Finished tasks that repeat should go back on the list:

{code requeue @struct Task..fn repeat_done}

{output requeue}

The owner is `tasks`. The loop is borrowing it, and its last use is the last time round, so every line in the body is inside the bar. You can't move the push out, because it needs `t`. What you wanted, though, was to add tasks to the list as it stood before the loop. Say that by collecting them first:

{code requeue_fixed @struct Task..fn repeat_done}

By the second loop the borrow of the first is over. `again` is not needed afterwards, so `for t in move again` gives its tasks away and only the names are cloned.

Removing things has a ready-made operation, `retain`, which keeps the elements that pass a test:

{code retain @struct Task..fn prune}

The part in braces after `retain` is a **closure**, a small function without a name, like Python's `lambda t: not t.done`. The name before `=>` is its parameter, and what follows is its result. `retain` calls it once for each task.

## When a clone is wrong, and when it is right

{predict clone_silences | Predict the output}
The first version of `add_bonus` changed `scores` and was refused with `cannot_mutate_immutable_borrow`. The message mentioned that you could change a clone, so someone did.

{code clone_silences}

- [17, 19] || That is what was wanted. The loop changes `mine`, a separate list, and it is thrown away when the function ends.
{/predict}

It compiles, it runs, and the bonus is lost. The fourth question would have caught it. The caller's list was supposed to change, so the function has to borrow it with `mut`, and the call has to say so.

A clone is right when you really do want a second, independent value. Here the ranking must not disturb the order in which people entered:

{code ranked}

{output ranked}

`sort_by` puts the list itself in a new order, so sorting `entries` would lose the original one. The closure takes two entries and says which comes first: `b.score.cmp(a.score)` compares the scores, and naming `b` first puts the highest at the top. With two parameters, a closure needs their types and the type of its result, `Ordering`.

{quiz Choose a fix}
`report` only prints the entries. A colleague's version starts with `let mine = entries.clone()`, "to be on the safe side". What do you say?

- Keep it. A clone can never do any harm. || It can hide a lost change, as above, and it copies every name for nothing.
* Take it out. A read borrow already guarantees that `report` can't change the list. || The signature does the job that the clone was meant to do, at no cost.
- Replace it with `move`, which is cheaper. || Then the caller would lose the list because it was printed.
- Replace it with `mut`, so that no one else can use the list meanwhile. || Every caller would then see `mut` and expect a change that never comes.
{/quiz}

## What the linter notices

`blood lint` looks for code that is allowed but probably not meant. It knows some needless clones. In this program, `letters` only reads the names, and the call gives it a copy:

{code letters @fn letters..main}

{output letters_lint}

It is worth running after every repair. Now try it on `clone_silences`, where the clone lost the bonus:

{output clone_silences_lint}

The linter can see that a copy is never needed. It can't see that you wanted the other list to change. That stays your job, and it is why the fourth question is there.

## Three to repair

Work through the four questions before you open an answer. For each program, also say whether it was unsafe or only refused.

{try Repair 1: a greeting}
{code case_a}

{output case_a}

{hint}
Who owns `text` when `main` gets the result?
{/hint}
{solution}
`greeting` owns `text`, the result is a view of it, and the last use is in `main`, after the owner has gone. This one was unsafe, and no order of lines helps. You wanted a new piece of text, so hand over the whole value:

{code case_a_fixed @fn greeting}

`text[0..text.len()].clone()` compiles too. It builds the text, copies it and throws the first one away.
{/solution}
{/try}

{try Repair 2: an order}
{code case_b}

{output case_b}

{hint}
The message suggests a clone. Before you agree, look at what `describe` does with the order.
{/hint}
{solution}
`describe` only reads the order, so it had no reason to own it. The mistake is in the signature:

{code case_b_fixed @fn describe..main}

With `move`, using `order` afterwards was a real error, since `describe` had finished with it and its text was given back. Cloning the order at the call would repair this program and leave the same surprise for the next caller.
{/solution}
{/try}

{try Repair 3: two books}
{code case_c}

{output case_c}

{hint}
Which of the two views does the message mention, and would the write have harmed it? What about the other one?
{/hint}
{solution}
`books` is the owner, and `emma` and `dune` both borrow it until the last line. The write changes a number inside the second book. No text moves, and only titles are read afterwards, so it was only refused. The views don't have to exist yet when the write happens:

{code case_c_fixed @main}

If you clone only `emma`, because that is the one the message names, the next check reports `dune`.
{/solution}
{/try}

{deeper Write it: a podium}
Write two functions. `add_entry` puts a name and a score at the end of a list of entries. `podium` gives the names of the three best, in order, as a `Vec<str>` that the caller can keep. The list must stay in the order people entered. Decide on each parameter before you write a body.

{hint Hint 1}
Which of the two functions keeps something it is given? Which one changes the list?
{/hint}
{hint Hint 2}
`podium` needs a sorted copy, as in `ranked`. The names it returns must not be views of that copy, because the copy ends with the function.
{/hint}
{solution}
{code podium}

There are two clones here. The first keeps the order of entry, and the second lets the names outlive `sorted`. `Entry { name, score }` is short for `Entry { name: name, score: score }`.
{/solution}
{/deeper}

## What acceptance does not prove

The checker is young, and Blood's authors say that it [still accepts some unsafe programs](https://github.com/anomalyco/blood/blob/v0.0.26/.github/SECURITY.md#what-blood-does-and-doesnt-protect). They ask you to report code that crashes or corrupts memory without using any unsafe features. So treat a refusal as information, and acceptance as good evidence rather than proof. The habit of naming the owner and drawing the bar is useful even where the compiler says nothing.

[Review B](../../reviews/b/) mixes lending, giving and looking. Leave a day before you try it.
