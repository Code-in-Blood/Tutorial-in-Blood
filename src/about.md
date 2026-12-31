---
title: About this course
search: About the Blood programming tutorial: research and testing
description: The research behind this tutorial for the Blood programming language, what it does and does not show, how the examples are checked, and what has not been tested.
lede: What the design rests on, how far that evidence reaches, and how the programs were checked.
published: 2026-12-28
updated: 2026-12-31
---
## Who made what

[Blood](https://github.com/anomalyco/blood) is made by the Blood project and its contributors. This course is a separate work about their language. It has its own [repository](https://github.com/Code-in-Blood/Tutorial-in-Blood), where you can report a mistake or suggest a change. Problems with the language belong in [Blood's issues](https://github.com/anomalyco/blood/issues).

You may share and adapt the text and diagrams with credit, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The example programs and the site's code are under the [MIT license](https://github.com/Code-in-Blood/Tutorial-in-Blood/blob/main/LICENSE).

## How the programs were checked

Every listing with a "whole file" link is a file in the repository. A script runs all of them with Blood 0.0.26 on Linux. Programs that should work must work, and programs that should be refused must be refused with the error code the text talks about. The output on the page is copied from that run by another script, never typed in. Two things are left out: the list of memory addresses after a trap, and anything that changes from run to run.

The setup steps were run on clean copies of Ubuntu 24.04 and 26.04. The Windows steps, with WSL 2 or without, have not been tried on a Windows PC. Neither have macOS, ARM processors, Fedora or Arch.

The memory drawings are simplified by hand. They show who owns a value and who looks at it, not exact addresses. Blood may, for example, keep short text directly inside its owner.

## What the research supports

The course is based first of all on two studies of people learning Rust, [1] and [2]. Their authors have not reviewed or endorsed it. There is no research on teaching Blood itself, so the rest comes from studies of other languages and of learning in general. The left column is what a study found, and the right column is what we made of it. The second does not follow from the first with certainty.

| Finding | What the course does with it |
| --- | --- |
| Of 36 people learning Rust, most could say why a program was refused. Far fewer could show what would go wrong if it ran, or repair it correctly. A chapter that explained the danger was followed by higher scores on an ownership test, 57% against 48% [1]. | Chapters 2, 4 and 5 draw what would happen in memory without the rule. Chapter 6 separates unsafe programs from harmless ones that are refused. |
| In quizzes built into a Rust textbook, questions asking *why* a program fails told strong and weak readers apart better than questions asking *whether* it compiles. Many readers stopped at the ownership chapter [2]. | Quizzes ask for reasons, and wrong answers are plausible mistakes. Ownership is spread over chapters 2, 4, 5 and 6. |
| In 276 of 450 Stack Overflow questions sampled, across 18 languages, knowledge of an earlier language had led to a wrong assumption [3]. Students going from Python to Java had most trouble where the syntax looked familiar and the meaning differed [4], and gained most from teaching aimed at exactly those places [5]. | Chapters put the Python habit next to Blood's behaviour where they look alike and differ: `b = a`, passing a list, `-1`, exceptions. |
| In 13 schools, pupils aged 11 to 14 taught with Predict, Run, Investigate, Modify, Make did better on a test than a comparison group [6]. | Most sections begin with a prediction, and exercises go from changing a program to writing one. Our readers are adults who can already program, so this is an extrapolation. |
| In a first programming course, exam scores for tracing code and explaining it went along with scores for writing it [7]. That is a correlation in one exam. | Each chapter from 1 on has something to trace or explain before the writing exercises. |
| Examples with labelled steps went along with better quiz scores in a first programming course, 48% against 41%, and with fewer students failing or withdrawing. The difference in average exam scores was not significant [8]. | Chapter 1 labels the steps for choosing a test, and chapter 6 the four questions for an error. |
| Worked examples help beginners, and the help should be reduced step by step [9]. For people who already know the material they can become a hindrance [10]. | The word counter is worked out at the start and leaves more to you at each step. Hints and solutions are closed until you open them. |
| Quizzes in classrooms raised learning by about half a standard deviation on average [11]. Spacing out such practice did better than massing it, with an average effect of 0.74 [12]. | Chapters open with questions about earlier ones, and there are three mixed reviews. |
| Trying to recall helps little if you fail and get no feedback [13]. | Every answer, right or wrong, comes with an explanation. |
| In an experiment, 52 programmers worked with a Python library that was new to them. Those with an AI assistant scored 17% lower on a quiz about it. They had met fewer errors on the way, and the gap was largest for questions about debugging [15]. | The main route keeps the compiler errors and the repairs. |
| Of the judgements that 86 programmers made about AI-written checks, 74% were right when the check was correct and 49% when it was wrong. They were about equally confident in both [16]. | The last page of the main route puts wrong changes that compile and pass their tests next to good ones, and doesn't say in advance how many of each. |
| Putting given lines of code in order took less time than writing or fixing code, with similar learning (an earlier study, as reported in [17]). | On the main route you choose between repairs more often than you write one. Most writing from an empty file is optional. |

Some limits are worth knowing. The averages for quizzes and for spacing vary a good deal between studies and are not about programming in particular. In [1] the two groups took the test before and after the change to the book, and were not assigned at random. Study [8] did not assign students at random either.

Four decisions are only our judgement. One is the timing of the reviews: "tomorrow, a few days later, a week later" follows the general finding that spacing helps, but the same meta-analysis found no clear advantage for growing gaps over even ones [12], and the best gap depends on how long you want to remember [14]. Another is the choice of Python habits, which comes from comparing the languages and not from watching learners. A third is the order of the chapters. The last is how much practice belongs on the main route. We found no study of how much someone needs who supervises an AI agent. Studies [15] to [17] are about other languages and other tasks, and they don't all point the same way.

Nobody has yet measured whether this course works. If a passage left you stuck, [say so](https://github.com/Code-in-Blood/Tutorial-in-Blood/issues). That is the evidence it is missing.

## Sources

<ol>
<li>Crichton, W., Gray, G. and Krishnamurthi, S. (2023). A Grounded Conceptual Model for Ownership Types in Rust. <i>Proc. ACM Program. Lang.</i> 7 (OOPSLA2), 265. <a href="https://doi.org/10.1145/3622841">doi:10.1145/3622841</a></li>
<li>Crichton, W. and Krishnamurthi, S. (2024). Profiling Programming Language Learning. <i>Proc. ACM Program. Lang.</i> 8 (OOPSLA1), 95. <a href="https://doi.org/10.1145/3649812">doi:10.1145/3649812</a></li>
<li>Shrestha, N., Botta, C., Barik, T. and Parnin, C. (2020). Here We Go Again: Why Is It Difficult for Developers to Learn Another Programming Language? <i>ICSE '20</i>. <a href="https://doi.org/10.1145/3377811.3380352">doi:10.1145/3377811.3380352</a></li>
<li>Tshukudu, E. and Cutts, Q. (2020). Understanding Conceptual Transfer for Students Learning New Programming Languages. <i>ICER '20</i>, 227–237. <a href="https://doi.org/10.1145/3372782.3406270">doi:10.1145/3372782.3406270</a></li>
<li>Tshukudu, E. and Jensen, S. A. M. (2020). The Role of Explicit Instruction on Students Learning their Second Programming Language. <a href="https://doi.org/10.1145/3416465.3416475">doi:10.1145/3416465.3416475</a></li>
<li>Sentance, S., Waite, J. and Kallia, M. (2019). Teaching Computer Programming with PRIMM: A Sociocultural Perspective. <i>Computer Science Education</i>. <a href="https://doi.org/10.1080/08993408.2019.1608781">doi:10.1080/08993408.2019.1608781</a></li>
<li>Lopez, M., Whalley, J., Robbins, P. and Lister, R. (2008). Relationships Between Reading, Tracing and Writing Skills in Introductory Programming. <i>ICER '08</i>, 101–111. <a href="https://doi.org/10.1145/1404520.1404531">doi:10.1145/1404520.1404531</a></li>
<li>Margulieux, L. E., Morrison, B. B. and Decker, A. (2020). Reducing Withdrawal and Failure Rates in Introductory Programming with Subgoal Labeled Worked Examples. <i>International Journal of STEM Education</i> 7. <a href="https://doi.org/10.1186/s40594-020-00222-7">doi:10.1186/s40594-020-00222-7</a></li>
<li>Renkl, A. and Atkinson, R. K. (2003). Structuring the Transition From Example Study to Problem Solving in Cognitive Skill Acquisition: A Cognitive Load Perspective. <i>Educational Psychologist</i> 38 (1), 15–22. <a href="https://doi.org/10.1207/S15326985EP3801_3">doi:10.1207/S15326985EP3801_3</a></li>
<li>Kalyuga, S., Ayres, P., Chandler, P. and Sweller, J. (2003). The Expertise Reversal Effect. <i>Educational Psychologist</i> 38 (1), 23–31. <a href="https://doi.org/10.1207/S15326985EP3801_4">doi:10.1207/S15326985EP3801_4</a></li>
<li>Yang, C., Luo, L., Vadillo, M. A., Yu, R. and Shanks, D. R. (2021). Testing (Quizzing) Boosts Classroom Learning: A Systematic and Meta-Analytic Review. <i>Psychological Bulletin</i> 147 (4), 399–435. <a href="https://doi.org/10.1037/bul0000309">doi:10.1037/bul0000309</a></li>
<li>Latimier, A., Peyre, H. and Ramus, F. (2021). A Meta-Analytic Review of the Benefit of Spacing out Retrieval Practice Episodes on Retention. <i>Educational Psychology Review</i>. <a href="https://doi.org/10.1007/s10648-020-09572-8">doi:10.1007/s10648-020-09572-8</a></li>
<li>Yan, V. X., Sana, F. and Carvalho, P. F. (2024). No Simple Solutions to Complex Problems: Cognitive Science Principles Can Guide but Not Prescribe Educational Decisions. <i>Policy Insights from the Behavioral and Brain Sciences</i> 11 (1), 59–66. <a href="https://doi.org/10.1177/23727322231218906">doi:10.1177/23727322231218906</a></li>
<li>Cepeda, N. J. and others (2008). Spacing Effects in Learning: A Temporal Ridgeline of Optimal Retention. <i>Psychological Science</i>. <a href="https://doi.org/10.1111/j.1467-9280.2008.02209.x">doi:10.1111/j.1467-9280.2008.02209.x</a></li>
<li>Shen, J. H. and Tamkin, A. (2026). How AI Impacts Skill Formation. Preprint. <a href="https://arxiv.org/abs/2601.20245">arXiv:2601.20245</a></li>
<li>Kaufman, Z., Brun, Y., Murali, A. and Endres, M. (2026). Programmers Are Poor and Overconfident Judges of LLM-Generated Assertions. Preprint. <a href="https://arxiv.org/abs/2607.08885">arXiv:2607.08885</a></li>
<li>Hou, X., Ericson, B. J. and Wang, X. (2022). Using Adaptive Parsons Problems to Scaffold Write-Code Problems. <i>ICER '22</i>. <a href="https://doi.org/10.1145/3501385.3543977">doi:10.1145/3501385.3543977</a>. It reports the result of Ericson, Margulieux and Rick (2017), Solving Parsons Problems Versus Fixing and Writing Code, <i>Koli Calling '17</i>, 20–29.</li>
</ol>
