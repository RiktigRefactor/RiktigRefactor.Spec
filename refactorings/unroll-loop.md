# Unroll Loop

Replace a loop that runs a small, known number of times with one copy of its body per iteration, each preceded by the binding of the loop variable to that iteration's value.

The refactoring only unrolls.
It does not simplify code that the known values make constant (an `if (i == 1)` stays as it is); that is a separate step, [Simplify Constant Condition](simplify-constant-condition.md).

## Input

- A cursor on the header of a loop (for example on the `for` keyword).

## Accepted loops

The iteration values must be known from the source text alone, with no evaluation that could be observed:

- a counting loop or range over integer literals (`for (int i = 0; i < 3; i++)` with a body that does not assign `i`, Python `range(1, 3)`, Rust `0..3`, Go `range 3`), or
- a loop over a literal array, list, or tuple whose elements are literals.

The number of iterations is at least 1 and at most a small cap (10 in the reference implementations), so the code does not grow without bound.
A loop that never runs is refused rather than deleted.

The loop variable is a single name (no destructuring).

## Generated form

Each copy binds the loop variable the way the loop did, then runs the body unchanged:

- Where the loop variable belongs to the enclosing scope and keeps its value after the loop, each copy is preceded by an assignment to that same variable, so it exists afterwards, and closures in the body still share one variable.
  - A loop over values (Python `for`) leaves the variable with the last iteration's value, so nothing follows the last copy.
  - A counting loop whose variable is declared before the loop (`int i; for (i = 0; i < 3; i++)`), or is a TypeScript `var`, ends when the update has made the condition false.
    So an assignment of that value (`i = 3;`, not the last iteration's 2) follows the last copy.
- Where each iteration has its own variable (C# `foreach`, Java's enhanced `for`, a C++ range-based `for`, TypeScript `for (const x of ...)` and `for (let ...)`, Go 1.22 and later, Rust), each copy is a block that declares a fresh variable, so a closure created in one copy captures that copy's variable:

```csharp
// Before
foreach (var player in new[] { 1, 2 }) { Score(player); }

// After
{ var player = 1; Score(player); }
{ var player = 2; Score(player); }
```

- Where a counting `for` declares one variable that all its iterations share (C#, Java, C++), the copies are either blocks that each declare a fresh variable, or one block that declares the variable once and assigns it before each copy.
  Both do the same, because the preconditions refuse a body that could tell one variable from several.

Substituting the value for the variable is not the generated form: it changes behavior when the body assigns the variable, when a closure captures it, or when code after the loop reads it.

An `else` or "completed normally" clause (Python `for ... else`) follows the last copy; it runs whenever the loop finishes without `break`.

### Python

```python
# Before
for player_number in range(1, 3):
    if player_number == 1:
        points = self.player1_points
    else:
        points = self.player2_points
    result += NAMES[points]

# After
player_number = 1
if player_number == 1:
    points = self.player1_points
else:
    points = self.player2_points
result += NAMES[points]
player_number = 2
if player_number == 1:
    points = self.player1_points
else:
    points = self.player2_points
result += NAMES[points]
```

- The loop is a `for` (not `async for`) over the builtin `range` with 1 to 3 int literals, or over a tuple or list display of literals (and tuples of literals).
- A `for` binds its target exactly like an assignment in the same scope (a function local, a global, or a class attribute in a class body), so the assignment form preserves name binding, `global` declarations, and private-name mangling.
- `range` must be the builtin: refuse when the program binds the name, when the loop is in a class body (a metaclass's `__prepare__` can fill the namespace), when the module has a star import, when a submodule of the package is named `range`, when code may set the module's globals by spelling, or when the workspace uses the `builtins` module or `__builtins__`.
- A value from `range` becomes a literal, so its object identity could change: accept only values that [CPython shares](../behavior-change-hazards.md#h-12-identity-of-objects-and-functions).
- Refuse a `global` or `nonlocal` declaration in the body (repeating one after the name is used does not compile), and an annotated assignment outside a function (its annotation is recorded in `__annotations__`).
- The header and `else:` lines go away; a comment on them is dropped, with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)).
  Comments in the body are repeated with each copy.
- Lines inside multi-line strings are not re-indented.

## Preconditions (refuse otherwise)

- The cursor is on the header of a supported loop.
- The iteration values are literals, or a range over integer literals, and producing them has no observable effect: the range function or type is the language's own, not a user definition that shadows it.
- The iteration count is between 1 and the cap.
- No `break` or `continue` (including labeled ones, and Go's `goto` to a label in the loop) targets the loop; `break` and `continue` of a loop nested in the body are fine.
- The body does not assign the variable of a counting loop whose update reads it (for `for (i = 0; i < 3; i++)`, the next value depends on the body).
  Nothing else that can run during a counting loop writes the variable either, such as a function that the body calls and that captured a variable declared before the loop.
- The body of a counting loop that declares one variable for all its iterations (C#, Java, C++) does not take the variable's address or make a reference to it, which could outlive the iteration.
- Repeating the body is valid: it contains nothing that is [separate at each place](../correctness-and-refusal-principles.md#separate-at-each-place), such as a C# lambda or a C++ `static` local.
  Other declarations that may appear only once in a scope (Python `global`/`nonlocal`, Go labels) are refused or put in per-copy blocks where the language allows it.
- Re-indenting the body does not change it (see [Re-indenting](../correctness-and-refusal-principles.md#re-indenting)).
- Trivia on lines that are removed (the loop header, `else`) can be kept, or is dropped with the warning `comment-lost`.
