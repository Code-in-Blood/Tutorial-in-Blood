---
title: Shapes of data
search: Structs, enums, match and Option in Blood
description: Structs, methods, enums, match and Option in Blood, and how they replace dictionaries, status strings and None.
lede: Where Python code often passes around a dictionary, a status string or None, Blood code usually defines a type.
published: 2026-12-28
updated: 2026-12-31
summary: A `struct` is a fixed set of named fields. An `enum` lists the possible cases, each with its own data, and `match` must cover them all. Blood has no `None` for ordinary values: something that may be missing has the type `Option`, opened with `match`, `if x is .Some(v)` or `??`. Put `@derive(Eq, Show)` above a type to compare and print it.
---
{recall From memory, before you open the answers}
Which two places need the word `mut` when a function changes its argument? || The parameter in the signature, and the argument at the call.
When can you leave `mut` out at the call? || When the value stands before a dot, as in `scores.push(4)`.
Why can't you push to a list while looping over it? || The push may move the list to new memory, and the loop would go on reading the old place.
Which subtraction can stop a program? || Any `u64` subtraction whose answer would be below zero.
{/recall}

This chapter has more to type and less to puzzle over than the last one. The borrowing rules stay exactly as they were.

## Structs

A struct is a fixed set of named fields, much like a Python dataclass.

{code book}

{output book}

`Book.left` takes a `Book` as its first parameter, so you can call it as `book.left()`. That is all a method is. There is no `self`; you name the parameter and say how it is borrowed. `left` only reads. `read_more` changes a field, so it needs `mut`, and because `book` stands before the dot you don't repeat it at the call.

`std.num.min` gives the smaller of two numbers. Without it the second call would record 600 pages read, and `left` would trap.

Every field must have a value from the start:

{code missing_field @main}

{output missing_field}

Python would let you forget `read` and tell you later, wherever the program first asked for it.

## Enums

A book is waiting, or being read, or finished. A page number makes sense only for one of the three. An **enum** lists the possibilities, and each can carry its own data:

{code status}

{output status}

`match` looks at which variant it was given and takes the matching arm. In `.Reading { page }`, the arm also gets the page number, under that name. A leading dot is enough where the type is known; the full name is `Status.Finished`.

In Python you might have used the text `"reading"` and a separate `page` that is `None` most of the time. Then nothing stops a finished book from having a current page, or a typo from creating a fourth status. With the enum, neither can be written down.

The larger benefit comes when the program grows. Add a variant and leave `describe` as it was:

{code status_missing @enum Status..fn describe}

{output status_missing}

A `match` must cover every variant. When you add one, the compiler takes you to each place that has to think about it.

An arm can have a condition, `..` skips the fields you don't need, and `_` matches anything that is left:

{predict guards | Trace it}
The arms are tried from top to bottom. What does this print?

{code guards}

- hooked\nidle\nearly || Look at the edge. The condition is `page < 200`, and the first page is exactly 200.
- nearly there\nidle\nnearly there || For page 49, start at the top: `page < 50` is true, so the first arm is taken.
{/predict}

{quiz Choose}
`mood` ends with `_ => "idle"`. If someone adds the variant `Abandoned { page: u64 }`, what happens in `mood`?

- `blood check` refuses it, as it did with `describe`. || `describe` named every variant and had no `_`. Here `_` already covers anything new.
* It compiles, and an abandoned book is "idle". || That may even be right, but nobody was asked. `_` trades the compiler's reminder for a shorter `match`, so use it when any future variant really should be treated alike.
- It compiles, and an abandoned book on page 12 is "early". || The first two arms name `.Reading`. A different variant doesn't match them, even though it has a page.
- It traps when it meets an abandoned book. || `match` always has an arm to take. That is what the check makes sure of.
{/quiz}

## Option: a value that may be missing

`None` can turn up in Python wherever a value can, and you find out when `.something` fails on it. Blood has no such value. A function that may have nothing to give says so in its type: `Option<u64>` is an enum with two variants, `.Some`, which holds a `u64`, and `.None`.

{code find}

{output find}

`main` shows three ways to open an `Option`. `match` handles both cases. `if ... is .Some(i)` handles only the case where there is something, and names it. `??` gives a value to use in place of `.None`.

What you can't do is forget that it might be empty:

{code option_as_number @main}

{output option_as_number}

{quiz Explain it}
`"Emma"` is in the list, so `position` would certainly find it. Why is the program still refused?

- The compiler ran `position` and got `.None`. || Checking never runs your functions.
- `position` should return `u64`, since it returns `i`. || It returns `.Some(i)`, and it needs a way to say "not found". A plain `u64` has none.
* The check goes by the signature, and `Option<u64>` is not a `u64`. || What the function would do with this particular list plays no part. The type says "maybe a number", and `titles[i]` needs a number.
- `i` must not have the same name as the loop variable in `position`. || Names inside one function have nothing to do with names inside another.
{/quiz}

Python's `str.find` returns -1 for "not found", and `text[-1]` is a valid position, so a forgotten check picks out the last letter. With `Option` that mistake does not compile.

## Comparing and printing your own types

{code no_eq @test}

{output no_eq}

`==` is not automatic for new types. The hint has the fix: `@derive(Eq, Show)` above the type asks the compiler to write the comparison (`Eq`) and the text form (`Show`), which a failed `assert` uses to print both sides. In your own types you will want both whenever you test them.

Here everything in this chapter works together, with the status inside the book:

{code shelf}

{quiz Follow the borrow}
`Book.page` reads the status with a `match` and does not write `mut` anywhere. What tells you that `b.page()` leaves the book alone?

- Nothing does. You would have to read its body. || Reading the body would work, but the signature has already told you.
* The parameter is `b: Book`, without `mut`, so its body can't change the book. || The same promise as in chapter 2. It holds for structs and all their fields.
- `match` always works on a copy. || It looks at the value you give it. The promise comes from the parameter.
- `page` returns an `Option`. || What a function returns says nothing about what it does to its arguments.
{/quiz}

{try Write it: the longest word, again}
In chapter 1, `longest_len` gave 0 for an empty list, which could also mean a list of empty words. Write `longest(words: Vec<str>) -> Option<u64>`. It gives the position of the longest word, the first one if several are equally long, and `.None` for an empty list. Write the tests first.

{hint Hint 1}
Keep the best position so far. Before you have looked at any word there isn't one, so what type should that variable have?
{/hint}
{hint Hint 2}
Start with `let best: Option<u64> = .None` and loop over `0..words.len()`. For each word, `match best`: with `.None` this word is the best so far; with `.Some(b)` compare `words[i].len()` with `words[b].len()`.
{/hint}
{solution}
{code longest_index}

"The first one if several are equally long" is decided by `>`. With `>=` the last one would win, and the second assertion would fail.
{/solution}
{/try}

[Review A](../../reviews/a/) mixes questions from chapters 0 to 3. It works best if you leave it until tomorrow.
