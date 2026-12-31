---
title: Giving a value away
search: Ownership, move and clone in Blood
description: Ownership and moves in Blood, with move and clone, and why one list cannot have two owners.
lede: Every value in Blood has one owner. When the owner is finished with it, its memory is given back.
published: 2026-12-28
updated: 2026-12-31
summary: Every Blood value has one owner. `move` passes ownership on, and the old variable can't be used until it gets a new value. A function takes its argument by `move` when it keeps it, as `push` does. `.clone()` makes a second, independent value. Numbers and `bool` are simply copied. `let b = a` borrows if `b` only reads, and moves if `b` changes the value.
---
{recall From memory, before you open the answers}
A function has the parameter `b: Book`. What may it do with the book? || Read it. To change it, the parameter needs `mut`.
What does the compiler do when a `match` leaves out a variant? || It refuses the program with `non_exhaustive_match` and names the missing variant.
How many readers and writers can a value have at once? || Many readers or one writer.
`position(titles, "Emma") ?? 0`: what does `??` do here? || It uses 0 when `position` gives `.None`.
{/recall}

Python frees a list some time after the last name for it is gone. To know when that is, it counts references while the program runs. Blood keeps no count. Each value belongs to exactly one variable, field or list, called its **owner**, and the compiler works out while checking where the owner uses it for the last time. After that the memory is given back.

You have been relying on this since chapter 1. What is new here is passing ownership on.

## A list with two names

```
# Python
mine = ["Emma"]
yours = mine
yours.append("Dune")
print(mine)          # ['Emma', 'Dune']
```

{code rename_change}

{quiz Predict}
What does Blood make of the same program?

- It prints `["Emma", "Dune"]`, as Python does. || That needs one list with two names that can both change it, and Blood never allows that.
- It prints `["Emma"]`, because `yours` is a copy. || Blood does not copy a list unless you ask it to. It would be easy to miss, and slow for a long list.
* It is refused where `mine` is printed. || `yours` changes the list, so it has to be the owner, and there is only one. After line 5 `mine` has nothing left to print.
- It is refused at `yours.push("Dune")`. || Pushing is fine, since `yours` owns the list by then. The problem comes later, when `mine` is used again.
{/quiz}

{output rename_change | See what Blood says}

The list has **moved** from `mine` to `yours`. Nothing happened to the values themselves. What changed is who is responsible for them.

{figure two_names}
A move does not touch the values. It passes on the one solid line that leads to them.
{/figure}

## What two owners would do

Suppose the compiler let both names own the list, and `yours` was used for the last time before `mine` was.

{figure double_free}
The memory would be given back twice. Between those two moments, `mine` would lead to memory that may already hold something else.
{/figure}

This is not an invented danger. In C it is called a double free, and it has been the cause of many security holes. Python avoids it by counting. Blood avoids it by allowing one owner, which is why there is nothing to count.

## Giving a value to a function

A function that wants to keep its argument has to own it. `push` is one: its signature takes the new value by `move`, because the list will hold on to it. If you only borrowed the value, you can't give it to `push`:

{code keep_borrowed @fn shelve}

{output keep_borrowed}

So `shelve` must ask for ownership too, with `move` in its signature:

{code given_away}

{output given_away}

The message lists two places: where the value was used, and further down where it was moved. Start with the second one, which is where the decision was made.

At a call, `move` works differently from `mut`. Blood's own guide tells you to write it there, but version 0.0.26 also accepts `shelve(mut shelf, title)` without a warning, and `title` is just as gone. That is why `shelf.push(title)` could do without it. This course writes `move` when it gives away a variable in a call to its own functions, so that you can see it happen. If you are surprised by a `use_after_move`, look for a call where the word was left out.

There are two ways out, and they mean different things:

{code given}

{output given}

`title.clone()` makes a second, independent text, so `main` still has the first. `move title` gives away the only one, and is right when you are done with it. After a move the variable is empty but not ruined. Give it a new value, as with `"Dune"`, and you can use it again.

{quiz Compare the three}
You have now met all three kinds of parameter. A function has this signature: `fn publish(mut log: Vec<str>, move draft: str, author: str)`. After `publish(mut log, move draft, author)`, what can the caller count on?

- All three variables are as they were. || Only `author` is. `log` was lent for changing, and `draft` was given away.
* `author` is unchanged, `log` may be different, and `draft` is gone. || The signature says all of it. The call repeats it here, because its author wrote `move` too.
- `log` and `draft` are gone, and `author` is unchanged. || `mut` is a loan. The caller has `log` back after the call, perhaps with different contents.
- `draft` can still be read, but not changed. || A moved value can't be used in any way until you assign a new one.
{/quiz}

## Copies

{predict copies | Predict the output}
{code copies}

- [1, 2] [1, 2] 6 6 || That is a program where each pair shares one value. `clone` makes a separate list, and numbers are copied.
- [1] [1, 2] 6 6 || The lists are right. `let m = n` copies the number, so adding to `m` leaves `n` at 5.
{/predict}

Numbers and `bool` are copied when you assign them, because the copy costs no more than a move would. There is nothing to give back afterwards, so having two causes no trouble. Text, `Vec` and any struct that contains them are never copied silently. When you see `.clone()`, somebody decided that a copy was worth it.

Now for a wrinkle. If you only read `yours`, Blood 0.0.26 accepts the plain form and both names work:

{code rename_read}

{output rename_read}

Here the compiler sees that `yours` never changes anything, and treats it as a borrow of `mine`. So `let yours = mine` means "borrow" or "move" depending on what you do with `yours` further down. Neither one gives you a list with two names that can both change it. When you intend to give a value away, write `let yours = move mine`. That is always a move, and the next reader won't have to work it out.

## One move, whatever path is taken

{code in_a_loop}

{output in_a_loop}

The first time round, the list gets the sticker. The second time there is none left to give. The compiler sees that a line inside a loop can run more than once, and that is enough.

{quiz Explain it}
`days` is 3, so this title is never lent:

{code in_a_branch @main}

`blood check` refuses the last line with `use_after_move`. Why?

- `if` always moves the values it mentions. || Only `lent.push(move title)` moves anything.
- The compiler worked out that `days > 14` is true. || It doesn't work out the condition. If it did, it would accept this program.
* It checks every path, and on one of them `title` is gone. || The check does not look at the value of `days`. This program would be harmless, but the same code with another number would not be.
- `title` was moved into the `let days` line. || Nothing on that line refers to it.
{/quiz}

So a refusal does not always mean your program would have gone wrong. Sometimes it means the compiler can't tell. [Chapter 6](../06-fixing/) is about recognising which of the two you have in front of you.

## Maps own their keys and values

`Map<str, u64>` is Blood's dictionary, here from text to numbers. `insert` stores its two arguments, so it takes both by `move`. `lookup` gives back an `Option`, holding a copy of the value. `keys_view` lets you look at the keys one after another.

{code votes}

{output votes}

`v` is borrowed from `votes` for the length of the loop. The map wants to own its key, so it gets a clone. The alternative is to consume the list: `for v in move votes` hands you each vote to keep, and then `tally` would have to take `move votes`, and `main` could not print `votes.len()` afterwards. The clone is the price of keeping the list. `so_far + 1` is a number, so it needs nothing.

{quiz Choose a fix}
A colleague gets rid of an error by changing the signature to `fn tally(move votes: Vec<str>)` and calling `tally(move votes)`. What does that cost?

- Nothing. It is the same function without a clone. || It is a different promise. The caller loses the list.
* Every caller now has to give up its list or clone it first. || For `main` above, that means it can no longer print how many votes there were. Taking ownership is right for a function that keeps the value, and `tally` keeps only the counts.
- The function gets slower, because moving a list copies it. || A move leaves the values where they are, however long the list is.
- The map would then hold votes that had been given back. || Moving into the map is safe. The map becomes the owner.
{/quiz}

{deeper Change it: unpack a box}
Write `merge`, which puts every title from a box onto a shelf. The box is thrown away afterwards, so nothing should be cloned.

```blood
test "everything in the box ends up on the shelf" {
    let shelf: Vec<str> = ["Emma"]
    let box: Vec<str> = ["Dune", "Persuasion"]
    merge(mut shelf, move box)
    assert shelf == ["Emma", "Dune", "Persuasion"]
}
```

{hint Hint 1}
Take the signature from the call in the test. One parameter is changed and the other is given away.
{/hint}
{hint Hint 2}
`for title in box` would only lend you each title. You want a loop that gives them to you.
{/hint}
{solution}
{code merge @fn merge}
{/solution}
{/deeper}

{deeper Write it: words by length}
Write `by_length(words: Vec<str>) -> Map<u64, u64>`, which counts how many words have each length. The words `the cat sat down` give 3 for length 3 and 1 for length 4. Before you run it, decide whether you need `.clone()` anywhere, and why.

{hint}
It is `tally` with a different key. What type is the key now, and what does that type do when you hand it over?
{/hint}
{solution}
{code by_length}

The key is a `u64`. Numbers are copied, so there is nothing to clone.
{/solution}
{/deeper}
