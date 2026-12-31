"""The memory drawings and borrow timelines, laid out by hand.

Each figure is a list of panels, and each panel is a small SVG 420 units wide,
so that text stays readable on a phone. Solid line: owns. Dashed green line: a
view, which only looks. Dotted red line: points at memory that is gone.
"""
import html

W = 420


def text(x, y, s, cls=""):
    return f'<text x="{x}" y="{y}" class="{cls}">{html.escape(s)}</text>'


def cells(x, y, values, w=52, gone=False):
    out = []
    for i, v in enumerate(values):
        out.append(f'<rect x="{x + i * w}" y="{y}" width="{w}" height="30" class="{"gone" if gone else "box"}"/>')
        out.append(f'<text x="{x + i * w + w / 2}" y="{y + 20}" text-anchor="middle" class="m{" q" if gone else ""}">{html.escape(v)}</text>')
    return "".join(out)


def name(y, label, gone=False):
    """A variable, drawn as a box in the left column."""
    return cells(14, y, [label], 92, gone)


def arrow(x1, y1, x2, y2, kind="own"):
    """An elbow line that ends in an arrowhead pointing right."""
    mid = x2 - 22
    path = f"M{x1} {y1} H{mid} V{y2} H{x2 - 2}" if y1 != y2 else f"M{x1} {y1} H{x2 - 2}"
    solid = f'style="stroke-dasharray:none"'
    return f'<path d="{path}" class="{kind}"/><path d="M{x2 - 9} {y2 - 5} L{x2 - 2} {y2} L{x2 - 9} {y2 + 5}" class="{kind}" {solid}/>'


def panel(title, height, *parts, desc):
    """One drawing, its title, and the words that say the same as the drawing."""
    drawing = (f'<svg viewBox="0 0 {W} {height}" role="img" aria-label="Drawing: {html.escape(title)}">'
               + text(14, 24, title, "b") + "".join(parts) + "</svg>")
    return drawing, title, desc


def timeline(title, lines, spans, desc, bad=None):
    """Code lines with a bar beside the lines on which each borrow is live."""
    height, parts = 48 + 24 * len(lines) + 22, []
    if bad is not None:
        parts.append(f'<rect x="6" y="{41 + 24 * bad}" width="{W - 12}" height="24" class="hot"/>')
    for i, line in enumerate(lines):
        parts.append(text(14, 58 + 24 * i, line, "m"))
    for k, (label, a, b) in enumerate(spans):
        x = 372 - 46 * k
        parts.append(f'<line x1="{x}" x2="{x}" y1="{44 + 24 * a}" y2="{62 + 24 * b}" class="span"/>')
        parts.append(f'<text x="{x}" y="{height - 10}" text-anchor="middle" class="m q">{label}</text>')
    return panel(title, height, *parts, desc=desc)


def lending():
    return [
        panel("Inside total(scores)", 172, text(14, 50, "in main", "q"), name(58, "scores"), arrow(106, 73, 226, 73),
              cells(226, 58, ["7", "9"]), text(14, 118, "in total", "q"), name(126, "scores"), arrow(106, 141, 226, 82, "lend"),
              desc="The variable scores in main owns a list holding 7 and 9. The parameter scores in total has a dashed line to the same list, so nothing was copied and total may only look."),
        panel("Inside add(mut scores, 4)", 172, text(14, 50, "in main", "q"), name(58, "scores", True), text(118, 78, "waiting", "q"),
              cells(226, 58, ["7", "9", "4"]), text(14, 118, "in add", "q"), name(126, "scores"), arrow(106, 141, 226, 78, "own"),
              desc="While add runs, main cannot use its own variable. The parameter has exclusive use of the same list and has added 4 to it."),
    ]


def growing():
    return [
        panel("Before push", 150, name(46, "scores"), arrow(106, 61, 226, 61), cells(226, 46, ["7", "9"]),
              name(100, "loop"), arrow(106, 115, 226, 70, "lend"),
              desc="scores owns memory with room for 7 and 9. The loop holds its place in that same memory."),
        panel("After push, if it were allowed", 190, name(46, "scores"), arrow(106, 61, 226, 61), cells(226, 46, ["7", "9", "7"]),
              cells(226, 134, ["7", "9"], gone=True), text(226, 184, "given back", "q"), name(134, "loop"), arrow(106, 149, 226, 149, "bad"),
              desc="scores now owns a larger piece of memory holding 7, 9 and 7. The old memory was given back, but the loop still points into it."),
    ]


def two_names():
    return [
        panel("Python: yours = mine", 150, name(46, "mine"), arrow(106, 61, 226, 61), cells(226, 46, ["Emma", "Dune"], 70),
              name(100, "yours"), arrow(106, 115, 226, 70), text(226, 122, "one list, two names", "q"),
              desc="Both names lead to one list, so a change through either is seen through both."),
        panel("Blood: let yours = move mine", 150, name(46, "mine", True), text(118, 66, "empty", "q"), name(100, "yours"),
              arrow(106, 115, 226, 70), cells(226, 46, ["Emma", "Dune"], 70), text(226, 122, "one list, one owner", "q"),
              desc="The list stays where it is. Only yours leads to it now, and mine is empty."),
    ]


def double_free():
    return [
        panel("If both names owned the list", 150, name(46, "mine"), arrow(106, 61, 226, 61), cells(226, 46, ["Emma", "Dune"], 70),
              name(100, "yours"), arrow(106, 115, 226, 70), desc="Two solid owning lines lead to one list."),
        panel("yours is finished and frees it", 150, name(46, "mine"), arrow(106, 61, 226, 61, "bad"), cells(226, 46, ["?", "?"], 70, True),
              name(100, "yours", True), text(226, 104, "given back", "q"),
              text(226, 124, "and mine will free it again", "bad-t"),
              desc="The memory has been given back once. The name mine still points at it, can read whatever is there now, and will give it back a second time."),
    ]


def view_grows():
    return [
        panel("let first = names[0]", 150, name(46, "names"), arrow(106, 61, 226, 61), cells(226, 46, ["Ada"], 62),
              name(100, "first"), arrow(106, 115, 226, 70, "lend"),
              desc="names owns memory with one element, Ada. first is a view of that element."),
        panel('names.push("Grace"), if allowed', 190, name(46, "names"), arrow(106, 61, 226, 61), cells(226, 46, ["Ada", "Grace"], 62),
              name(134, "first"), arrow(106, 149, 226, 149, "bad"), cells(226, 134, ["?"], 62, True), text(226, 184, "given back", "q"),
              desc="names moved to a larger piece of memory holding Ada and Grace. The old memory was given back, and first still points at it."),
    ]


def view_lines():
    ok = ["let first = names[0]", 'write_out("$first\\n")?', 'names.push("Grace")']
    no = ["let first = names[0]", 'names.push("Grace")', 'write_out("$first\\n")?']
    return [
        timeline("Accepted", ok, [("first", 0, 1)], "The borrow by first covers lines one and two. The push on line three comes after it."),
        timeline("Refused", no, [("first", 0, 2)], "The borrow by first covers all three lines, and the push on line two falls inside it.", bad=1),
    ]


def escape():
    return [
        panel("Inside initial", 150, name(46, "full"), arrow(106, 61, 190, 61), cells(190, 46, ["Ada Lovelace"], 130),
              name(100, "result"), arrow(106, 115, 190, 70, "lend"),
              desc="full owns the text Ada Lovelace. The result is a view of its first letter."),
        panel("Back in main, if allowed", 150, name(46, "full", True), text(118, 66, "gone", "q"), cells(190, 46, ["?"], 130, True),
              name(100, "result"), arrow(106, 115, 190, 70, "bad"),
              desc="initial has returned, so full and its text are gone. The result still points at where the text was."),
    ]


def element_lines():
    lines = ["let first = books[0]", "books[1].read = 30", 'write_out("${first.title}\\n")?']
    return [
        timeline("What the compiler tracks", lines, [("books", 0, 2)], "The borrow is recorded against the whole of books for all three lines, so the write on line two is refused.", bad=1),
        panel("What the program would do", 142, name(48, "books"), arrow(106, 63, 190, 63), cells(190, 48, ["Emma, 0", "Dune, 30"], 92),
              name(98, "first"), arrow(106, 113, 190, 72, "lend"),
              desc="first is a view of the first element. The write changes only the second element and moves nothing."),
    ]


FIGURES = {f.__name__: f for f in (lending, growing, two_names, double_free, view_grows, view_lines, escape, element_lines)}


def draw(which):
    """The panels of a figure, as (drawing, title, description)."""
    return FIGURES[which.strip()]()
