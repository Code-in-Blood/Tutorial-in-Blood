---
title: Looking inside a value
search: Views and borrow lifetimes in Blood
description: Views into lists, text and structs in Blood, how to find where a borrow ends, and why a view cannot outlive what it looks at.
lede: Taking one item out of a list to look at it does not copy it. It borrows the list, and the borrow lasts as long as you keep looking.
published: 2026-12-28
updated: 2026-12-31
summary: `let first = names[0]` copies nothing. It makes a view, a borrow with a name, which ends at the last line that uses it. Until then the list can't be changed (`live_view`). A function may return a view of something its caller owns, but not of a value it made itself (`view_escapes`). A view of one field leaves the other fields free, while a view of one element locks the whole list.
---
{recall From memory, before you open the answers}
After `shelve(mut shelf, move title)`, what is left in `title`? || Nothing, until you assign it a new value.
Why does `push` take the new item by `move`? || The list keeps the item, so it has to own it.
What can happen to a list's memory during a `push`? || If it is full, the values move to a larger piece and the old one is given back.
In a loop over `words`, `counts.insert(w.clone(), 1)` needs a clone but `counts.insert(w.len(), 1)` does not. Why? || `w` is borrowed text and the map wants to own its key. A number is simply copied.
{/recall}

If any chapter takes you two sittings, it will probably be this one. It has one new idea: a borrow can last longer than a function call. Take the first two sections slowly, because the rest follows from them.

## A borrow with a name

{code first_ok}

{output first_ok}

In Python, `first = names[0]` gives a second name to the text in the list. In Blood, `let first = names[0]` makes `first` a **view**: it looks at the element where it lies, inside the list. That is a read borrow like the ones in chapter 2, but it has a name, so it can stay around.

Now move one line. `first` is printed after the push instead of before it:

{code first_refused}

{output first_refused}

Before reading on, say to yourself what would go wrong if this ran. You have seen all the parts.

{figure view_grows}
The push may need more room. Then `"Ada"` moves with the rest of the list, and `first` is left looking at memory the list has given back.
{/figure}

{quiz Explain it}
Which line would do the damage if the compiler let this program run?

- `let first = names[0]` || At that moment the element is there and the view is good.
- `names.push("Grace")` || The push itself is an ordinary push, and the list is fine after it. The view has become useless, but nobody has looked through it yet.
* `write_out("$first\n")` || That is where the program reads through a view to memory it no longer has. If `first` were never used again, the push could hurt nobody.
- None of them. The compiler is being too careful. || Not here. Whether the list moves depends on how much room is left, so it may work today and fail with a longer list.
{/quiz}

## Where a borrow ends

The answer to that question is also the rule. A view matters only while somebody is still going to use it, so **a borrow ends at the last use of the view**, not at the end of the block or the function.

{figure view_lines}
The bar runs from the line that makes the view to the last line that uses it. A change to `names` may stand anywhere outside the bar. (`write_out` is short for the full name here.)
{/figure}

This gives you a way to read any `live_view` error. The message names the view. Find the last line that uses it, draw the bar, and see which change falls inside.

{quiz Draw the bar}
At which places could you insert `names.push("Grace")`? The `std.sys.Stdio.` in front of `write_out` is left out here to save space.

```blood
let first = names[0]            // 1
let n = first.len()             // 2
write_out("$n letters\n")?      // 3
write_out("goodbye\n")?         // 4
```

- Only after line 4, when everything is finished. || That is safe, but the borrow ended earlier. The compiler goes by the last use of `first`.
- Only after line 3, because `n` came from `first`. || `n` is a number, and numbers are copied. It has no connection to the list any more.
* Anywhere after line 2. || Line 2 is the last use of `first`. From there on nothing looks into the list.
- After line 1, because nothing is printed yet. || Line 2 still looks through `first`. Between lines 1 and 2 the view is in use.
{/quiz}

If the element is a number, there is nothing to keep an eye on. `let first = scores[0]` copies it:

{code number_copy}

{output number_copy}

## Views of text

A slice such as `line[0..4]` is a view as well. It looks at part of the text and copies nothing. A function can return one:

{code first_word}

{output first_word}

`line.find(" ")` gives the position of the first space, and `?? line.len()` covers a line without one. The result type is `view str`: text that somebody else owns. `first_word` borrowed `line` from `main`, so it can hand back a view of it, and `main` still has the `line` that the view looks at.

The borrow is passed on to the caller. In `main`, `word` is a view of `line`, even though a function call stands between them:

{code first_word_kept @main}

{output first_word_kept}

{quiz Read the signature}
You can't see the body of `fn title_of(b: Book) -> view str`. What do you know after `let t = title_of(book)`?

- `t` is mine to change and keep. || That would be `-> str`. A `view str` is only on loan.
* While I still use `t`, I can't change the part of `book` it looks at. || The word `view` in the result says so. The compiler works out which part that is.
- `book` has been moved into the function. || The parameter is a plain `b: Book`, which only reads.
- `t` is good only until the end of the line. || You can use it for as long as you like, provided what it looks at stays unchanged for that long.
{/quiz}

If the caller needs a word that will last, return owned text. The type changes to `str`, and `.clone()` makes the copy:

{code first_word_owned}

{output first_word_owned}

Both versions are useful. The first costs nothing and ties the caller down. The second costs a small copy and leaves the caller free.

One warning about types: writing `-> str` alone does not make the text independent. If you leave out `.clone()`, Blood 0.0.26 accepts the function and still treats the result as a view of `line`, so the caller gets the same `live_view` refusal. What counts is what the function returns, so look for the copy and not only at the type.

## A view of something that is gone

{code escape}

{output escape}

`full` is created inside `initial` and belongs to it. When the function returns, `full` is finished, and its memory is given back.

{figure escape}
In `first_word`, the owner was the caller, which was still there afterwards. Here the owner is the function that has just ended.
{/figure}

There is no order of lines that would save this. The result has to own its text: return `str`, and end with `full[0..1].clone()`.

{quiz Explain it}
`first_word` may return a view and `initial` may not. What makes the difference?

- `first_word` returns more than one letter. || The length of a view plays no part.
- `initial` has two parameters. || A function with two borrowed parameters may return a view of either.
* `first_word` looks at text the caller owns. `initial` looks at text that it made itself. || A view is good only while its owner exists. Ask who owns the text once the function has returned.
- `initial` forgot to give the text back with `move`. || Returning `full` itself would work, since that passes on ownership. A view of `full` can't be rescued by `move`.
{/quiz}

## How much is borrowed

A view of one field leaves the other fields free:

{code field}

{output field}

`title` looks at `book.title`, and the program writes to `book.read`. The two don't overlap, and the compiler can see it from the field names.

With list elements it is less precise:

{code element_locked @main}

{output element_locked}

{figure element_lines}
Changing the second book moves nothing, and `first` would still be good. The compiler does not follow which element a view belongs to, so the whole list counts as borrowed.
{/figure}

This program was harmless, and it is refused all the same. The next chapter deals with cases like this.

{predict private_copy | Predict the output}
This one compiles, and it catches people. `b` starts as a view of the first book.

{code private_copy @main}

- 30 30\n45 || That is what Python does, where `b` and `books[0]` are the same object. In Blood, assigning to `b.read` writes to a copy that belongs to `b`.
- 0 0\n45 || The assignment does take effect, but only on `b`.
{/predict}

Assigning to a field of `b` gives you a private copy of that field and leaves the list alone, and there is no message about it. To change an element, write through the list: `books[0].read = 45`, or use `for b in mut books`.

## Taking text apart

`std.text.split_views` cuts text at a separator and gives you a `Vec<view str>`, a list of views into the original. No text is copied.

{code split}

{output split}

There are two spaces between `me` and `Ishmael`, so there is an empty piece between them. That matters when you count words.

`long` is a `Vec<str>`, and a `Vec<str>` owns its texts. Pushing the view itself is refused:

{code split_kept @main}

{output split_kept}

The message suggests `.clone()`. For a value whose type is spelled `view str`, that copies only the view. The method that turns a view into owned text is `.to_owned()`, as in the working version above. Everywhere else, `.clone()` is what you want.

{deeper Write it: the longest word itself}
Write `longest(words: Vec<str>) -> view str`, which gives the word and not its position, and an empty text for an empty list. Then add a push after the call in your test, in a place where it is allowed.

{hint Hint 1}
Keep the best word so far as a view: `let best: view str = ""`. Assigning another word to it makes it look somewhere else.
{/hint}
{hint Hint 2}
Whose words are they? If the caller owns them, returning a view is fine.
{/hint}
{solution}
{code longest}

`assert longest(words) == ...` uses the view on the spot, so the borrow is over by the end of the line and the push can follow.
{/solution}
{/deeper}

{deeper Write it: the last word}
Write `last_word(line: str) -> str`, which gives the last word of a line as text the caller owns. Ignore spaces at the end. Test that the caller can change `line` while still holding the word.

{hint}
Loop over `split_views`, skip empty pieces, and remember the last one you saw. Copy once, at the very end.
{/hint}
{solution}
{code last_word}

Copying inside the loop would work too, but it would copy every word and throw away all except one.
{/solution}
{/deeper}
