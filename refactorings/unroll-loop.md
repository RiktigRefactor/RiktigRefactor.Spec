# Unroll Loop

Replace a loop that runs a small, known number of times with one copy of its body per iteration, each preceded by the binding of the loop variable to that iteration's value.

Code that the known values make constant, such as `if (i == 1)`, stays; [Simplify Constant Condition](simplify-constant-condition.md) is a separate step.

## Input

- A cursor on the header of a loop (for example on the `for` keyword).

## Accepted loops

The iteration values must be known from the source text alone:

- a counting loop or range over integer literals (`for (int i = 0; i < 3; i++)`, Python `range(1, 3)`, Rust `0..3`, Go `range 3`), or
- a loop over a literal array, list, or tuple whose elements are literals.

The number of iterations is from 1 to a small cap (10 in the reference implementations).
A loop that never runs is refused rather than deleted.

The loop variable is a single name (no destructuring).

## Generated form

Each copy binds the loop variable the way the loop did, then runs the body unchanged:

- Where the loop variable belongs to the enclosing scope and keeps its value after the loop, each copy is preceded by an assignment to that same variable.
  - After a loop over values (Python `for`), nothing follows the last copy.
  - A counting loop whose variable is declared before the loop (`int i; for (i = 0; i < 3; i++)`), or is a TypeScript `var`, leaves the value that made the condition false.
    So an assignment of it (`i = 3;`) follows the last copy.
- Where each iteration has its own variable (C# `foreach`, Java's enhanced `for`, a C++ range-based `for`, TypeScript `for (const x of ...)` and `for (let ...)`, Go 1.22 and later, Rust), each copy is a block that declares a fresh variable.
  So `foreach (var player in new[] { 1, 2 }) { Score(player); }` becomes:

  ```csharp
  { var player = 1; Score(player); }
  { var player = 2; Score(player); }
  ```

- Where a counting `for` declares one variable that all its iterations share (C#, Java, C++), the copies are either blocks that each declare a fresh variable, or one block that declares the variable once and assigns it before each copy.

Never substitute the value for the variable: the body may assign or capture it, and later code may read it.

An `else` or "completed normally" clause (Python `for ... else`) follows the last copy.

### Python

#### Before

```python
for player_number in range(1, 3):
    result += points(player_number)
```

#### After

```python
player_number = 1
result += points(player_number)
player_number = 2
result += points(player_number)
```

- The loop is a `for` (not `async for`) over the builtin `range` with 1 to 3 int literals, or over a tuple or list display of literals (and tuples of literals).
- `range` must be the builtin.
  Refuse when:
  - the program binds the name, or a submodule of the package is named `range`;
  - the loop is in a class body (a metaclass's `__prepare__` can fill the namespace);
  - the module has a star import;
  - code may set the module's globals by spelling;
  - the workspace uses the `builtins` module or `__builtins__`.
- Refuse a `global` or `nonlocal` declaration in the body (repeating one after the name is used does not compile), and an annotated assignment outside a function (its annotation is recorded in `__annotations__`).
- Comments in the body are repeated with each copy.

## Preconditions (refuse otherwise)

- The cursor is on the header of a [supported loop](#accepted-loops).
- Producing the values has no observable effect: the range function or type is the language's own, not a user definition that shadows it.
- No `break` or `continue` (including labeled ones, and Go's `goto` to a label in the loop) targets the loop; those of a loop nested in the body are fine.
- The body does not assign the variable of a counting loop whose update reads it.
  Nothing else that can run during a counting loop writes the variable either, such as a function that the body calls and that captured a variable declared before the loop.
- The body of a counting loop that declares one variable for all its iterations (C#, Java, C++) does not take the variable's address or make a reference to it.
- The body contains nothing that is [separate at each place](../correctness-and-refusal-principles.md#separate-at-each-place).
  Other declarations that may appear only once in a scope (Python `global`/`nonlocal`, Go labels) are refused or put in per-copy blocks where the language allows it.
- [Re-indenting](../correctness-and-refusal-principles.md#re-indenting) the body does not change it.

Comments on lines that are removed (the loop header, `else`) are kept, or dropped with the warning [`comment-lost`](../correctness-and-refusal-principles.md#trivia); Python drops them.

## Safety argument

*What changes:* the loop's own steps (producing a value, testing, counting) are gone, and the body is written once for each time it ran.

- The values follow from literals alone, and nothing that runs in the loop can change them.
- The loop's steps have no effect and cannot fail.
- Each copy has the same statements, whose names bind as before.
- Nothing jumps to the loop, so the copies run one after the other, and a `return` or an exception leaves the rest out.
- Each copy starts with the variable that the loop would give it, new or shared, with the same value and type, and a variable that outlives the loop ends with the same value.

*Assumptions:* [line numbers](../limitations.md#line-numbers-change), [object identity of equal literals](../limitations.md#object-identity-of-equal-literals).

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- One iteration, the largest accepted number, one more than that, and none (the last two refused).
- Counting down, with a step other than 1, and with `<=`.
- The loop variable read after the loop: Python `for`, and a counting loop whose variable is declared before it.
- A function called by the body that writes the variable of a counting loop (refused), and a body that assigns the variable of a loop over values.
- `break` and `continue` in a nested loop or `switch`; a `return` in the body; an `else` clause (Python).
- A closure in the body that captures the loop variable: accepted in TypeScript, Go and Python, with one variable or several as in the loop.
- A C#, Java or C++ lambda in the body that captures nothing, with a comparison of the objects from two iterations (refused); a C++ `static` local (refused).
- A body that declares a local, whose name each copy declares again.
- A comment in the header, and a multi-line string in the body.
