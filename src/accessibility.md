---
title: Accessibility
search: Accessibility of the Blood programming tutorial
description: How accessible this Blood tutorial is: what was tested, what is known not to work, and how to report a problem.
lede: We want everyone to be able to take this course, including people who use a screen reader, a keyboard, large text or their own colours.
published: 2026-12-31
updated: 2026-12-31
---
The aim is level AA of the [Web Content Accessibility Guidelines](https://www.w3.org/TR/WCAG22/) (WCAG) 2.2, with the stricter AAA level for the contrast of text.

## What should work

- **Keyboard.** Every quiz, button and link can be used without a mouse. Code that is too wide for the screen can be scrolled with the arrow keys once you reach it with Tab.
- **Screen readers.** Programs, outputs and copy buttons have names. Line numbers are marked as decoration. Quiz answers and copied text are announced.
- **Drawings.** Below each drawing, "The drawing in words" says the same as text.
- **Large text and small screens.** The page fits a width of 320 pixels, which is the same as 400% zoom on a common laptop screen.
- **Colours.** The site follows the light or dark setting of your device, and Windows contrast themes. No information depends on colour alone.
- **Without scripts.** Everything can be read with JavaScript turned off. The quizzes then show the explanation of every answer.

## How it was tested

A program, [axe](https://github.com/dequelabs/axe-core), checks every page in light and dark mode before a change is published. A second script checks the width of the page, wider text spacing, and that a quiz can be answered with the keyboard.

**No person has tested the site with a screen reader yet.** Automatic checks find only some of the problems, so expect that some remain.

## Known problems

- Blood's own error messages contain long lines of symbols that are tiring to listen to. They are shown exactly as the compiler prints them.
- Syntax colours in the programs are not announced. They repeat what the words already say.
- The linked research papers and Blood's own site are outside this course and were not checked.

## Tell us

If something gets in your way, please [open an issue](https://github.com/Code-in-Blood/Tutorial-in-Blood/issues). Say which page it was, what you tried to do, and which browser and assistive technology you use.
