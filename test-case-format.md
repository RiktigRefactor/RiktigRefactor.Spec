# Test format

Every test is executable.
Both the input and the expected output must compile (where applicable), run, and pass an assertion.
This guarantees:

- (A) the code being refactored is legal and does what the test author thinks it does;
- (B) the refactored code still does the same thing.

## Layout

Each test case is a directory, so cross-file refactorings are first-class:

```
tests/rename/shadowing/inner-capture/
  case.json          # options, expected outcome, spec citations
  input/             # one or more source files, with selection markers
  expected/          # expected output files (omitted when a refusal is expected)
```

## case.json

The fields below are the shared vocabulary for a case's metadata.
A language repo may declare them in a `case.json` file or in its own test code (the C# repo uses a `[Fact]` per case, with the input and expected files still on disk in the directory layout above).

The refactoring is the one named by the case's directory (e.g. `rename/`).

```json
{
  "options": { "newName": "count" },
  "spec": ["C# §7.6 Scopes"],
  "notes": "Inner reference would be captured by an existing local."
}
```

- `options`: the refactoring's options.
  The runner adds `experimental` itself, so a case does not say whether its refactoring is still [experimental](correctness-and-refusal-principles.md#experimental-refactorings).
- `refuse` (optional): the refusal code the refactoring must return, e.g. `"refuse": "binding-would-change"`.
  Without `refuse`, the case expects success and has an `expected/` directory; with it, there is no `expected/` directory.
- `naiveShouldFail` (optional, default `false`): set on edge cases; the runner checks that the naive implementation fails this case (see [Assertions](#assertions)).
- `projects` (optional): for multi-project cases, an ordered map from project name to the names of the projects it references, e.g. `{ "Lib": [], "App": ["Lib"] }`.
  A project must be listed after the projects it references, and the last one is the program entry point.
  A file belongs to the project named by the first segment of its path in `input/` and `expected/` (e.g. `input/Lib/Base.cs`).
  Without `projects`, all files form one project.
- `warnings` (optional): warning codes the refactoring must report.
- `workspace` (optional): the build file that the case is loaded from, such as a `tsconfig.json` under another name.
- `links` (optional): symbolic links to make before the case runs, from the path of each link to the directory it leads to.
- `run` (optional): the file that the case runs, when it is not the one the runner would take.
- `nodeArguments` (optional, TypeScript): arguments for Node.js before that file.
- `hasErrors` (optional, default `false`): `true` for a program that has compile errors on purpose (see [A workspace that compiles](correctness-and-refusal-principles.md#a-workspace-that-compiles)); the runner requires the others to have none.
  Each language repo says how its runner reads these last five.
- `spec`: language-specification sections the case covers.
- `notes` (optional): why the case exists.

Every test cites the language-specification sections it covers, so we can report which sections lack tests.

### Citations

Each language defines its own way of citing its language specification, and documents it in its repo, including which edition or draft its section numbers follow.
The examples below show the idea: the language, the section's ID, and its title, so the coverage report can catch a wrong section ID.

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

Markers are ordinary comments, so files remain valid with markers in place.

### Python (and other languages with line comments only)

Single-line selection: a trailing comment that quotes the selected text.

```python
total = price * qty + shipping  # [price * qty]
total = x + x                    # [x]#2      <- second occurrence
print(count)                     # |count     <- cursor at start of "count"
```

Multi-line selection: whole lines between marker lines.

```python
# [
a = f(x)
b = g(a)
# ]
```

Multi-line selections start and end on line boundaries.

### Labeled markers

A marker with a label gives one of the [further locations](request-and-result-protocol.md#several-locations) of the request.
The label is the name of the option, followed by a colon.

- With block comments: `/*keep:|*/` for a cursor, and `/*additionalOccurrences:[*/` … `/*additionalOccurrences:]*/` for a range.
- With line comments: the label comes after the `#`.

  ```python
  def area(w, h):  # keep: |area
  a = 60 * rate    # [60]
  b = 60 * count   # additionalOccurrences: [60]
  ```

  Several trailing markers on one line follow each other: `# [x]#1 # additionalOccurrences: [x]#2`.
  A multi-line selection is between `# additionalOccurrences: [` and `# additionalOccurrences: ]`.

Repeating the label of an option that takes a list adds to the list.
Any file in `input/` can have labeled markers, not only the one with the main selection.

[`allOccurrences`](request-and-result-protocol.md#all-occurrences) has no markers: a case gives it in `options`, and marks only the selection.
For a refusal with several reasons, `refuse` is the code of the first.

### Handling

The runner removes markers before invoking the refactoring.
Expected output contains no markers.
A case has one selection without a label (batch tests use a JSONL file instead; see below).

## Assertions

- Every input asserts something about the code being refactored, checked when the program runs, so that if the refactoring changes that code's behavior, the assertion fails.
  An assertion that holds whatever the refactored code does is not enough.
- Printing is not an assertion: the runner does not compare the output of the input and the output programs.
- For order-sensitive behavior, test code appends to a trace log and asserts on the whole trace.
  This catches double evaluation and reordering.
- For identity, timing, and other behavior that is easy to only print, assert on it directly, for example that two references are the same object, or that a trace shows when an initializer ran.
- **Assertions must be able to fail.** Each refactoring keeps a deliberately naive implementation.
  CI checks that every edge-case test (`naiveShouldFail`) fails under the naive version (cheap mutation testing).
  A test that passes under the naive version is flagged.

## What the runner checks

1. The input runs and passes its assertion.
   (Failure = bad test.)
1. The refactoring produces the expected outcome (success or the specified refusal code).
1. Output matches `expected/` exactly, trivia included.
   (Mismatch with a passing step 4 = cosmetic issue.)
1. The output runs and passes its assertion.
   (Failure = correctness bug, highest severity.)

## Batch tests

```
tests/batch/swap/
  case.json
  actions.jsonl      # one request per line, locations relative to input/
  input/
  expected/
```

Required batch cases: textual overlap, name collision (`a→c`, `b→c`), swap (`a→b`, `b→a`), IIFE containing a renamed reference.
Property: for batches with no interactions, any ordering of lines gives the same result.

## Sources of tests

- Hand-written and model-generated edge cases, guided by a systematic review of each language specification.
  No human review is required for model-generated tests; the executable assertion plus the naive-implementation mutation check is the bar.
- Mechanical fuzzing over open-source GitHub code (see [testing-releases-and-telemetry.md](testing-releases-and-telemetry.md)).
