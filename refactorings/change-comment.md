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
  Whitespace at either end is ignored.
  The command line takes it as `--new-text TEXT`, or reads it from stdin for `--new-text -`, since not every shell can give an argument of several lines.

The names are `change-comment` and `remove-comment`, so that a forgotten `newText` never deletes a comment.

### One whole comment

One whole comment is one of these:

- A block comment, from its first delimiter to its last.
- A run of line comments: all those on consecutive lines that start in the same column, where only the first may have code before it.
  Documentation comments (`///`) and ordinary ones (`//`) don't form a run together.
- A line comment that [the language](#comments-that-the-language-reads) or [another tool](#comments-that-other-tools-read) reads is a comment of its own: it ends the run before it, and a line comment after it starts another.
  One that reads the lines after it too, such as Go's `// Output:`, goes on to the end of the run.

The column is the number of characters before the comment, where a tab is one, and the characters before it on the further lines of a run are whitespace.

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

Change Comment puts `newText` where the old comment was.
Its further lines lose the indentation that they have in common and get that of the first line, with one space more in a block comment where they all start with `*`.
Lines of a block comment that are indented further than the others stay so.
After code, they start in the column of the comment.
Line breaks become those of the file.
It does not wrap lines, and does not move a comment after code to a line of its own.

Remove Comment deletes what the comment leaves behind:

- A comment alone on its lines goes with those lines.
  Of the blank lines before it and those after it, only the larger group stays, and none at the start or the end of the file.
- A comment after code goes with the whitespace before it, and the further lines of a run that starts there go whole.
- A comment with code after it goes with the whitespace on one side of it:
  - The whitespace after it, when it is the first thing on its line, so the indentation stays.
  - That on both sides, when it is after `(` or `[`, or before `)`, `]`, `;` or `,`.
  - Otherwise the whitespace before it, if there is some on both sides.
    With whitespace on one side only, that stays, so `f(a, /* b */false)` becomes `f(a, false)`.

  One space stays where the tokens on both sides would otherwise become other tokens, so `a/**/b` becomes `a b`.

## Safety argument

*What changes:* the text of one comment, and whitespace beside it.

1. *The compiler sees the same code.*
   The tool reads the file before and after, and compares every token outside comments, and the syntax tree.
   It decodes each version from its bytes, as the compiler does.
   They are equal, so whatever the edit does to the text, the code is the same.
   This also covers a new text that ends the comment early or hides the code after it.
   In C# it is not enough for [a comment that contains a directive](#c-rules), which another configuration reads.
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
- Java: a documentation comment with `@deprecated`, which the compiler writes to the class file; tags that Maven and Plexus make descriptors from, such as `@goal`; the bodies of native methods in GWT and J2ObjC; and the directives of JBang, such as `//DEPS`.
- TypeScript: `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck` and `@ts-check`; `/// <reference>` and its like; `@jsx` and its like; `@internal`, which `stripInternal` reads; JSDoc in a JavaScript file that the compiler checks or takes types from; and those that bundlers read, such as `/* @__PURE__ */`, `/* webpackIgnore: true */` and `sourceMappingURL`.
- Python: a shebang, an encoding declaration in the first two lines, and script metadata (`# /// script`).
- Go: `//go:` directives, `// +build`, `//export`, `//line` and `/*line*/`, `// Output:` and `// Unordered output:` in an example, and every comment in the group directly above `import "C"`.

Whether a comment is one follows the language's own rule, such as its place in the file: `<auto-generated>` counts only where the compiler looks for it.
Python's script metadata is one comment, from `# /// script` to its closing `# ///`.
A Python type comment, such as `# type: int`, is for type checkers only, so it is among the [comments that other tools read](#comments-that-other-tools-read).

C# `///` is not in the list, though the compiler can write it to a documentation file: that file is meant to change with the comment.
A program that reads the file at run time, as some API documentation does, is not accounted for.
A missing or wrong `///`, like a changed `// fall through` in C++, can cause a [compiler warning](../limitations.md#not-part-of-behavior), which a build can treat as an error.

## Comments that other tools read

Linters, type checkers, coverage, formatters and documentation tools read comments too, such as `# noqa`, `# type: ignore`, `// eslint-disable-next-line`, `// NOLINT`, `# pragma: no cover` and `// begin-snippet:`.
The program is the same without them, so the tool goes on, with the warning `tool-may-read-comment` when it recognizes the old or the new comment as one.
It looks for them anywhere in the comment, as in `# why  # noqa`.
It can't know every tool, so having no warning proves nothing.
The warning does not change the [commit prefix](../commit-message-generation.md#comment-changes).

## Preconditions (refuse otherwise)

- The range is exactly one whole comment.
- `newText` is one whole comment and nothing else, also after the change, is not empty (the refusal suggests Remove Comment), and differs from the old text.
- The tokens and the syntax tree are the same before and after.
- Neither comment is one that the language reads, and the others that it reads stay the same and apply to the same code.
- [Caller information](../correctness-and-refusal-principles.md#caller-information) stays the same, such as the text of an argument that has the comment inside it; or `allowCallerInfoChanges` is given.
- The comment is not in code that the configuration leaves out.
  Where a file is compiled several times, as for each target framework, one that includes the comment is enough, and the tokens and the syntax tree are compared in each.

The warning `comment-lost` is not reported for the comment, since losing it is what the caller asked for.

The refusal codes are the same in every language:

| Code | Reason |
| --- | --- |
| `not-one-whole-comment` | The range is not exactly one whole comment. |
| `new-text-not-one-comment` | `newText` is empty, or not one whole comment, also after the change. |
| `comment-unchanged` | The comment already has that text. |
| `comment-read-by-language` | The language reads the old or the new comment, or the edit moves another one that it reads. |
| `code-would-change` | The compiler would read other code. |
| `would-introduce-errors` | The compiler would report other errors. |

### C# rules

- The tokens are compared as text, with directives.
- Neither the old nor the new comment is a block comment with a line that starts with `#`, if it is between `#if` and `#endif`.
  Where a configuration leaves code out, the compiler looks only for directives and does not see comments.
  So it reads a line such as `#else` in the comment, and the token comparison in the configurations that include the code can't show the change.
- In a file with `#if`, no comment and no string literal goes on past a line that starts with `#`.
  Otherwise, another configuration can see the comment as a part of a longer one, or of a string, which a `*/` or a quote in `newText` would end.
- In a directive, the comment is a `//` comment, and stays one.
  The text of `#region`, `#error` and `#warning` is not a comment.
- No `[InterceptsLocation]` in source that is not generated again points into the file, since any edit can make it point elsewhere.
- What the source generators write stays the same.
  An interceptor that is generated again has a hash of the file in it, so this refuses more than it must.
  How often that happens is not counted yet.
- The file is not generated, as in the other refactorings.
- A project that may compile files that are not loaded, which the other refactorings refuse, is accepted, since the code stays the same in every configuration.
  Refused is only what such a file could notice: a comment in an expression whose text a call could receive as caller information, and any comment where the project has a source generator that could read comments, or allows interceptors that are written by hand.

### C++

- The tokens are compared as text, before preprocessing and with directives.
  That holds in every configuration: comments go before directives run, also in code that a configuration leaves out, so a line such as `#else` in a comment is never a directive, unlike in C#.
- What the text means can depend on the language version, as for raw strings, and on C or C++ for a header that both include.
  So the tokens are compared with the options of each translation unit that includes the file.
- Inside a directive and in the arguments of a macro, whether there is whitespace between two tokens stays the same too, since `#x` turns it into a space of the string.
- A line comment that ends in `\` goes on in the next line, which the comparison catches.

### Java

- `\u002a/` in a comment ends it, since Unicode escapes are read first; the comparison catches it.
- What the annotation processors of the build generate stays the same, since they can read documentation comments.

### TypeScript

- A block comment that spans lines counts as a line break, so in `return /* … */ x` it ends the statement.
  The tokens can be equal there, and only the syntax tree shows it.

- With `"jsx": "preserve"`, the compiler leaves out `{}` but not `{/* x */}`, so removing that comment can join the texts beside it (refused).
- The compiler reports the same errors before and after, since `@ts-ignore` and `@ts-expect-error` hide those of the next line of code, and an edit can change which line that is.

### Python

- The comment is not in a replacement field of an f-string or template string whose text is recorded, as with `=`.
  The recorded text can leave out the comment, but keeps the whitespace and line breaks around it.
- An encoding declaration that applies stays on its line, even where it would also apply on the other one.

## Inverse

Change Comment is its own inverse, with the old text.
It can give other whitespace before the further lines of a comment that was not indented evenly.
Remove Comment has none; it would be Add Comment.

## Evidence

### Comments of every kind

Measured on 2026-12-28 in 11 open-source projects with 12,433 comments, where a block comment or a run counts as one.
The count leaves out about 1,150 lines of C# `///` documentation.

- About 1% would be refused as read by the language: 89, and up to 26 more with `@deprecated`.
- 292, about 2%, would get `tool-may-read-comment`.
- 32 comments were licence headers, which the tool treats like any other.

[By hand](../hardening.md#before-building-10-real-places), 50 random comments gave 10 that were worth changing.
The tool would make the edit in all 10, and leaves to the user whether to change the comment and to what.
That is the hard part, and the tool does not help with it: what it adds is the proof, and a commit that a reviewer can skim.
All 10 were alone on their lines.

### Comments after and inside code

Measured on 2026-12-28 in Django, SymPy, Home Assistant and Flask (Python), and Jellyfin, Newtonsoft.Json, EF Core and ShareX (C#).

| | Python | C# |
| --- | --- | --- |
| Comments without `///` | 116,968 | 36,760 |
| After code | 14,929 | 3,477 |
| Code after it on the line | 0 | 51 |
| Read by the language, so refused | 67 | 556 |
| `tool-may-read-comment` | 4,535 | 1,600 |

- C# has 45,986 `///` comments more, with 247,011 lines.
- 855 C# comments are on the line of a directive such as `#pragma`.
- In C#, 754 comments are between `#if` and `#endif`, 706 of them in Newtonsoft.Json, which is why one target framework that includes the comment is enough.
- None of the C# block comments has a line that starts with `#`.

By hand, 82 random comments after or inside code gave 10 that were worth changing, 3 of them inside code.
The tool would make the edit in all 10.
With the whitespace rules of [the generated form](#generated-form), removing each of the 51 comments with code after them left tidy code; removing only the whitespace before each would have left 23 of them untidy.
In the 10, no comment had aligned lines below it, and no Python comment was inside an expression.

### What the first versions accept

Random comments, of the projects above for Python and C#, each removed and replaced:

- Python: all 400, with each file loaded alone.
- C#: 565 of 600.
  14 are in generated files, 5 are read by the language, and 16 could be in an argument whose text a call receives in a configuration that is not loaded.
  The files were only parsed, so refusals because of source generators are not in these numbers.
- TypeScript: 389 of 400, from Vue, Excalidraw, Playwright and TypeORM, with each file loaded alone.
  The other 11 are read by the language.
- Java: 398 of 400, from Gson, Commons Lang, Guava and RxJava.
  The other 2 have `@deprecated`.
  The files were only parsed, so refusals because of annotation processors are not in these numbers.
- C++: 279 of 300 removed and 278 changed, from yaml-cpp, leveldb, spdlog and GoogleTest, in the files that a few translation units of each read.
  The other 21 are in code that all of these translation units leave out, such as that for Windows; one new text would have joined the comment below it.

## Edge cases that must be handled (tests required)

- A range over one line of a run, over two comments, over a comment and code, and over part of a block comment (refused).
- A run under a banner such as `////////`, which is part of it, and one with `# noqa` or `@ts-ignore` in the middle, which is not.
- A comment after code that goes on in the next line in the same column, changed and removed; comments after code on consecutive lines, which are separate.
- `newText` with `*/` in the middle, with code after the comment, with a line that is no comment, and a line comment where code follows (refused).
- `newText` that would join a comment beside it into one run (refused).
- A comment above an encoding declaration or a shebang, removed or given another number of lines (refused).
- A comment between `// @ts-ignore` and its line of code, as a line comment changed to a block comment, and a longer comment inside that line (refused where an error appears).
- Two comments directly above `import "C"`, of which the first is changed, and `// Output:` with lines after it (Go, refused).
- `newText` that is a comment the language reads, and an old one that is (refused); one that another tool reads (`tool-may-read-comment`).
- Blank lines on both sides, more on one side, and a comment at the start and the end of the file.
- A comment that is all there is in a block.
- `a/**/b`, and the same in a macro argument that is turned into a string (C++).
- `f(/* x */ 4)`, `a /* b */;`, `f(a /* b */, c)`, `f(a, /* b */c)`, and a block comment before the code of its line.
- `newText` of several lines that are indented, and with other line breaks than the file.
- A block comment with a line `#else` or `#endif`, as the old and as the new one, between `#if` and `#endif` (refused in C#, changed in C++).
- A comment in code that only one of two target frameworks includes, and one that none does (C#, refused in the last).
- A `//` comment that is a part of a block comment in another configuration, and `newText` with `*/` for it (C#, refused).
- A line comment ending in `\`, as the old and as the new one (C++).
- `return`, a block comment that spans lines, and a value (TypeScript, refused).
- A comment inside an argument whose text is caller information (refused, and changed with `allowCallerInfoChanges`).
- A comment beside `#if`, in a `#define`, and in excluded code (refused in the last).
- A docstring, and `#` or `//` inside a string (refused).
- Windows line endings, and a file without a line break at its end.
