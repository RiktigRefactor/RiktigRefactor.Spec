# Test format

Every test is executable: input and expected output must compile (where applicable), run, and pass an assertion.

## Layout

Each test case is a directory, so cases can span files:

```
tests/rename/shadowing/inner-capture/
  case.json          # options, expected outcome, spec citations
  input/             # one or more source files, with selection markers
  expected/          # expected output files (omitted when a refusal is expected)
```

## case.json

These fields are the shared vocabulary for case metadata, declared in `case.json` or in the language repo's test code (C# uses a `[Fact]` per case, with input and expected files on disk as above).
The case's directory names the refactoring (e.g. `rename/`).

```json
{
  "options": { "newName": "count" },
  "spec": ["C# §7.6 Scopes"],
  "notes": "Inner reference would be captured by an existing local."
}
```

| Field | Meaning |
| --- | --- |
| `options` | The refactoring's options. The runner adds [`experimental`](correctness-and-refusal-principles.md#experimental-refactorings) itself. |
| `refuse` (optional) | The refusal code that must be returned, e.g. `"refuse": "binding-would-change"`. Then there is no `expected/`; without it the case expects success and has one. |
| `naiveShouldFail` (optional, default `false`) | Set on edge cases; the runner checks that the naive implementation [fails](#assertions) them. |
| `selectionPattern` (optional) | Finds the selection [by pattern](request-and-result-protocol.md#locating-by-pattern), where markers can't, such as a Python comment after code. |
| `projects` (optional) | For multi-project cases: ordered map from project name to the names it references, e.g. `{ "Lib": [], "App": ["Lib"] }`. Referenced projects come first; the last is the entry point. The first path segment in `input/` and `expected/` names a file's project (`input/Lib/Base.cs`). Without it, one project. |
| `warnings` (optional) | Warning codes the refactoring must report. |
| `workspace` (optional) | The build file to load, such as a `tsconfig.json` under another name. |
| `links` (optional) | Symbolic links to make before the run, from each link's path to the directory it leads to. |
| `run` (optional) | The file the case runs, if not the runner's default. |
| `nodeArguments` (optional, TypeScript) | Arguments for Node.js before that file. |
| `hasErrors` (optional, default `false`) | `true` for a program with deliberate compile errors ([A workspace that compiles](correctness-and-refusal-principles.md#a-workspace-that-compiles)); the runner requires others to have none. |
| `spec` | Language-specification sections covered. |
| `notes` (optional) | Why the case exists. |

Each language repo says how its runner reads `workspace`, `links`, `run`, `nodeArguments` and `hasErrors`.
Every test cites the sections it covers, so sections without tests can be reported.

### Citations

Each language defines and documents its citation form, including which edition or draft its section numbers follow.
Examples (language, section ID, title, so a wrong ID gets caught):

| Language | Reference (each language repo has the final say) | Example |
| --- | --- | --- |
| C# | The [C# standard](https://github.com/dotnet/csharpstandard) (ECMA-334) | `C# §12.6.4 Overload resolution` |
| C# (not yet in the standard) | The Microsoft feature specification, by name | `C# feature: extension members` |
| C++ | The standard's stable section names | `C++ [over.match]` |
| Python | The [Language Reference](https://docs.python.org/3/reference/) | `Python §4.2.2 Resolution of names` |
| Java | The [Java Language Specification](https://docs.oracle.com/javase/specs/) | `Java §15.12.4 Run-Time Evaluation of Method Invocation` |
| TypeScript | [ECMA-262](https://tc39.es/ecma262/) for runtime behavior; TypeScript has no current specification, so type-system features are cited by name | `ECMAScript §13.3.6 Function Calls`, `TypeScript feature: contextual typing` |
| Rust | [The Rust Reference](https://doc.rust-lang.org/reference/), by page title | `Rust: Method-call expressions` |
| Go | [The Go Programming Language Specification](https://go.dev/ref/spec), by section title | `Go: Order of evaluation` |

## Selection markers

### C# and C++ (and other languages with block comments)

- Range: `/*[*/` … `/*]*/`
- Cursor: `/*|*/`

Markers are comments, so files stay valid.

### Python (and other languages with line comments only)

Single-line selection: a trailing comment quoting the selected text.

```python
total = price * qty + shipping  # [price * qty]
total = x + x                    # [x]#2      <- second occurrence
print(count)                     # |count     <- cursor at start of "count"
```

Multi-line selection: whole lines between marker lines, so it starts and ends on line boundaries.

```python
# [
a = f(x)
b = g(a)
# ]
```

### Labeled markers

A labeled marker gives a [further location](request-and-result-protocol.md#several-locations); the label is the option's name and a colon.

- Block comments: `/*keep:|*/` for a cursor, `/*additionalOccurrences:[*/` … `/*additionalOccurrences:]*/` for a range.
- Line comments: the label follows the `#`.

  ```python
  def area(w, h):  # keep: |area
  a = 60 * rate    # [60]
  b = 60 * count   # additionalOccurrences: [60]
  ```

  Several trailing markers on a line follow each other: `# [x]#1 # additionalOccurrences: [x]#2`.
  A multi-line selection is between `# additionalOccurrences: [` and `# additionalOccurrences: ]`.

Repeating the label of a list option adds to the list.
Any file in `input/` can have labeled markers.

[`allOccurrences`](request-and-result-protocol.md#all-occurrences) has no markers: give it in `options`, and mark only the selection.
For a refusal with several reasons, `refuse` is the first's code.

### Handling

The runner removes markers before invoking the refactoring; expected output has none.
A case has one selection without a label.

## Assertions

- Every input asserts something about the code being refactored, checked at run time, that fails if the refactoring changes that code's behavior.
  An assertion that holds whatever the refactored code does is not enough, and printing is not an assertion: the runner does not compare program output.
- For order-sensitive behavior (double evaluation, reordering), append to a trace log and assert on the whole trace.
- Assert directly on identity, timing and the like, e.g. that two references are the same object, or a trace of when an initializer ran.
- **Assertions must be able to fail.** Each refactoring keeps a deliberately naive implementation, and CI checks that every `naiveShouldFail` case fails under it.
  A test that passes under it is flagged.

## What the runner checks

1. The input runs and passes its assertion.
   (Failure = bad test.)
1. The refactoring gives the expected outcome (success or the refusal code).
1. Output matches `expected/` exactly, trivia included.
   (Mismatch with a passing step 4 = cosmetic issue.)
1. The output runs and passes its assertion.
   (Failure = correctness bug, highest severity.)

## Sources of tests

- Hand-written and model-generated edge cases, guided by systematic review of each language specification.
  Model-generated tests need no human review; the executable assertion and naive-implementation check are the bar.
- [Fuzzing](testing-releases-and-telemetry.md#fuzzing) over open-source code.
