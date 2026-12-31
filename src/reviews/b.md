---
title: Chapters 2 to 6
search: Blood exercises: ownership, moves and views
description: Mixed practice on borrowing, moves, views and fixing ownership errors in Blood.
lede: Lending, giving and looking, mixed together. The first question each time is which of the three you have in front of you.
published: 2026-12-28
updated: 2026-12-31
---
As before: tomorrow, a few days later, and after about a week.

{recall}
What makes a plain `let b = a` a move, and what makes it a borrow? || It moves if `b` is used to change the value, and borrows if `b` only reads. `let b = move a` always moves.
What do the four questions ask? || Who owns it, who is borrowing it, where the last use is, and what you wanted to happen.
What is the difference between `.clone()` and `.to_owned()`? || `.to_owned()` turns something spelled `view str` into owned text. For everything else you copy with `.clone()`.
What is a `u64` that is taken out of a list: a view or a copy? || A copy. Numbers have no memory of their own to give back.
{/recall}

## A log

{predict trace | Trace it}
`note` is used twice. Mark where it is cloned and where it moves.

{code trace}

- opened! 2 opened! || The first call got a clone made before `push("ed")`, so it still says `open`.
- open! 2 opened || `stamp` adds `!` to whatever text it is given, in both calls.
- open 2 opened! || `stamp` adds `!` to the clone before it stores it.
{/predict}

## Three refusals

For each program, decide first whether it was unsafe or only refused.

{quiz The badge}
{code badge @fn badge}

{output badge}

Which statement is right?

- Only refused. `text` is still there when `main` prints it. || `text` belongs to `badge` and is finished when `badge` returns.
* Unsafe. Return `str`, and give back the text itself. || The owner is gone before the last use. Handing over the whole value makes the caller the owner.
- Unsafe. Write `move name` in the signature. || The view looks at `text`, not at `name`. Owning `name` changes nothing about that.
- Only refused. Return `text[0..1]`, which is shorter. || A short view of something that is gone is no better than a long one.
{/quiz}

{quiz The playlist}
{code playlist @main}

`most_played(songs)` gives a `view str`, the title of the song with the most plays.

{output playlist}

You want the title as it was before the new song came in, and the new number of songs. Which repair fits?

- Call `most_played` after the push. || Often the right idea, but this function lets the later song win a tie. If the new song came in with 3 plays, you would get a different title. You wanted the one from before.
- Change `songs` to `mut songs` in the call. || `most_played` only reads. Asking for more access doesn't make the view last longer.
* `let top = most_played(songs).to_owned()` || You want a value from an earlier moment that outlasts a change. That is what a separate copy is for.
- `let top = move most_played(songs)` || The function returned a view, not an owner. There is nothing there to move.
{/quiz}

{quiz The table}
{code guests}

{output guests}

The message suggests cloning `guest` before the move. What else would work here?

- Nothing. After a move, a clone is always needed. || Look at who owns the name now, and whether you can look at it there.
- Print `guest` before calling `seat`, and leave everything else. || That line also prints how many others are at the table, and before the call Ada isn't there yet. `table.len() - 1` would trap on the empty list.
* Look at the name where it is now: `table[table.len() - 1]`. || The list owns the text, and a view of the last element is enough for printing.
- Remove `move` from the signature of `seat`. || `seat` stores the name in the list, so it needs to own it. `push` would then be refused.
{/quiz}

{deeper Write it: a small library}
Write a struct `Library` that owns a `Vec<Book>`, where each `Book` has a title and a number of loans. Give it three methods:

- `add` puts in a book with a given title and no loans.
- `lend` adds one loan to the book with a given title, and says whether there was such a book.
- `favourite` gives the title that was lent most often, or an empty text if nothing has been lent. It should copy nothing.

Decide on the signatures first. Each of the three borrows the library in the way it needs, and the three titles are not all handled alike.

{hint Hint 1}
Which method keeps the title it is given? Which only compares it?
{/hint}
{hint Hint 2}
`lend` changes a book where it lies in the list. Remember what happens when you write `let b = lib.books[i]` and assign to a field of `b`.
{/hint}
{hint Hint 3}
Use `for b in mut lib.books` for `lend`. For `favourite`, keep a `view str` and the number of loans that goes with it.
{/hint}
{solution}
{code library}

In the test, `lib.add("Persuasion")` may come after `favourite`, because the view was used up in the `assert` before it.
{/solution}
{/deeper}
