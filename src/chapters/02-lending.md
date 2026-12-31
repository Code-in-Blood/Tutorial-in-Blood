---
title: Lending a value
search: Borrowing and mut in Blood
description: How Blood functions borrow their arguments, when mut is needed and where, and what goes wrong when a list changes while something reads it.
lede: In Python, any function you pass a list to can change it. In Blood, a function can change only what its signature says it can.
published: 2026-12-28
updated: 2026-12-31
summary: Passing a value to a Blood function lends it, and nothing is copied. An unmarked parameter can only be read. To change the caller's value, write `mut` in the signature and again at the call. A value can have many readers or one writer, but not both at once, so a list can't grow while a loop is reading it.
---
{recall From memory, before you open the answers}
What happens when `a - b` would go below zero and both are `u64`? || The program stops at that line with an `integer_overflow` trap.
What does `320u64.to_u8()` give, and does it stop the program? || 64. Conversions don't trap, so the wrong number carries on.
You are testing a function that treats scores above 100 differently. Which scores do you test? || 100 and 101, the two sides of the edge, and one ordinary score.
{/recall}

## Reading what you were lent

{code total}

{output total}

Nothing was copied when `main` called `total`. The parameter `scores` gives `total` access to the list that `main` has, for as long as the call lasts. This is called a **borrow**. The list still belongs to `main`, which prints it afterwards.

So far this is what Python does too. The difference shows when the function tries to change the list.

{code add_refused}

{quiz Predict}
A Python function written this way would add 4 to the caller's list. What do you expect here?

- It works as in Python, and prints `[7, 9, 4]`. || That is the habit to unlearn. An unmarked parameter in Blood can only be read.
- It runs, but `add` changes its own copy, so it prints `[7, 9]`. || Nothing is copied when you call a function. If Blood copied here, you would get no hint that your change was lost.
* It is refused inside `add`, at the `push`. || `scores: Vec<u64>` promises only to read. The mistake is in the function that breaks the promise, not in the call.
- It is refused in `main`, at the call. || The call passes a list to a function that says it will read a list, which is fine. The fault is in the body of `add`.
{/quiz}

{output add_refused | See what Blood says}

A plain parameter is a **read borrow**. The function can look at the value and lend it on to be read, and that is all.

## Lending it to be changed

Mark the parameter `mut`, short for mutable, and the body of `add` is accepted. The call is not:

{code add_half}

{output add_half}

The caller has to say it as well:

{code add}

{output add}

The second `mut` looks redundant, since the compiler plainly knew what was missing. It is there for the person reading `main`. In `total(scores)` you can see that the list will be the same afterwards, and in `add(mut scores, 4)` you can see that it may not, without opening either function.

There is one exception. When you call a method with a dot, as in `scores.push(4)`, the value before the dot is lent `mut` without your writing it.

{figure lending}
A solid line leads from a name to a value it may change. A dashed line only looks. While `add` has the list as `mut`, `main` cannot touch it, not even to read it.
{/figure}

`mut` reaches further than a Python programmer might expect:

{predict reset | Predict the output}
In Python, neither of these functions would affect the caller. Decide what they do here.

{code reset}

- 9 [7, 9] || That is what Python would do. In Blood a `mut` parameter stands for the caller's own variable, so assigning to it assigns to that variable.
- 9 [] || Numbers are not special. `raise(mut best)` lends the variable `best` itself, so `score += 1` changes it.
- 10 [7, 9] || `scores = []` inside `reset` gives the caller's variable a new value. It does not just point a local name somewhere else.
{/predict}

A Python function gets the object and can never replace what the caller's name refers to. A Blood function with a `mut` parameter gets the use of the variable, whatever its type.

{quiz Diagnose a real error}
`add_bonus` passes the list on to the `add` you have just seen:

{code passed_on @fn add_bonus}

{output passed_on}

`main` calls `add_bonus(scores)` and expects the list to change. What has to change in the code?

- Remove `mut` in front of `scores` inside `add_bonus`. || `add` changes its argument, so that call has to say `mut`. You would swap this error for `convention_mismatch`.
- Only the signature, to `add_bonus(mut scores: Vec<u64>)`. || That makes the function legal, and then `main` is refused, because its call does not say `mut`.
* The signature of `add_bonus`, and the call in `main`. || `add_bonus` can't lend out more than it was given. Once it asks for `mut`, everyone who calls it has to grant it.
- Use `scores.clone()` inside `add_bonus`, as the message offers. || That compiles, but the bonus goes into a copy that is thrown away. The caller's list stays the same.
{/quiz}

## Why reading and changing don't mix

Suppose you want to double a list by adding each of its values to the end.

{code loop_push}

Python accepts this, and it never finishes: the loop keeps finding the values it has just added. Blood refuses it:

{output loop_push}

Endless looping is not the worst that could happen. A `Vec` keeps its values side by side in one piece of memory. When that piece is full, `push` gets a larger one, moves the values there and gives the old one back.

{figure growing}
The loop remembers where in memory it is. After the list has moved, that place no longer belongs to it. Reading there might give 9, or part of some unrelated value, or crash the program.
{/figure}

Python avoids this by having the loop look the list up again at every step, which costs a little time on each one. C lets it happen. Blood's answer is to refuse, before anything runs, a program in which something is being read while it might also be changed. The rule fits in one sentence: **a value can have many readers or one writer, but not both at once.**

The two do not have to be in a loop. Here they are two arguments of one call:

{code add_all}

{output add_all}

{quiz Explain it}
Why must `add_all(mut scores, scores)` be refused?

- `add_all` would never finish. || In Python it might not. Endless loops are not what this rule is about, though. Two different lists could loop for ever and still be accepted.
- A list can't be passed to the same function twice. || It can, when both borrows only read. Two readers don't disturb each other.
* Inside `add_all`, `extra` could be left pointing at memory that `scores` has given back. || The two parameters would be the same list. A `push` through one can move it while the loop is reading through the other.
- `extra` would have to be marked `mut` as well. || Then the list would have two writers, which is no better.
{/quiz}

Two separate lists are fine, as often as you like:

{code add_all_ok @main}

{output add_all_ok}

The message for `loop_push` also points at the usual way out, "collect edits": build a second list inside the loop, then add it when the loop is over.

## Changing values in place

Changing each value where it sits does not move anything, so there is a loop for it. Write `mut` in front of the list:

{code in_place}

{output in_place}

With `mut scores`, `s` stands for the value in the list, not for a copy of it. A plain `for s in scores` only reads, and assigning to `s` there is refused.

{deeper Change it: a curve}
Write `curve`, which adds `points` to every score but never takes one above 100, and `count_over`, which counts the scores above a limit. Decide for each one what its signature should promise.

```blood
test "curve raises every score but stops at 100" {
    let scores: Vec<u64> = [50, 95, 100]
    curve(mut scores, 10)
    assert scores == [60, 100, 100]
}

test "count_over leaves out the limit itself" {
    let scores: Vec<u64> = [50, 95, 100]
    assert count_over(scores, 95) == 1
}
```

{hint}
The tests already tell you which function needs `mut`. For the limit of 100, change the value first and then correct it if it went too far.
{/hint}
{solution}
{code curve @fn curve..fn count_over}

If `count_over` had asked for `mut`, it would still work. Every caller would then have to write `mut` and wonder what was about to happen to the scores.
{/solution}
{/deeper}
