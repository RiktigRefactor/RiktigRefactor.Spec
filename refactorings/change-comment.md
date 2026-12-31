# Change Comment and Remove Comment

Replace a comment with another one, or delete it, and prove that the program stays the same.
Some comments are read by the language, and some edits change the code around them.

The caller gives the new text.
**The tool makes no claim that the new text is true**, or that the old one was not needed.

## Input

- A range: exactly [one whole comment](#one-whole-comment).
  Whitespace at either end of the range is ignored.
- `newText` (required for Change Comment; Remove Comment does not take it): the new comment with its delimiters, such as `// Sorted by date.`, on one line or several.
  Whitespace at either end is ignored.
  The command line takes it as `--new-text TEXT`, or reads it from stdin for `--new-text -`.

The names are `change-comment` and `remove-comment`, so that a forgotten `newText` never deletes a comment.

### One whole comment

One of these:

- A block comment, from its first delimiter to its last.
- A run of line comments: all those on consecutive lines that start in the same column, where only the first may have code before it.
  Documentation comments (`///`) and ordinary ones (`//`) don't form a run together.
- A line comment that [the language](#comments-that-the-language-reads) or [another tool](#comments-that-other-tools-read) reads: it ends the run before it, and a line comment after it starts another.
  One that reads the lines after it too, such as Go's `// Output:`, goes on to the end of the run.

The column is the number of characters before the comment, where a tab is one, and the characters before it on the further lines of a run are whitespace.

Each language repo lists the comments that its tool recognizes, since the list decides where a comment ends.

A range that covers less or more, such as one line of three, two comments, or some code, is refused.
The refusal shows the whole comment at the start of the range and gives its location.
To drop or change only some lines of a run, use Change Comment with the whole of it, and give the lines that stay in `newText`.

Documentation comments, such as Javadoc, JSDoc and C# `///`, are comments.
A Python docstring is not: it is a value that the program can read.

## Generated form

### Before

```python
# get the rows
# and sort them

# sort rows by length
ordered = sorted(rows, key=len)
return ordered[-1]  # last one
```

### After Change Comment of the first comment and Remove Comment of the other two

```python
# Ties keep their order.

ordered = sorted(rows, key=len)
return ordered[-1]
```

Change Comment puts `newText` where the old comment was:

- Its further lines lose the indentation that they have in common and get that of the first line (after code, the column of the comment), with one space more in a block comment where they all start with `*`.
  Lines of a block comment that are indented further than the others stay so.
- Line breaks become those of the file.
- It does not wrap lines, and does not move a comment after code to a line of its own.

Remove Comment deletes what the comment leaves behind:

- A comment alone on its lines goes with those lines.
  Of the blank lines before it and those after it, only the larger group stays, and none at the start or the end of the file.
- A comment after code goes with the whitespace before it, and the further lines of a run that starts there go whole.
- A comment with code after it goes with the whitespace on one side of it:
  - The whitespace after it, when it is the first thing on its line.
  - That on both sides, when it is after `(` or `[`, or before `)`, `]`, `;` or `,`.
  - Otherwise the whitespace before it, if there is some on both sides.
    With whitespace on one side only, that stays, so `f(a, /* b */false)` becomes `f(a, false)`.

  One space stays where the tokens on both sides would otherwise become other tokens, so `a/**/b` becomes `a b`.

## Safety argument

*What changes:* the text of one comment, and whitespace beside it.

1. *The compiler sees the same code.*
   The tool decodes the file before and after from its bytes, as the compiler does, and compares every token outside comments, and the syntax tree.
   In C# that is not enough for [a comment that contains a directive](#c-rules).
1. *The comments that the language reads do the same.*
   The old and the new comment are none of [them](#comments-that-the-language-reads).
   The others in the file are the same ones before and after, and each applies to the same code: an edit can move an encoding declaration into the first two lines or out of them, or come between `@ts-ignore` and its line.
1. *The program does not see the comment* in the text of an expression that the language gives it.

*Assumptions:* [programs that read their own source](../limitations.md#programs-that-read-their-own-source), [line numbers](../limitations.md#line-numbers-change).

The hazards that need a check are [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration), [H-20](../behavior-change-hazards.md#h-20-where-code-runs-seen-from-inside) (caller information) and [H-21](../behavior-change-hazards.md#h-21-comments-that-something-reads).

## Comments that the language reads

The tool refuses when the old or the new comment can change what the compiler accepts or makes, or what a bundler or launcher puts in the program.
Each language repo keeps the full list, taken from the documentation of its compiler, runtime and common build tools.

- C#: `<auto-generated>` and the other headers that mark a file as generated, which turn the nullable context off.
- Java: a documentation comment with `@deprecated`; tags that Maven and Plexus make descriptors from, such as `@goal`; the bodies of native methods in GWT and J2ObjC; and the directives of JBang, such as `//DEPS`.
- TypeScript: `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck` and `@ts-check`; `/// <reference>` and its like; `@jsx` and its like; `@internal`, which `stripInternal` reads; JSDoc in a JavaScript file that the compiler checks or takes types from; and those that bundlers read, such as `/* @__PURE__ */`, `/* webpackIgnore: true */` and `sourceMappingURL`.
- Python: a shebang, an encoding declaration in the first two lines, and script metadata, which is one comment from `# /// script` to its closing `# ///`.
- Go: `//go:` directives, `// +build`, `//export`, `//line` and `/*line*/`, `// Output:` and `// Unordered output:` in an example, and every comment in the group directly above `import "C"`.

Whether a comment is one follows the language's own rule: `<auto-generated>` counts only where the compiler looks for it.

C# `///` is not in the list, though the compiler can write it to a documentation file: that file is meant to change with the comment, and a program that reads it at run time is not accounted for.
A missing or wrong `///`, like a changed `// fall through` in C++, can cause a [compiler warning](../limitations.md#not-part-of-behavior).

## Comments that other tools read

The tool goes on, with the warning `tool-may-read-comment`, when it recognizes the old or the new comment as one for a linter, type checker, coverage, formatter or documentation tool, such as `# noqa`, `# type: ignore`, `# type: int`, `// eslint-disable-next-line`, `// NOLINT`, `# pragma: no cover` or `// begin-snippet:`.
It looks for them anywhere in the comment, as in `# why  # noqa`.
It can't know every tool, so having no warning proves nothing.
The warning does not change the [commit prefix](../commit-message-generation.md#comment-changes).

## Preconditions (refuse otherwise)

- The range is exactly one whole comment.
- `newText` is one whole comment and nothing else, also after the change (it doesn't merge with a comment beside it), is not empty (the refusal suggests Remove Comment), and differs from the old text.
- What the [safety argument](#safety-argument) needs holds.
- [Caller information](../correctness-and-refusal-principles.md#caller-information) stays the same, such as the text of an argument that has the comment inside it; or `allowCallerInfoChanges` is given.
- The comment is not in code that the configuration leaves out.
  Where a file is compiled several times, as for each target framework, one that includes the comment is enough, and the tokens and the syntax tree are compared in each.

The warning `comment-lost` is not reported for the comment.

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
  A configuration that leaves the code out would read such a line as a directive, which the token comparison can't show.
- In a file with `#if`, no comment and no string literal goes on past a line that starts with `#`.
  Otherwise another configuration can see the comment as a part of a longer one, or of a string, which `newText` could end.
- In a directive, the comment is a `//` comment, and stays one.
  The text of `#region`, `#error` and `#warning` is not a comment.
- No `[InterceptsLocation]` in source that is not generated again points into the file.
- What the source generators write stays the same.
  An interceptor that is generated again has a hash of the file in it, so this refuses more than it must.
- The file is not generated.
- A project that may compile files that are not loaded, which the other refactorings refuse, is accepted.
  Refused is only what such a file could notice: a comment in an expression whose text a call could receive as caller information, and any comment where the project has a source generator that could read comments, or allows interceptors that are written by hand.

### C++

- The tokens are compared as text, before preprocessing and with directives.
  That holds in every configuration: a line such as `#else` in a comment is never a directive, unlike in C#.
- They are compared with the options of each translation unit that includes the file, since the language version, and C or C++, can change what the text means.
- Inside a directive and in the arguments of a macro, whether there is whitespace between two tokens stays the same too, since `#x` turns it into a space of the string.
- A line comment that ends in `\` goes on in the next line, which the comparison catches.

### Java

- `\u002a/` in a comment ends it, which the comparison catches.
- What the annotation processors of the build generate stays the same, since they can read documentation comments.

### TypeScript

- A block comment that spans lines counts as a line break, so in `return /* … */ x` it ends the statement, which only the syntax tree shows.
- With `"jsx": "preserve"`, the compiler leaves out `{}` but not `{/* x */}`, so removing that comment can join the texts beside it (refused).
- The compiler reports the same errors before and after, since `@ts-ignore` and `@ts-expect-error` hide those of the next line of code, and an edit can change which line that is.

### Python

- The comment is not in a replacement field of an f-string or template string whose text is recorded, as with `=`: the recorded text keeps the whitespace and line breaks around the comment.
- An encoding declaration that applies stays on its line, even where it would also apply on the other one.

## Inverse

Change Comment is its own inverse, with the old text.
It can give other whitespace before the further lines of a comment that was not indented evenly.
Remove Comment has none; it would be Add Comment.

## Evidence

Measured on 2026-12-28 in open-source projects.

- In 11 projects with 12,433 comments, about 1% are read by the language (refused), and 2% get `tool-may-read-comment`.
- Of the comments worth changing, 10 found by hand among 50 random ones, and 10 among 82 after or inside code, the tool would make every edit.
  Whether to change a comment, and to what, stays with the user.
- The first versions accepted at least 92% of random comments in each language.
  For C# and Java, refusals because of source generators and annotation processors are not counted yet.

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- A range over one line of a run, two comments, a comment and code, part of a block comment, a docstring, and `#` or `//` inside a string (refused).
- A run under a banner such as `////////`, which is part of it, and one with `# noqa` or `@ts-ignore` in the middle, which is not.
- A comment after code that goes on in the next line in the same column, changed and removed; comments after code on consecutive lines, which are separate.
- `newText` with `*/` in the middle, with code after the comment, with a line that is no comment, a line comment where code follows, and one that would join a comment beside it into one run (refused).
- `newText` of several lines that are indented, and with other line breaks than the file.
- A comment above an encoding declaration or a shebang, removed or given another number of lines (refused).
- A comment between `// @ts-ignore` and its line of code, as a line comment changed to a block comment, and a longer comment inside that line (refused where an error appears).
- Two comments directly above `import "C"`, of which the first is changed, and `// Output:` with lines after it (Go, refused).
- Blank lines on both sides, more on one side; a comment at the start and the end of the file; one that is all there is in a block.
- `a/**/b`, and the same in a macro argument that is turned into a string (C++).
- `f(/* x */ 4)`, `a /* b */;`, `f(a /* b */, c)`, `f(a, /* b */c)`, and a block comment before the code of its line.
- A block comment with a line `#else` or `#endif`, as the old and as the new one, between `#if` and `#endif` (refused in C#, changed in C++).
- A comment in code that only one of two target frameworks includes, and one that none does (C#, refused in the last).
- A `//` comment that is a part of a block comment in another configuration, and `newText` with `*/` for it (C#, refused).
- A line comment ending in `\`, as the old and as the new one (C++).
- `return`, a block comment that spans lines, and a value (TypeScript, refused).
- A comment inside an argument whose text is caller information, with and without `allowCallerInfoChanges`.
- A comment beside `#if`, in a `#define`, and in excluded code (refused in the last).
- Windows line endings, and a file without a line break at its end.
