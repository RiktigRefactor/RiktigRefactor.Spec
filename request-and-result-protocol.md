# Protocol

One JSON schema is shared by every language and every interface (library, CLI, MCP).

## Request

```json
{
  "refactoring": "rename",
  "workspace": "path/to/MyApp.sln",
  "location": { "file": "src/Foo.cs", "start": { "line": 12, "column": 5 }, "end": { "line": 12, "column": 5 }, "selectionPattern": "Totl" },
  "options": { "newName": "count" }
}
```

- Lines and columns are 1-based; columns count Unicode scalar values.
  A cursor has `start == end`.
- `selectionPattern` guards against a miscounted line or column (see [Checking the location](#checking-the-location)).
- A location may leave out `start` and `end` and give only `file` and `selectionPattern`; the tool then finds it (see [Locating by pattern](#locating-by-pattern)).
- `options` holds the refactoring's options, which its page lists, and the ones that every refactoring takes.
  A further location is an option too (see [Several locations](#several-locations)).
- `location` may be omitted when the file contains selection markers (the CLI and test runner accept this).
- Workspace: C# `.sln`/`.csproj`; C++ `compile_commands.json` (required: without it, macros and includes cannot be resolved soundly, so the tool refuses); Python project root, with the version of Python in the option [`python`](correctness-and-refusal-principles.md#one-version-at-a-time) unless the project names one; Java Maven or Gradle build; TypeScript `tsconfig.json`; Rust `Cargo.toml` (a package or a Cargo workspace); Go `go.mod` or `go.work`.
  Opening it [may run its build](correctness-and-refusal-principles.md#opening-a-workspace-may-run-its-build).

## Checking the location

Every location, including each of several in one request, takes `selectionPattern`: a regular expression describing the code the caller means to act on.

- For a range, it must match the whole selected text, from `start` to `end`.
- For a cursor, it must match the whole token at the cursor (the one that the cursor is in or at the start of): an identifier, such as the name of the symbol or method, or a keyword, such as the `for` of the loop to unroll.
  A cursor just after a name is not in it.
- If it has a capturing group, the group is the thing acted on, and the two rules above apply to the group.
  The rest of the pattern is context that must surround it: `var (count) = 0;` matches only that `count`.
  A pattern with more than one capturing group is refused with `invalid-selection-pattern`, like one that is not a valid regular expression; use non-capturing `(?:...)` groups for anything else.
- `.` also matches line breaks, so `var total.*return total;` can describe a long selection.
- The pattern sees the file without its byte order mark, and with every line break of the language (`\r\n`, or a lone `\r` where that ends a line) as `\n`.
- `^` and `$` match at the start and end of each line, and `\A` and `\z` (or the language's equivalents) at the start and end of the file.
  JavaScript has neither, so there they are invalid, and `(?<![\s\S])` and `(?![\s\S])` do the same.
- Each language uses its own regex engine.

The tool checks `selectionPattern` before anything else, except whether the refactoring needs [`experimental`](correctness-and-refusal-principles.md#experimental-refactorings).
On a mismatch it refuses with `selection-pattern-mismatch`, and the message shows the text actually at the location and the places in the file where `selectionPattern` does match.
It never moves the selection to one of them itself.

`selectionPattern` is optional in the protocol, because a program that takes positions from a parser computes them reliably.
MCP tools require it.

## Locating by pattern

A location may give only `file` and `selectionPattern`, without `start` and `end`.
Positions are the most common mistake when an agent writes a request, and a pattern still finds its target after other changes have moved it, so a recorded request can be replayed on newer code.

- The pattern has exactly one capturing group: the thing acted on.
  Any other number is refused with `invalid-selection-pattern`.
- It must match exactly once in the file, counting the matches a left-to-right scan finds, which do not overlap, and only those in which the group takes part.
  Otherwise the tool refuses with `pattern-not-found` (no match) or `pattern-ambiguous` (more than one, listing where).
  It never picks one of several matches.
- A refactoring that takes a cursor puts it at the start of the group; one that takes a range takes the whole group.
  Each refactoring's page says which it takes.
- The location found is then checked as in [Checking the location](#checking-the-location), so for a cursor the group must be the whole token.

```json
{ "refactoring": "rename", "location": { "file": "src/Foo.cs", "selectionPattern": "var (count) = 0;" }, "options": { "newName": "total" } }
```

## Several locations

A refactoring acts on `location`.
When it needs further places, each is an option whose value is a location, or a list of locations:

| Option | Refactoring | Value |
| --- | --- | --- |
| `keep` | [Replace Duplicate Method with Call](refactorings/replace-duplicate-method.md) | one location: the method to keep; `location` is the duplicate, which is deleted |
| `additionalOccurrences` | [Extract Constant](refactorings/extract-constant.md), [Extract Variable](refactorings/extract-variable.md) | a list of locations: more occurrences to replace |

```json
{
  "refactoring": "replace-duplicate-method",
  "location": { "file": "src/Order.cs", "selectionPattern": "decimal (Sum)\\(" },
  "options": { "keep": { "file": "src/Pricing.cs", "selectionPattern": "decimal (Total)\\(" } }
}
```

```json
{
  "refactoring": "extract-constant",
  "location": { "file": "src/Order.cs", "selectionPattern": "price \\* (0\\.2);" },
  "options": { "newName": "TaxRate", "additionalOccurrences": [ { "selectionPattern": "shipping \\* (0\\.2);" } ] }
}
```

- Each has the same form as `location`, with its own `selectionPattern`, and follows [Checking the location](#checking-the-location) and [Locating by pattern](#locating-by-pattern).
- `file` may be left out, and is then the file of `location`.
- The order of a list means nothing, and a location that is given twice is refused.

On the command line the same locations are given by [flags](library-cli-mcp-and-editor-interfaces.md#several-locations), and in a test by [labeled markers](test-case-format.md#labeled-markers).

## All occurrences

`allOccurrences` (optional, default `false`) makes a refactoring act on every match of the selected expression in its scope, instead of only the selection.
[Extract Variable](refactorings/extract-variable.md#all-occurrences), [Extract Constant](refactorings/extract-constant.md#all-occurrences) and [Extract IIFE](refactorings/extract-iife.md#all-occurrences) take it; the page of each says what its scope is.

```json
{
  "refactoring": "extract-variable",
  "location": { "file": "src/Order.cs", "selectionPattern": "total = (price \\* qty);" },
  "options": { "newName": "subtotal", "allOccurrences": true }
}
```

**All or nothing.**
The caller may go on to change the expression in the one place where it is left, and expects that to change it everywhere.
So the tool replaces every match or refuses; it never leaves one out, not even with a warning.

`location` selects any one of the matches, and which one makes no difference to the result.
With `additionalOccurrences` too, the request is a [mistake](library-cli-mcp-and-editor-interfaces.md#mistakes-in-a-request).
`additionalOccurrences` stays the way to replace only some.

### What is a match

A **match** is an expression with the same syntax tree as the selection, in which every name can refer to what it refers to in the selection.

- Formatting, comments, needless parentheses and other spellings of the same literal value (`16` and `0x10`) make no difference.
  Neither does a written `this.`, or the name of a type or namespace before a member, where the language lets it be left out and the member is the same.
- An expression that a reader could take for a match and that is none, because a name in it refers to something else or the operands of a commutative operator are the other way around, stays as it is.
  The result warns about it with its location, so that nobody believes that it was changed too.
- An expression in which some name certainly refers to something else, such as a local of a nested function that hides an outer one, is not a match, and stays as it is.
  When the tool can't tell, it is a match, and one that can't be replaced.
- Text that is no expression, such as a comment or the text of a string, is not a match.
- Part of a longer chain is a match only if it is a node of the tree: `a + b` is one in `a + b + c`, and not in `c + a + b`.
- An assignment target or a deletion written like the selection is not a match, since it has no value to replace.
  It may be a change of that value, which the page of the refactoring covers.
- The target of a compound assignment or increment, such as `total += 1`, reads the value too, so it is a match, and one that can't be replaced.

### The result

- A success has `replacedOccurrences`: how many matches were replaced, counting the selection.
  It is 1 when the selection is the only match, which is a success too.
  Without `allOccurrences` it is left out.
- A refusal has one reason for each match that can't be replaced and for each change that stands in the way, with its location.
- Where the refactoring takes `additionalOccurrences`, and replacing only some of the matches would succeed, the suggestion gives the options that do it, as the caller passes them.
- Any other advice in the suggestion, such as another refactoring, is there only when following it would succeed on this code.

## Result

Success:

```json
{
  "status": "success",
  "workspaceRoot": "/home/ana/shop",
  "edits": [ { "file": "src/Foo.cs", "start": {...}, "end": {...}, "newText": "count" } ],
  "warnings": [ { "code": "trivia-moved", "message": "...", "location": {...} } ],
  "commit": { "subject": "...", "body": "...", "trailer": "Refactor: ...\nRefactor-Tool: ..." }
}
```

`replacedOccurrences` is there only for a request with [`allOccurrences`](#all-occurrences).
`commit` is there on the command line only with `--commit-message` or `--commit`, and always in a result from the MCP server (see [Commit messages](commit-message-generation.md)).

Refusal:

```json
{
  "status": "refused",
  "workspaceRoot": "/home/ana/shop",
  "reasons": [ {
    "code": "non-local-control-flow",
    "message": "The selection contains `continue`, which would have no enclosing loop inside the lambda.",
    "location": { ... },
    "suggestion": "Shrink the selection to exclude line 42."
  } ]
}
```

An edit to a `file` that does not exist creates it, with `newText` as its whole text: such an edit's `start` and `end` are both line 1, column 1, and it is the only edit to that file.

Every `file` in a result is relative to `workspaceRoot` and uses `/` as the separator on every OS, so results are the same on every machine.
`workspaceRoot` is absolute, in the OS's native form; clients that need absolute paths join it with `file`.

Reason codes are stable.
Messages may change.
New codes may be added in any version (see [Releases](testing-releases-and-telemetry.md#releases)).

Each language defines its own reason codes, because the hazards differ by language.
The spec does not list or require any code other than the common ones below; codes in examples, such as the one above, are illustrative.
Each language repo is the source of truth for its codes, and documents them where agents and `explain_refusal` can find them.
Only these are common to all languages:

- `internal-verification-failed` (see [correctness-and-refusal-principles.md](correctness-and-refusal-principles.md)).
- `selection-pattern-mismatch`, `invalid-selection-pattern`, `pattern-not-found` and `pattern-ambiguous`, because [Checking the location](#checking-the-location) and [Locating by pattern](#locating-by-pattern) work the same in every language.
- `input-has-errors`: the code has errors, or something that it needs is missing (see [A workspace that compiles](correctness-and-refusal-principles.md#a-workspace-that-compiles), also for the Python tool, which uses a code of its own).
- `generated-code`: the change would edit code that the tool recognizes as generated (see [Files that the build writes](limitations.md#files-that-the-build-writes)).
- `several-file-names`: a file to edit has several names, through hard links or symbolic links, and the tool can't check the change under each; no tool has to detect this (see [Files with several names](limitations.md#files-with-several-names)).
- `experimental-refactoring`: the refactoring needs the option `experimental` (see [Experimental refactorings](correctness-and-refusal-principles.md#experimental-refactorings)).
- The warning `framework-may-use`: a changed name is one that a framework or test framework may look up, such as a name that pytest collects (see [Members with a role](correctness-and-refusal-principles.md#members-with-a-role)).
- The warning `comment-lost`: a comment or documentation is dropped (see [Trivia](correctness-and-refusal-principles.md#trivia)).
- The warning `tool-may-read-comment`: a comment that is changed or removed, or its new text, looks like one that a linter or another tool reads (see [Comments that other tools read](refactorings/change-comment.md#comments-that-other-tools-read)).
- The warning `visible-outside-workspace`: code outside the workspace could be using a declaration that is renamed, removed, moved, or given another signature (see [Visible outside the workspace](correctness-and-refusal-principles.md#visible-outside-the-workspace)).
- The codes of `--commit` (see [commit-message-generation.md](commit-message-generation.md#committing)): `not-a-git-repository` and `uncommitted-changes`; the warning `commit-failed` goes with them.
