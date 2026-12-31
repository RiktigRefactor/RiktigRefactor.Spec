# Protocol

One JSON schema is shared by every language and interface (library, CLI, MCP).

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
- `selectionPattern` [checks the location](#checking-the-location); `start` and `end` may be left out to [locate by pattern](#locating-by-pattern).
- `options` holds the refactoring's options, listed on its page, and the common ones.
  [Further locations](#several-locations) are options too.
- `location` may be omitted when the file contains selection markers (CLI and test runner).
- Opening a workspace [may run its build](correctness-and-refusal-principles.md#opening-a-workspace-may-run-its-build).

| Language | Workspace |
| --- | --- |
| C# | `.sln` / `.csproj` |
| C++ | `compile_commands.json`, required: without it macros and includes can't be resolved soundly, so the tool refuses |
| Python | project root, with the Python version in option [`python`](correctness-and-refusal-principles.md#one-version-at-a-time) unless the project names one |
| Java | Maven or Gradle build |
| TypeScript | `tsconfig.json` |
| Rust | `Cargo.toml` (a package or Cargo workspace) |
| Go | `go.mod` or `go.work` |

## Checking the location

Every location, each of several in one request too, takes `selectionPattern`: a regex describing the code the caller means to act on.

- For a range, it must match the whole selected text, `start` to `end`.
- For a cursor, it must match the whole token at the cursor (that the cursor is in or at the start of): an identifier, or a keyword such as the `for` of the loop to unroll.
  A cursor just after a name is not in it.
- With a capturing group, the group is the thing acted on, and the two rules above apply to it.
  The rest is context that must surround it: `var (count) = 0;` matches only that `count`.
- More than one capturing group, or an invalid regex, is refused with `invalid-selection-pattern`; use `(?:...)` for other groups.
- `.` also matches line breaks: `var total.*return total;` describes a long selection.
- The pattern sees the file without its byte order mark, and with every line break of the language (`\r\n`, or a lone `\r` where that ends a line) as `\n`.
- `^` and `$` match at the start and end of each line, and `\A` and `\z` (or the language's equivalents) at those of the file.
  JavaScript has neither `\A` nor `\z`, so there they are invalid; `(?<![\s\S])` and `(?![\s\S])` do the same.
- Each language uses its own regex engine.

The tool checks `selectionPattern` before anything else, except whether the refactoring needs [`experimental`](correctness-and-refusal-principles.md#experimental-refactorings).
On a mismatch it refuses with `selection-pattern-mismatch`; the message shows the text actually at the location and where in the file the pattern does match.
It never moves the selection there itself.

`selectionPattern` is optional in the protocol, for programs that take positions from a parser.
MCP tools require it.

## Locating by pattern

A location may give only `file` and `selectionPattern`.

- The pattern has exactly one capturing group, the thing acted on; any other number is refused with `invalid-selection-pattern`.
- It must match exactly once in the file, counting the non-overlapping matches of a left-to-right scan, and only those in which the group takes part.
  Otherwise the tool refuses with `pattern-not-found` (none) or `pattern-ambiguous` (more than one, listing where).
  It never picks one of several.
- A refactoring that takes a cursor puts it at the start of the group; one that takes a range takes the whole group.
  Its page says which.
- The location found is then [checked](#checking-the-location), so for a cursor the group must be the whole token.

## Several locations

A refactoring acts on `location`.
Further places are options whose value is a location or a list of locations:

| Option | Refactoring | Value |
| --- | --- | --- |
| `keep` | [Replace Duplicate Method with Call](refactorings/replace-duplicate-method.md) | one location: the method to keep; `location` is the duplicate, which is deleted |
| `additionalOccurrences` | [Extract Constant](refactorings/extract-constant.md), [Extract Variable](refactorings/extract-variable.md) | a list of locations: more occurrences to replace |

```json
{
  "refactoring": "extract-constant",
  "location": { "file": "src/Order.cs", "selectionPattern": "price \\* (0\\.2);" },
  "options": { "newName": "TaxRate", "additionalOccurrences": [ { "selectionPattern": "shipping \\* (0\\.2);" } ] }
}
```

- Each has the form of `location`, with its own `selectionPattern`, [checked](#checking-the-location) and [located](#locating-by-pattern) the same way.
- `file` defaults to that of `location`.
- A list's order means nothing, and a location given twice is refused.

The command line has [flags](library-cli-mcp-and-editor-interfaces.md#several-locations) for them, and tests have [labeled markers](test-case-format.md#labeled-markers).

## All occurrences

`allOccurrences` (optional, default `false`) makes a refactoring act on every match of the selected expression in its scope.
[Extract Variable](refactorings/extract-variable.md#all-occurrences), [Extract Constant](refactorings/extract-constant.md#all-occurrences) and [Extract IIFE](refactorings/extract-iife.md#all-occurrences) take it; each page says its scope.

**All or nothing:** the tool replaces every match or refuses; it never leaves one out, not even with a warning, since the caller may later change the one remaining expression expecting it to apply everywhere.

`location` selects any one match; which one makes no difference.
With `additionalOccurrences` too, the request is a [mistake](library-cli-mcp-and-editor-interfaces.md#mistakes-in-a-request); that option stays the way to replace only some.

### What is a match

A **match** is an expression with the same syntax tree as the selection, in which every name can refer to what it refers to in the selection.

- These make no difference: formatting, comments, needless parentheses, other spellings of the same literal value (`16` and `0x10`), a written `this.`, and a type or namespace name before a member where the language lets it be left out and the member is the same.
- A reader's apparent match that is none, because a name refers to something else or the operands of a commutative operator are swapped, stays, and the result warns about it with its location.
- An expression in which some name certainly refers to something else, such as a nested function's local hiding an outer one, is not a match, and stays.
  When the tool can't tell, it is a match, and one that can't be replaced.
- Non-expressions, such as comment or string text, are not matches.
- Part of a longer chain is a match only if it is a node of the tree: `a + b` is one in `a + b + c`, not in `c + a + b`.
- An assignment target or deletion written like the selection is not a match, having no value to replace.
  It may be a change of that value, which the refactoring's page covers.
- The target of a compound assignment or increment (`total += 1`) reads the value too, so it is a match that can't be replaced.

### The result

- A success has `replacedOccurrences`: the matches replaced, counting the selection; 1 when it is the only one, which also succeeds.
  Without `allOccurrences` it is left out.
- A refusal has one reason, with its location, for each match that can't be replaced and each change that stands in the way.
- Where the refactoring takes `additionalOccurrences` and replacing only some matches would succeed, the suggestion gives the options that do it, as the caller passes them.
- Other advice in the suggestion, such as another refactoring, appears only when following it would succeed on this code.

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

`commit` is in a command-line result only with `--commit-message` or `--commit`, and always in an MCP result (see [Commit messages](commit-message-generation.md)).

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

An edit to a `file` that does not exist creates it, with `newText` as its whole text: its `start` and `end` are both line 1, column 1, and it is the only edit to that file.

Every `file` in a result is relative to `workspaceRoot` and uses `/` on every OS.
`workspaceRoot` is absolute, in the OS's native form.

Reason codes are stable; messages may change.
New codes may be added in any version ([Releases](testing-releases-and-telemetry.md#releases)).

Each language defines its own codes, and its repo is their source of truth, documented where agents and `explain_refusal` can find them.
The spec lists and requires only these common ones; codes in examples are illustrative.

| Code | Meaning |
| --- | --- |
| `internal-verification-failed` | see [principles](correctness-and-refusal-principles.md) |
| `selection-pattern-mismatch`, `invalid-selection-pattern`, `pattern-not-found`, `pattern-ambiguous` | [Checking the location](#checking-the-location), [Locating by pattern](#locating-by-pattern) |
| `input-has-errors` | the code has errors or lacks something it needs; see [A workspace that compiles](correctness-and-refusal-principles.md#a-workspace-that-compiles), also for the Python tool, which uses a code of its own |
| `generated-code` | the change would edit code the tool recognizes as [generated](limitations.md#files-that-the-build-writes) |
| `several-file-names` | a file to edit has several names (hard or symbolic links) and the tool can't check the change under each; no tool has to [detect this](limitations.md#files-with-several-names) |
| `experimental-refactoring` | needs the option [`experimental`](correctness-and-refusal-principles.md#experimental-refactorings) |
| `not-a-git-repository`, `uncommitted-changes` | [`--commit`](commit-message-generation.md#committing) |

Common warnings:

| Warning | When |
| --- | --- |
| `framework-may-use` | a changed name is one a framework or test framework may look up, such as a name pytest collects ([Members with a role](correctness-and-refusal-principles.md#members-with-a-role)) |
| `comment-lost` | a comment or documentation is dropped ([Trivia](correctness-and-refusal-principles.md#trivia)) |
| `tool-may-read-comment` | a changed or removed comment, or its new text, looks like one a linter or other tool reads ([Comments that other tools read](refactorings/change-comment.md#comments-that-other-tools-read)) |
| `visible-outside-workspace` | outside code could be using a declaration that is renamed, removed, moved, or given another signature ([Visible outside the workspace](correctness-and-refusal-principles.md#visible-outside-the-workspace)) |
| `commit-failed` | [`--commit`](commit-message-generation.md#committing) |
