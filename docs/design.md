# Blood tutorial: design and outline

Dec 31, 2026

This is the plan the course was built from, corrected where building it proved the plan wrong. The one part not built yet is marked as such. [Blood](https://github.com/anomalyco/blood) is made by the Blood project ([blood-lang.org](https://blood-lang.org/)). This is an independent course about it. The full list of sources is on the [About page](../about/), and [authoring.md](authoring.md) explains how to change a page.

## Who it is for

The reader can already program in Python or a similar language: variables, functions, lists, dictionaries, loops. They have never had to think about memory, and have not used Rust or C.

By the end they can:

- write, test and run a small command-line program in Blood on Windows or Linux
- predict when a value is borrowed, changed or moved, and say why the compiler objects
- fix an ownership error on purpose, instead of adding `.clone()` until it compiles
- read a function’s signature and tell what it can touch and how it can fail

A second reader has an AI agent write the Blood and has to decide whether to accept it. For them there is a plan for [a shorter path](#a-shorter-path-for-reviewing-an-agents-code) through the same chapters.

The tutorial does not record or score anyone. Quizzes are there because answering them helps people remember.

## What the research says to do

The two project papers tell us how to explain ownership and what to ask. They do not test long-term memory, so the retention techniques come from other research.

| Finding | What the tutorial does |
| --- | --- |
| Learners could say why Rust rejects a program but often not what would go wrong if it ran. Readers of a chapter that taught it scored 57%, against 48% before the change ([Crichton 2023](https://doi.org/10.1145/3622841)). | Every ownership rule comes with a step-by-step memory drawing of the damage it prevents. |
| The same chapter starts from a working program, then makes the smallest change that breaks it ([Crichton 2023](https://doi.org/10.1145/3622841)). | Examples come in pairs: one that runs, one that is a line away and fails, with the real compiler message. |
| Most readers who tried the Rust book stopped by the ownership chapter; 2% reached the end ([Crichton 2024](https://doi.org/10.1145/3649812)). | Ownership is split over four short chapters with an easier one in between. |
| “Why does this fail?” separates understanding from guessing better than “does this compile?” ([Crichton 2024](https://doi.org/10.1145/3649812)). | Questions ask why, or which fix is best. Wrong options are real misconceptions. |
| Habits from a known language often mislead: 276 of 450 sampled Stack Overflow posts showed it ([Shrestha 2020](https://par.nsf.gov//servlets/purl/10139116)). | Each chapter opens with the Python habit and says whether it still holds. |
| Recalling from memory (g = 0.50) and spacing reviews out (g = 0.74) both improve learning on average ([Yang 2021](https://doi.org/10.1037/bul0000309), [Latimier 2021](https://doi.org/10.1007/s10648-020-09572-8)). | Chapters start with recall questions on older chapters, and three mixed reviews are meant for later days. |
| Recall does little when people cannot answer and get no feedback ([Yan 2024](https://doi.org/10.1177/23727322231218906)). | Every question explains its answer, and early ones carry hints. |
| Labelled steps in worked examples went with higher quiz averages (48% against 41%); the difference in exam averages was not significant ([Margulieux 2020](https://link.springer.com/content/pdf/10.1186/s40594-020-00222-7.pdf)). | Worked fixes use the same named steps each time. |

The g values are average effects in standard deviations. They vary widely between studies, and none of those averages are specific to programming.

## Python habits that break in Blood

Blood’s behaviour below was checked by running small programs with Blood 0.0.26 on Linux. The habits are predictions from how Python works, not observations of learners.

| Python habit | What Blood does | Compiler or runtime code |
| --- | --- | --- |
| `b = a` gives a second name for the same list | If `b` then changes the list, it has moved, and using `a` again is refused. If `b` only reads, it borrows and both work. `move a` always moves | `use_after_move` |
| Any function can change a list it is given | Refused unless the parameter is marked `mut` | `cannot_mutate_immutable_borrow` |
| Nothing at the call shows that a list may change | The caller must write `mut` too: `add(mut a)` | `convention_mismatch` |
| Keep `first = names[0]`, then append to `names` | Refused while `first` is still used later | `live_view` |
| Append to a list while looping over it | Refused | `aliased_loop_source` |
| Return any part of a local string | A borrowed slice cannot leave the function | `view_escapes` |
| Integers grow without limit | Adding 1 to a `u8` of 255 stops the program | `integer_overflow` |
| Converting a number fails loudly or keeps its value | `to_u64()` on -4 silently gives 18446744073709551612 | none |
| Any function can print or read files | It must declare `needs { std.sys.Stdio }` | `service_wiring` |
| Exceptions pass up unseen | Each failure is handled or listed in `fails` | `unhandled_failure` |

Blood also refuses some harmless programs. Swapping `xs[0]` and `xs[1]` through two `mut` arguments fails with `aliased_call_arguments`, though the elements are different. Readers need to know that an error can mean “unsafe” or “safe, but the compiler can’t tell”, because the right fix differs.

## Chapter outline

Ten short chapters build towards one program: a word counter that reads a file. It is finished, and passes its tests.

| # | Chapter | New idea | Recalled from earlier |
| --- | --- | --- | --- |
| 0 | Set up and run | Install, `blood new`, `blood test`, `blood run` |  |
| 1 | Values and tests | Types, number limits, text, writing a test | Running a test (0) |
| 2 | Lending a value | Read borrows, and `mut` in both places | Number limits (1) |
| 3 | Shapes of data | Structs, enums, `match`, `Option` | `mut` at the call (2) |
| 4 | Giving a value away | Moves, `move`, `.clone()` | `match` (3), borrowing (2) |
| 5 | Looking inside a value | Views, and when a borrow ends | Moves (4) |
| 6 | Fixing ownership errors | Unsafe or just refused? Choosing a fix | All of 2, 4 and 5 |
| 7 | When things fail | `fails`, `?`, `??`, `catch` | `Option` (3), views (5) |
| 8 | Asking for services | `needs`, `provide`, a pretend file system | `fails` (7), `mut` (2) |
| 9 | Build the word counter | Putting it together | Everything |

Mixed reviews follow chapters 3, 6 and 9. Each suggests coming back the next day, a few days later and a week later. Those gaps are a judgement. The research supports spacing, but gives no single best schedule and shows no clear advantage for growing gaps over even ones.

### How a chapter runs

1. **Recall:** two or three questions on earlier chapters.
2. **Predict:** the Python habit, then a guess about what Blood will do.
3. **See it work:** a program that runs.
4. **Break it:** the smallest change that fails, with the real error.
5. **See why:** a memory drawing of what the rule prevents.
6. **Fix it:** name the owner, name who is borrowing, find the last use, choose the fix.
7. **Explain it:** two or three “why” questions, then a small task.

In chapter 5, this runs and prints `Ada`, then `2`:

```
let names: Vec<str> = Vec.new()
names.push("Ada")
let first = names[0]
std.sys.Stdio.write_out("$first\n")?
names.push("Grace")
std.sys.Stdio.write_out("${names.len()}\n")?
```

Moving the first `write_out` below `push("Grace")` makes the compiler refuse it: “cannot mutate or move `names` while view `first` borrows it”. The drawing then shows why. A growing list may move to new memory, leaving `first` pointing at the old place.

## A shorter path for reviewing an agent’s code

This part is a plan. None of it is on the website yet.

Some readers will rarely write Blood by hand. An AI agent writes it, and they decide whether to accept the result. They still need ownership. When an agent gets past a refusal, someone has to see whether the program still does what was asked, and the signature alone does not show that. What they need less of is writing code from an empty file.

So the full course stays the main route, and an optional path through the same chapters is added beside it. After the path, a reader can:

- say for each parameter whether a function reads it, changes it or takes it
- tell whether a repair to an ownership error kept the program’s meaning
- find failures that are hidden and services that are not needed

### The questions a reviewer asks

| Question | Where the answer is | Taught in |
| --- | --- | --- |
| Who owns it afterwards? | The signature. `move` on the parameter means the caller gives the value up. The call may not show it: `shelve(mut s, t)` moves `t` without saying `move` | 4 |
| Who can change it? | `mut`, in the signature and at the call | 2 |
| Does anything borrowed outlive its source? | The compiler refuses the cases it recognises. The question is for understanding the error and judging the repair | 5 |
| Does it still do what was asked? | The body and the tests. No signature answers this | 6 |

Chapter 6 already has four questions for repairing code: who owns it, who is borrowing it, where is the last use, and what did you want to happen. The reviewer’s list is for reading code that compiles. The page has to say how the two fit together, or readers will learn two lists that seem to compete.

### Shortcuts to look for

Each was tried in a small program with Blood 0.0.26. All of them compile. `blood lint` finds some, so a reviewer should run it first and spend their attention on the rest.

| Shortcut | What it does | `blood lint` |
| --- | --- | --- |
| `.clone()` for a function that only reads | Copies for nothing | Reports `needless_clone`, or `clone_in_loop` inside a loop. Silent when a function needlessly clones its own parameter |
| `.clone()`, then changing the copy | **The change is lost.** The program runs and gives the wrong answer | Silent |
| `mut` on a parameter that is only read | Every caller must write `mut`, and can no longer tell that the value is safe | Silent |
| `move` on a parameter that is only read | The caller loses the value, or clones it to keep it | Silent |
| `?? 0` where the failure mattered | Bad input turns into a believable number | Silent |
| A failure or service that is declared but never used | The signature asks for more than the function does | Reports `unused_fails` or `unused_needs`, as advice |

Long signatures need care. `?` does not deal with a failure, it passes it to the caller. `catch` and `??` deal with it on the spot. Passing it on is often right, because a function that cannot repair a failure should say so. A service cannot be dealt with on the spot at all: a helper that prints has to declare it. When a calculation asks for a service, the repair is to move the printing or reading out of it, as chapter 8 does.

### The path

| Chapters | What to do | What to leave out |
| --- | --- | --- |
| 0 and 1 | Install Blood, run a test, write a test | Number details, until needed |
| 2, 4 and 5 | Read them, with the memory drawings and the questions | The “change it” and “write it” tasks |
| 3, 7 and 8 | All of it, including the tasks | Nothing |
| 6 | “Unsafe, or only refused”, “When a clone is wrong, and when it is right”, and the three repairs | The longer writing task |
| Practice: splitting a bill | `requires` and `caps`, which limit what an agent’s code may do | Building the program |
| New: reviewing an agent’s changes | Six short changes, some good and some bad. Accept each or say what is wrong | |

The chapters are read in their usual order, since 3 uses `mut` from chapter 2, and 7 and 8 use everything before them. Chapter 6 stays in because it is the only one about judging a repair, which is the skill a reviewer needs most.

### How much practice is enough

No study we found answers this for Blood, or for people who supervise agents. Three results from nearby point in different directions:

- **Meeting errors seems to matter.** 52 programmers learned a Python library for about an hour, half of them with an AI assistant. Those with the assistant scored 17% lower on a quiz afterwards. The largest gap was in debugging, and they had met fewer errors along the way ([Shen and Tamkin 2026](https://arxiv.org/abs/2601.20245)).
- **Bad code is harder to judge than good code.** In a study of 86 Python programmers, 74% of judgements were right when an AI-written check was correct and 49% when it was wrong. They were about equally confident in both ([Kaufman and others 2026](https://arxiv.org/abs/2607.08885)).
- **Practice need not mean writing.** Putting given lines of code in order took less time than writing or fixing code, with similar learning (Ericson and others 2017, as reported by [Hou and others 2022](https://doi.org/10.1145/3501385.3543977)).

Our reading is to shorten the form of the practice before its content. The path keeps the errors and the repairs, but lets the reader choose between repairs instead of writing them. The review exercise must contain wrong code that compiles, and must not say how much of it there is.

The exercise also settles the dose for each reader. Someone who accepts a lost change should go back to chapters 4 to 6 in full. Someone who catches them all can stop. As everywhere in the course, nothing is recorded.

### What we would not claim

- That the shortcuts can be learned in minutes. Nobody has measured it.
- That Blood’s ownership is Rust’s. The main ideas carry over, but the notation and some rules differ.
- That agents make these mistakes in Blood often. We know that the mistakes are possible, not how common they are.

### What it would take

1. One new page with the path, the four questions and the table of shortcuts, linked from the home page and from “Why Blood?”.
2. One new exercise page with six changes, each run and checked like every other example.
3. A few lines on `blood lint` in chapter 6. The course does not mention it now.

The ten chapters otherwise stay as they are.

## Windows and Linux

Windows learners run Blood inside Linux, using WSL 2, Microsoft’s built-in way to run Linux on a Windows PC. Blood calls its own Windows version [experimental](https://github.com/anomalyco/blood/blob/HEAD/docs/windows-bootstrap.md). After setup, everyone uses the same commands and sees the same output, so later chapters need only one version.

|  | Linux | Windows 10 or 11 |
| --- | --- | --- |
| First step | None | Run `wsl --install`, restart, open Ubuntu |
| Then install | Clang 16 or newer, then Blood with `install.sh` | The same, inside Ubuntu |
| Older processors | Set `BLOOD_CPU=generic` | The same |
| Checked so far | Every setup step, on clean Ubuntu 24.04 and 26.04 | Not yet tried on a Windows PC |

If WSL 2 won’t start, the fallback is Ubuntu in a virtual machine app such as VirtualBox. Installing Blood directly on Windows stays in the chapter as an optional, untested route.

## Keeping it correct

- **One version.** Everything targets Blood 0.0.26. Blood promises [no backward compatibility before 1.0](https://github.com/anomalyco/blood/blob/HEAD/README.md), so moving to a newer version means re-running every example.
- **Every example is run.** Programs meant to work must pass. Programs meant to fail must fail with the error shown. `tools/verify.py` does this, and the pages take their output from its recordings.
- **The checker has gaps.** Blood’s authors say it [still accepts some unsafe programs](https://github.com/anomalyco/blood/blob/HEAD/.github/SECURITY.md). The tutorial will not claim that code is safe just because it compiles.
- **Memory drawings are made by hand.** The Rust book generates its drawings with a Rust-only tool. Ours are simplified, and the pages say so.

## Added later

- **Practice: splitting a bill.** A second program for after chapter 9. It adds `requires`, tests on random input and `caps`, which the ten chapters leave out.
- **Why Blood?** Compares the language with Python, Go and Rust, and weighs the case for code written by AI agents. It keeps apart what was tested here, what Blood's authors aim for, and what nobody has measured. The Rust example was checked with rustc 1.100.1 and the Go row with Go 1.27.5.

## Decisions made

- **Format.** Plain HTML pages, built from `src/` by a small Python script. mdBook and its quiz add-on were the first idea. The script replaced them because chapter 0 was already plain HTML, it lets every listing and message come from a file that has been run, and it needs nothing installed.
- **Order.** Written and read from chapter 0 on, since each chapter uses only what came before.
- **Final project.** The word counter. It needs every idea in the course and still fits on one page.
- **Numbers.** Chapters run from 0 to 9, so that the address of chapter 0 stays the same.

## Still to decide

- **The shorter path.** Whether to build it as described above, beside the full course. The other choices are to keep only the full course, or to make the shorter path the main route. We recommend building it as an option, because the evidence does not support cutting ownership practice for everyone.
