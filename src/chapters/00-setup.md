---
title: Set up Blood and run your first program
search: Install the Blood programming language and run a first program
description: Install Blood 0.0.26 on Linux, or on Windows through WSL 2, then create, test and run a first program and read two kinds of error.
lede: Python reads your file and starts running it. Blood checks your file first, then builds a separate program, then runs that.
published: 2026-12-28
updated: 2026-12-31
summary: Install Clang 16 or later and Blood 0.0.26 on Linux, or on Windows inside WSL 2. `blood new hello` makes a project. `blood check` looks for mistakes in all the code without running it, `blood test` runs the tests, and `blood run` starts `main`. `blood run` does not run tests and ignores mistakes in functions that `main` never uses.
---
Each `blood` command goes a different distance along that path. Pick one to see how far it gets.

<div class="row" id="commands" role="group" aria-label="Choose a command"><button type="button" aria-pressed="false" data-reach="2" data-end="Nothing runs" data-out="ok: check">blood check</button><button type="button" aria-pressed="false" data-reach="4" data-end="Your tests run" data-out="ok listed=0 picked=1 executed=1 passed=1 failed=0 skipped=0 refused=0">blood test</button><button type="button" aria-pressed="true" data-reach="4" data-end="main runs" data-out="hello from hello">blood run</button></div>
<ol class="steps" id="steps"><li class="on"><b>Your file</b><span><code>main.blood</code>, the text you wrote</span></li><li class="on"><b>Check</b><span>Blood looks for mistakes</span></li><li class="on"><b>Build</b><span>Clang makes a program</span></li><li class="on"><b>Start</b><span>main runs</span></li></ol>
<figure class="term" aria-label="What the command prints"><pre id="steps-out" aria-live="polite">$ blood run
hello from hello</pre></figure>

By the end of this chapter you will have installed Blood, created a project, tested it and run it. You will also have read two error messages and decided what to change.

**Blood is very new.** It is an early pre-alpha language, and new versions can break old code. This tutorial uses version 0.0.26 throughout, so install that one even if a newer one exists.

## Install it

Blood uses another tool, Clang, to turn checked code into a program your computer can run. That is why there are two things to install.

<div class="row" id="os" role="group" aria-label="Your operating system" hidden><button type="button" data-os="linux" aria-pressed="true">Linux</button><button type="button" data-os="windows" aria-pressed="false">Windows</button></div>

<div class="windows-only">

### Windows: turn on Linux first

Blood calls its own Windows version experimental, so run Blood inside Linux instead. Windows can run a small Linux system in a window beside your other programs, using a Microsoft tool called WSL 2. From then on you follow the same steps as Linux users.

The Ubuntu steps below work on a clean Ubuntu system. Nobody has tried them inside WSL on a Windows PC for this tutorial. If something differs, copy the exact message.

You need Windows 11, or Windows 10 version 2004 or later. Right-click PowerShell in the Start menu, choose **Run as administrator**, then run:

```copy
wsl --install
```

Restart the computer. Open **Ubuntu** from the Start menu and choose a username and password when it asks. The password stays invisible while you type it.

Type everything from here on in the Ubuntu window, not in PowerShell. Come back to Ubuntu in the Start menu whenever you want to use Blood.

{hint If Ubuntu will not start}
Error `0x80370102` usually means that virtualization is turned off. Turn it on in your computer's BIOS or UEFI settings, usually under the processor options. [Microsoft's WSL help](https://learn.microsoft.com/windows/wsl/troubleshooting) has the details.

If WSL still won't work, install Ubuntu in a virtual machine app such as VirtualBox and follow the same steps there. That takes longer to set up, and usually needs virtualization turned on too.
{/hint}

{optional Blood on Windows without Linux (experimental and untested)}
These steps come from Blood's Windows guide and installer. Nobody has tried them for this tutorial. You need 64-bit Windows 10 or 11 on an Intel or AMD processor. Open PowerShell from the Start menu and install Clang:

```copy
winget install LLVM.LLVM
```

Blood also needs the Windows libraries that come with Microsoft's C++ build tools. It is a large download, and Windows may ask for permission.

```copy
winget install Microsoft.VisualStudio.2022.BuildTools --override "--quiet --wait --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
```

Close PowerShell, open a new window, then download and run the Blood installer:

```copy
Invoke-WebRequest https://raw.githubusercontent.com/anomalyco/blood/v0.0.26/tools/install/install.ps1 -OutFile install.ps1
powershell -ExecutionPolicy Bypass -File install.ps1 -Version 0.0.26
```

`-ExecutionPolicy Bypass` lets this one script run. It does not change your computer's settings. The installer ends with a list of the tools it found. Every `[warn]` line except the one for `LLVM-C.dll` names something still missing.

Open a new PowerShell window again and run `blood --version`. You should see a line that starts with `blood 0.0.26`.
{/optional}

</div>

### Install Clang and check its version

These steps were tested from start to finish on clean copies of Ubuntu 24.04 and 26.04, on a 64-bit Intel processor.

```copy
sudo apt update
sudo apt install -y clang lld curl
clang --version
```

The version must be 16 or higher. If yours is older, get a newer one from [apt.llvm.org](https://apt.llvm.org). On Fedora use `sudo dnf install clang lld curl`, and on Arch `sudo pacman -S clang lld curl`. The Fedora and Arch commands have not been tested for this tutorial.

### Download and run the Blood installer

```copy
curl -fsSL https://raw.githubusercontent.com/anomalyco/blood/v0.0.26/tools/install/install.sh -o install.sh
sh install.sh --version 0.0.26
```

### Let your terminal find Blood

```copy
echo 'export PATH="$HOME/.blood/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
blood --version
```

You should see a line that starts with `blood 0.0.26`. These lines are for the Bash shell. If you use Zsh, write `~/.zshrc` in both places.

## Make a project and run it

Type these in your Linux terminal. On Windows, that is the Ubuntu window.

```copy
blood new hello
cd hello
blood test
blood run
```

The last two commands should print this:

{output hello_test}

{output hello}

In the line from `blood test`, look for `passed=1` and `failed=0`. You can ignore the other numbers for now.

Open `main.blood` in any text editor. `blood new` wrote it for you.

<p class="windows-only">On Windows, run <code>explorer.exe .</code> in the Ubuntu window, with the space and the dot. The project folder opens in File Explorer, and you can edit the file with Notepad.</p>

{code hello}

<dl class="words">
<dt><code>fn greet() -> str</code></dt><dd>Like <code>def greet() -> str:</code> in Python, but Blood enforces the type.</dd>
<dt><code>"hello from hello\n"</code></dt><dd>The last value in a function is its result, so there is no <code>return</code>. The <code>\n</code> ends the line, because <code>write_out</code> does not add one as <code>print</code> does.</dd>
<dt><code>pub fn main()</code></dt><dd><code>blood run</code> starts here. <code>pub</code> marks a function as meant for use from other files. In a program of one file it changes nothing.</dd>
<dt><code>test "greets"</code></dt><dd><code>blood test</code> runs this. It lives beside the code it checks.</dd>
<dt><code>needs</code>, <code>fails</code> and <code>?</code></dt><dd>These say that <code>main</code> uses the terminal, and that writing to it can fail. Copy them as they are until chapters 7 and 8.</dd>
</dl>

## Break it on purpose

In `greet`, change the text to `"hello, Ada\n"`. Leave the test alone and save the file. Before you run anything, make a guess.

{quiz Make a guess}
What will `blood test` and `blood run` do now?

- Both work, because the test gets its text from `greet`. || The test calls `greet`, but it compares the result with its own copy of the old text. That copy did not change.
* The test fails, but the program still runs and prints the new greeting. || `blood run` does not run your tests. The program is valid, so it runs. Only the test notices that the greeting changed.
- Both fail, because Blood checks everything before running. || Blood checks that the code makes sense, and it does. A test that disagrees with your code is found only when the test runs.
- Neither notices, because only text changed. || The test compares the exact text, so any change to it matters.
{/quiz}

Now run both commands and compare. The test prints this:

{output changed}

Read a failure in this order:

1. **Find the place.** `main.blood:12` means line 12 of that file.
2. **Compare the two sides.** The left is what `greet` gave. The right is what the test expected.
3. **Decide which side is wrong.** You wanted the new greeting, so the test is out of date.
4. **Change one thing and run it again.**

Here that means changing the text in the test to `"hello, Ada\n"` too. Run `blood test` until you see `passed=1` again.

{quiz Explain it}
The program ran correctly, yet the test failed. Why?

- The new greeting contains a mistake. || Nothing is wrong with the greeting. It is what you meant to write.
- Tests always fail after you edit a function. || They fail only when the result no longer matches. A change that keeps the same result would pass.
* The code and the test disagreed about what the greeting should be. || A failed test reports a disagreement. It can't tell you which side is right, so that decision is yours.
- `blood test` was still using the old version of `greet`. || The left side of the message shows the new greeting, so it did use your new code.
{/quiz}

## A mistake Blood catches before running

In `main`, misspell `greet()` as `gret()`, then run `blood check`:

{output misspelled}

The same steps work here. The place is line 8, character 29. "Not bound" means that nothing has that name. Put the `e` back when you are done.

{quiz Compare with Python}
In Python, a misspelled name inside a function causes an error only when that line runs. Why does Blood report it sooner?

- Blood runs every function once to try it. || Nothing has run at this point. `blood check` never starts your program.
* Blood works out what each name refers to before it runs anything. || It looks up every name while reading the file, so a name that refers to nothing is caught even in a function you never call.
- Blood only looks at `main`, and the mistake was there. || The same misspelling in an unused function is reported too.
- Clang found the mistake while building. || Clang comes later. `blood check` finds this mistake without using Clang.
{/quiz}

`blood check` is also the most thorough of the three commands. This program has a function that promises a number and gives text, but nothing calls it:

{code unused_mistake}

`blood run` prints `still runs` and says nothing about the mistake, because it only looks at what `main` uses. `blood check` looks at everything:

{output unused_mistake}

So run `blood check` before you call a program finished, even when it already runs.

{quiz Find the cause}
`blood --version` works, but `blood run` says "no Blood workspace or package found". What is the best fix?

- Install Blood again. || Blood answered both times, so it is installed.
- Install Clang. || Without Clang, the message would say "could not start clang".
- Fix the code in `main.blood`. || Blood has not found your project, so it has not read that file yet.
* Move into the project folder with `cd hello`. || Blood looks for `package.blood` in the folder you are in. `blood new` put that file inside `hello`.
{/quiz}

{try Try it without instructions}
Add a second function, `goodbye`, that gives `"bye, Ada\n"`. Make the program print it after the greeting, and write a test for it. You are done when `blood test` says `passed=2` and `blood run` prints both lines.

{hint}
You need three additions: a function shaped like `greet`, a second `write_out` line in `main`, and a test shaped like `"greets"`.
{/hint}
{solution}
{code solution}
{/solution}
{/try}

## Come back tomorrow

Pulling an answer out of your head helps you keep it, more than reading it again does. Say each answer aloud or write it down before you open it. Chapter 1 will start with questions like these.

{recall}
Which command looks for mistakes without running anything? || `blood check`. It also looks at functions that your program never uses.
Does `blood run` run your tests? || No. A program can run while its tests fail, so use `blood test` as well.
How does a Blood function give back a result without the word `return`? || The last value in the function is its result.
What do you look at first in an error message? || The place: the file name and line number. Then compare what happened with what was expected.
Why does Blood need Clang? || Clang turns the checked code into a program your computer can run.
{/recall}

## If something goes wrong

<dl class="words">
<dt>The terminal can't find <code>blood</code></dt><dd>Open a new terminal window. If that does not help, repeat the last install step. On Windows, check that you are in the Ubuntu window and not PowerShell.</dd>
<dt><code>could not start clang</code></dt><dd>Clang is missing or can't be found. Install it, then open a new terminal.</dd>
<dt><code>no Blood workspace or package found</code></dt><dd>You are in the wrong folder. Use <code>cd hello</code> to enter the project.</dd>
<dt>The program stops at once on an older computer</dt><dd>Blood expects a fairly recent processor. Before building, run <code>export BLOOD_CPU=generic</code>.</dd>
</dl>

The install steps come from Blood's [README](https://github.com/anomalyco/blood/blob/v0.0.26/README.md) and [Windows guide](https://github.com/anomalyco/blood/blob/v0.0.26/docs/windows-bootstrap.md), and from Microsoft's [WSL install page](https://learn.microsoft.com/windows/wsl/install). Blood also carries its own reference: `blood guide` prints a one-screen start, and `blood guide list` names the topics.
