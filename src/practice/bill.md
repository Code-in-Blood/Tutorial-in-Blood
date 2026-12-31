---
title: Splitting a bill
search: Property tests and requires in Blood: splitting a bill
description: A small tested Blood program that splits a bill, with requires rules, tests on random input and limits on what a package may use.
lede: A second complete program, shorter than the word counter. It brings three new things: rules for arguments, tests that make up their own input, and a list of what the program may touch.
published: 2026-12-29
updated: 2026-12-31
---
{recall From memory, before you open the answers}
What does `7 % 3` give, and what does `7 / 3` give when both are `u64`? || 1 and 2. Division of whole numbers drops the rest.
Which tests need `provide { std.sys.MemFs }`? || Those that call something with `std.sys.Fs` in its `needs`.
A `catch` ends with `_ => ?`. What does that do? || It passes on every failure that no arm above it has named.
{/recall}

Four friends share a bill of 21.49. That doesn't divide by four, so somebody has to pay a cent more. The program reads the amounts from `bill.txt`, one per line and in cents, and prints what each person pays.

With a `bill.txt` that holds `1250` and `899`, it prints:

{output bill}

## The program

{code bill @pub fn shares..main}

You can read almost all of this. Lines that start with `///` describe the function below them. `total / people` is what everyone pays, and `extra` is the number of cents left over. The first `extra` people pay one cent more: the `if` gives 1 or 0, and that is added.

Money is counted in cents because an `f64` can't hold most amounts exactly. `0.1 + 0.2` is not quite `0.3`, in Python as in Blood.

{quiz Read the signatures}
Which function could you call in a test with nothing but plain values, without a `provide`?

- `read_total`, because it only gives back a number. || It reads a file to get that number, and `needs { std.sys.Fs }` says so.
* `shares`, because it has no `needs`. || Its result depends on its two arguments and on nothing else.
- Both, as long as `bill.txt` exists. || A test that depends on a file on your disk still has to provide the file system.
- Neither, because both belong to a program that uses files. || What a function needs is decided by its own body and by what it calls.
{/quiz}

## A rule for the arguments

Nobody can split a bill between zero people. `requires people > 0` makes that part of the signature: whoever calls `shares` must see to it. If the compiler can already tell that a call breaks the rule, it refuses the program:

{code nobody @main}

{output nobody}

Often it can't tell. Here the number comes from the length of a list:

{code nobody_yet @main}

{output nobody_yet}

This passes `blood check` and then traps. The rule is checked again on each call, and the message names the caller, because that is where the mistake is.

{quiz Rule or failure?}
Without `requires`, the division would trap anyway when `people` is 0. What does the rule add?

- Nothing. It is a comment that the compiler ignores. || It is checked, as you have just seen: before running where possible, and otherwise on each call.
* It tells the caller what is expected, and the blame falls on the call and not on a line inside `shares`. || Whoever reads the signature knows the rule without looking for the division.
- It turns the trap into a failure that the caller can `catch`. || It is still a trap. If zero people were something to expect, `fails` would be the right choice.
- It proves that `shares` is never called with 0. || The authors of Blood say themselves that these rules are checked while the program runs and are not proofs.
{/quiz}

## A test that makes up its own input

Suppose the program had been written without the extra cent:

{code lossy @pub fn shares..test "no cent}

The first test picks 900 cents and 3 people, and passes. The mistake doesn't show, because 900 divides by 3. You would have to think of a better example.

The second test doesn't use an example. It states something that must hold for every bill: the shares add up to the total. `random.pick(100_000)` gives a number from 0 to 99,999, and `random.pick(20) + 1` gives 1 to 20 people. Because of the two parameters, `blood test` runs it eight times with different numbers:

{output lossy first=9}

The first assertion line has the two sums, 22460 and 22465, so five cents went missing. The numbers at the end of `original` are what was picked: 22465 cents, and 19, which makes 20 people. That is an awkward example to think about, so Blood looks for a smaller one that also fails. Under `reduced` it has found 1 and 1.

{quiz Read the small case}
What does the reduced case, with 1 and 1 picked, stand for?

- One cent for one person || `people` is what was picked plus 1. One cent for one person would be split correctly.
* One cent for two people, who pay nothing each || `1 / 2` is 0, so both shares are 0 and the cent is gone. You can see the whole mistake in your head.
- The test failed once, in run 1 || The picked numbers come last. The first 1 is the seed, which chooses the numbers.
- A bill of 1.01 || The two numbers were picked one after the other, for two different variables.
{/quiz}

Such a test is only as good as the statement in it. "The shares add up" would also hold if one person paid everything.

{try Write it: a fair split}
Add a test that rules out the unfair split: nobody pays over a cent more than anyone else.

{hint}
Compare every share with every other one. Two loops over the same list are fine, since both only read.
{/hint}
{solution}
{code fair @test}

`a - b <= 1` would be a mistake here. When `a` is smaller than `b`, the subtraction traps.
{/solution}
{/try}

This kind of test suits any pair of functions that undo each other. You have written such a pair: `clock` in chapter 1 turns minutes into `"2:05"`, and `parse_minutes` in chapter 7 turns the text back.

{code round_trip @test}

## What the whole program may touch

`package.blood`, next to your `main.blood`, can limit the services of the entire package. For this program it says:

```
Package {
    name: "hello"
    version: "0.1.0"
    entry: "hello.main"
    caps: [.Fs, .Stdio]
}
```

`caps` is short for capabilities. The program may use files and the terminal, and nothing else. Take out `.Fs`, and it is refused:

{output no_fs}

This helps when code comes from someone else, or from an AI assistant. You can see in one line whether the program could reach the network. It has limits. Whoever can edit `package.blood` can also change the list, and Blood's [security notes](https://github.com/anomalyco/blood/blob/v0.0.26/.github/SECURITY.md#what-blood-does-and-doesnt-protect) name further ones.

## Your turn

{try Change it: any number of people}
The program always splits between four. Let the user give the number: `blood run -- 3`. Explain what is wrong when the argument is missing, is not a number, or is 0, and end with status 2. The rule of `shares` must never be broken, whatever the user types.

{hint Hint 1}
Put the decision into a function without `needs`, so that you can test it. It takes a text, and it may have no number to give.
{/hint}
{hint Hint 2}
`fn people_in(text: str) -> Option<u64>`. A text that is no number and the number 0 can be treated alike.
{/hint}
{solution}
{code party @fn people_in..main}

{output party}

{output party_zero}

`requires` is for mistakes in the program. What a user types is something to expect, so it is checked before `shares` is called.
{/solution}
{/try}

The [whole program](examples/bill.blood) also tests the reading of the file. One of those tests feeds it `12.50` and makes sure that the result is a failure and not a wrong total.
