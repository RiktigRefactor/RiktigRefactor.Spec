# Change Comment and Remove Comment

Replace a comment with another one, or delete it, and prove that the program stays the same.

A comment that says what the code says costs reading time, and goes stale when the code changes.
Changing it by hand looks safe, but some comments are read by the language, and some edits change the code around them.

The caller decides that the comment should change, and gives the new text.
**The tool makes no claim that the new text is true**, or that the old one was not needed.

## Input

- A range: exactly [one whole comment](#one-whole-comment).
  Whitespace at either end of the range is ignored.
- `newText` (required for Change Comment; Remove Comment does not take it): the new comment with its delimiters, such as `// Sorted by date.`, on one line or several.
  After the change it is one whole comment too, so it doesn't merge with a comment beside it.

The names are `change-comment` and `remove-comment`, so that a forgotten `newText` never deletes a comment.

### One whole comment

One whole comment is one of these:

- A block comment, from its first delimiter to its last.
- A run of line comments: all those on consecutive lines that start in the same column, where only the first may have code before it.
  Documentation comments (`///`) and ordinary ones (`//`) don't form a run together.
- A line comment that [the language](#comments-that-the-language-reads) or [another tool](#comments-that-other-tools-read) reads is a comment of its own, and ends the run before it.
  One that reads the lines after it too, such as Go's `// Output:`, goes on to the end of the run.

Each language repo lists the comments that its tool recognizes, since the list decides where a comment ends.

A range that covers less, such as one line of three, is refused, since the rest would be half a sentence.
So is one that covers more, such as two comments or some code.
The refusal shows the whole comment at the start of the range and gives its location.
To drop or change only some lines of a run, use Change Comment with the whole of it, and give the lines that stay in `newText`.

Documentation comments, such as Javadoc, JSDoc and C# `///`, are comments.
A Python docstring is not: it is a value that the program can read.

## Generated form

### Before

```python
def widest(rows):
    # get the rows
    # and sort them

    # sort rows by length
    ordered = sorted(rows, key=len)
    return ordered[-1]  # last one
```

### After Change Comment of the first comment to `# Ties keep their order.`

```python
def widest(rows):
    # Ties keep their order.

    # sort rows by length
    ordered = sorted(rows, key=len)
    return ordered[-1]  # last one
```

### After Remove Comment of the other two

```python
def widest(rows):
    # Ties keep their order.

    ordered = sorted(rows, key=len)
    return ordered[-1]
```

Change Comment puts `newText` where the old comment was, and indents its further lines like the first.
It does not wrap lines.

Remove Comment deletes what the comment leaves behind:

- A comment alone on its lines goes with those lines.
  Of the blank lines before it and those after it, only the larger group stays, and none at the start or the end of the file.
- A comment after code goes with the whitespace before it.
- A comment with code after it goes with the whitespace on one side of it.
  Where that would leave nothing between two tokens on the same line, one space stays, so `a/**/b` becomes `a b`.

## Safety argument

*What changes:* the text of one comment, and whitespace beside it.

1. *The compiler sees the same code.*
   The tool reads the file before and after, and compares every token outside comments, and the syntax tree.
   It decodes each version from its bytes, as the compiler does.
   They are equal, so whatever the edit does to the text, the code is the same.
   This also covers a new text that ends the comment early or hides the code after it.
1. *The comments that the language reads do the same.*
   The old and the new comment are none of [them](#comments-that-the-language-reads).
   The others in the file are the same ones before and after, and each applies to the same code: an edit can move an encoding declaration into the first two lines or out of them, or come between `@ts-ignore` and its line.
1. *The program does not see the comment.*
   Where the language gives the program the text of an expression, that text is the same.

*Assumptions:* the program does not [read its own source](../limitations.md#programs-that-read-their-own-source), and does not depend on [line numbers](../limitations.md#line-numbers-change).

The hazards that need a check are [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration), [H-20](../behavior-change-hazards.md#h-20-where-code-runs-seen-from-inside) for caller information, and [H-21](../behavior-change-hazards.md#h-21-comments-that-something-reads).

## Comments that the language reads

Such a comment can change what the compiler accepts or makes, or what a bundler or launcher puts in the program, so the tool refuses when the old or the new comment is one.
Each language repo keeps the full list, taken from the documentation of its compiler, runtime and common build tools.

- C#: `<auto-generated>` and the other headers that mark a file as generated, which turn the nullable context off.
- Java: a documentation comment with `@deprecated`, which the compiler writes to the class file.
- TypeScript: `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck` and `@ts-check`; `/// <reference>` and its like; `@jsx` and its like; `@internal`, which `stripInternal` reads; JSDoc in a JavaScript file that the compiler checks or takes types from; and those that bundlers read, such as `/* @__PURE__ */` and `/* webpackIgnore: true */`.
- Python: a shebang, an encoding declaration in the first two lines, and script metadata (`# /// script`).
- Go: `//go:` directives, `// +build`, `//export`, `//line` and `/*line*/`, `// Output:` and `// Unordered output:` in an example, and every comment in the group directly above `import "C"`.

C# `///` is not in the list, though the compiler can write it to a documentation file: that file is meant to change with the comment.
A program that reads the file at run time, as some API documentation does, is not accounted for.
A missing or wrong `///`, like a changed `// fall through` in C++, can cause a [compiler warning](../limitations.md#not-part-of-behavior), which a build can treat as an error.

## Comments that other tools read

Linters, type checkers, coverage, formatters and documentation tools read comments too, such as `# noqa`, `# type: ignore`, `// eslint-disable-next-line`, `// NOLINT`, `# pragma: no cover` and `// begin-snippet:`.
The program is the same without them, so the tool goes on, with the warning `tool-may-read-comment` when it recognizes the old or the new comment as one.
It can't know every tool, so having no warning proves nothing.
The warning does not change the [commit prefix](../commit-message-generation.md#comment-changes).

## Preconditions (refuse otherwise)

- The range is exactly one whole comment.
- `newText` is one whole comment and nothing else, also after the change, is not empty (the refusal suggests Remove Comment), and differs from the old text.
- The tokens and the syntax tree are the same before and after.
- Neither comment is one that the language reads, and the others that it reads stay the same and apply to the same code.
- [Caller information](../correctness-and-refusal-principles.md#caller-information) stays the same, such as the text of an argument that has the comment inside it; or `allowCallerInfoChanges` is given.
- The comment is not in code that the configuration leaves out.

The warning `comment-lost` is not reported for the comment, since losing it is what the caller asked for.

### C# and C++

- The tokens are compared as text, before preprocessing and with directives, so that they are the same in every configuration.
- C++: inside a directive and in the arguments of a macro, whether there is whitespace between two tokens stays the same too, since `#x` turns it into a space of the string.
- C++: a line comment that ends in `\` goes on in the next line, which the comparison catches.

- C#: no `[InterceptsLocation]` in source that is not generated again points into the file, since any edit can make it point elsewhere.

### Java

- `\u002a/` in a comment ends it, since Unicode escapes are read first; the comparison catches it.

### TypeScript

- A block comment that spans lines counts as a line break, so in `return /* … */ x` it ends the statement.
  The tokens can be equal there, and only the syntax tree shows it.

- The compiler reports the same errors before and after, since `@ts-ignore` and `@ts-expect-error` hide those of the next line of code, and an edit can change which line that is.

### Python

- The comment is not in a replacement field of an f-string or template string whose text is recorded, as with `=`.

## Inverse

Change Comment is its own inverse, with the old text.
It can give other whitespace before the further lines of a comment that was not indented evenly.
Remove Comment has none; it would be Add Comment.

## Evidence

Measured on 2026-12-28 in 11 open-source projects with 12,433 comments, where a block comment or a run counts as one.
The count leaves out about 1,150 lines of C# `///` documentation.

- About 1% would be refused as read by the language: 89, and up to 26 more with `@deprecated`.
- 292, about 2%, would get `tool-may-read-comment`.
- 32 comments were licence headers, which the tool treats like any other.

[By hand](../hardening.md#before-building-10-real-places), 50 random comments gave 10 that were worth changing.
The tool would make the edit in all 10, and leaves to the user whether to change the comment and to what.
That is the hard part, and the tool does not help with it: what it adds is the proof, and a commit that a reviewer can skim.
All 10 were alone on their lines, so comments after or inside code have not been tried by hand.

## Edge cases that must be handled (tests required)

- A range over one line of a run, over two comments, over a comment and code, and over part of a block comment (refused).
- A run under a banner such as `////////`, which is part of it, and one with `# noqa` or `@ts-ignore` in the middle, which is not.
- A comment after code that goes on in the next line in the same column; comments after code on consecutive lines, which are separate.
- `newText` with `*/` in the middle, with code after the comment, with a line that is no comment, and a line comment where code follows (refused).
- `newText` that would join a comment beside it into one run (refused).
- A comment above an encoding declaration or a shebang, removed or given another number of lines (refused).
- A comment between `// @ts-ignore` and its line of code, as a line comment changed to a block comment, and a longer comment inside that line (refused where an error appears).
- Two comments directly above `import "C"`, of which the first is changed, and `// Output:` with lines after it (Go, refused).
- `newText` that is a comment the language reads, and an old one that is (refused); one that another tool reads (`tool-may-read-comment`).
- Blank lines on both sides, more on one side, and a comment at the start and the end of the file.
- A comment that is all there is in a block.
- `a/**/b`, and the same in a macro argument that is turned into a string (C++).
- A line comment ending in `\`, as the old and as the new one (C++).
- `return`, a block comment that spans lines, and a value (TypeScript, refused).
- A comment inside an argument whose text is caller information (refused, and changed with `allowCallerInfoChanges`).
- A comment beside `#if`, in a `#define`, and in excluded code (refused in the last).
- A docstring, and `#` or `//` inside a string (refused).
- Windows line endings, and a file without a line break at its end.
