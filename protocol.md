# Protocol

One JSON schema is shared by every language and every interface (library, CLI, MCP, language server).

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
- `location` may be omitted when the file contains selection markers (the CLI and test runner accept this).
- Workspace: C# `.sln`/`.csproj`; C++ `compile_commands.json` (required: without it, macros and includes cannot be resolved soundly, so the tool refuses); Python project root plus interpreter path; Java Maven or Gradle build; TypeScript `tsconfig.json`; Rust `Cargo.toml` (a package or a Cargo workspace); Go `go.mod` or `go.work`.

## Checking the location

Every location, including each of several in one request, takes `selectionPattern`: a regular expression describing the code the caller means to act on.

- For a range, it must match the whole selected text, from `start` to `end`.
- For a cursor, it must match the whole identifier at the cursor, such as the name of the symbol or method.
- If it has a capturing group, the group is the thing acted on, and the two rules above apply to the group.
  The rest of the pattern is context that must surround it: `var (count) = 0;` matches only that `count`.
  A pattern with more than one capturing group is refused; use non-capturing `(?:…)` groups for anything else.
- `.` also matches line breaks, and line breaks are matched as `\n`, so `var total.*return total;` can describe a long selection.
- Each language uses its own regex engine.

The tool checks `selectionPattern` before anything else.
On a mismatch it refuses, and the message shows the text actually at the location and the places in the file where `selectionPattern` does match.
It never moves the selection to one of them itself.

`selectionPattern` is optional in the protocol, because editors compute positions reliably.
MCP tools require it.

## Result

Success:

```json
{
  "status": "success",
  "workspaceRoot": "/home/ana/shop",
  "edits": [ { "file": "src/Foo.cs", "start": {...}, "end": {...}, "newText": "count" } ],
  "warnings": [ { "code": "trivia-moved", "message": "...", "location": {...} } ],
  "commit": { "subject": "...", "body": "...", "trailer": "Refactor: ..." }
}
```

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
New codes may be added in any minor version, so clients must handle codes they don't recognize (see [Releases](process.md#releases)).

Each language defines its own reason codes, because the hazards differ by language.
The spec does not list or require any code other than `internal-verification-failed` and those of `--commit`; codes in examples, such as the one above, are illustrative.
Each language repo is the source of truth for its codes, and documents them where agents and `explain_refusal` can find them.
Only `internal-verification-failed` and the codes of `--commit` are common to all languages (see [principles.md](principles.md) and [commits.md](commits.md#committing)).
The codes of `--commit` are `not-a-git-repository`, `uncommitted-changes` and `commit-unsupported-for-batch`; the warning `commit-failed` goes with them.

## Batch mode

Input: JSON Lines, one request per line.
The workspace is loaded once.

**Snapshot semantics only.** Every location refers to the original files.
The tool maps each location through the edits of other actions.
There is no sequential mode.

### Conflicts

- **Textual overlap**: two actions edit overlapping ranges.
- **Semantic interaction**: edits that don't overlap still change each other's meaning, e.g.
  `a→c` and `b→c` in the same scope; an IIFE capturing a variable renamed by another action (must use the new name).
- **Swaps** (`a→b`, `b→a`) are valid under snapshot semantics and are supported.

Each action is checked against the snapshot, and then the **combined result** gets a final re-binding check.
Failures report which actions interact (see `conflictsWith` below).

### Failure modes

- `--atomic` (default): if any action refuses or conflicts, nothing is applied.
- `--best-effort`: apply all actions that succeed without conflict; report the rest.

### Output

```json
{
  "status": "partial",
  "workspaceRoot": "/home/ana/shop",
  "edits": [ ... ],
  "results": [
    { "line": 1, "refactoring": "rename", "status": "success", "edits": [ ... ] },
    { "line": 2, "refactoring": "rename", "status": "refused", "reasons": [ ... ], "conflictsWith": [1] }
  ]
}
```

- `status` is `success` when every action is applied, `partial` when `--best-effort` applies only some of them, and `refused` when nothing is applied.
- `edits` are the combined edits to apply, relative to the original files.
  They are empty when `status` is `refused`.
- `results` has one entry per request, in input order.
  Each holds the request's 1-based `line` in the input, its `refactoring`, and the protocol [result](#result) for that action, without `workspaceRoot`.
  A successful action's `edits` are its share of the combined edits.
- In a refused atomic batch, the actions that would have succeeded still report `success` and their edits, so a client can see which actions caused the refusal.
- An action refused because it conflicts with others has `conflictsWith`: the `line`s of those actions.
  When two actions conflict, the one later in the input is refused, so dropping it resolves that conflict.
  The reason codes for conflicts are language-specific, like every other code.
