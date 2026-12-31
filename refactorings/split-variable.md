# Split Variable

(Fowler: *Split Variable*, also called *Split Temporary Variable*.)

Give one assignment of a local variable that is assigned more than once, and the reads that only that assignment reaches, a new variable.

## Before

```python
def score(first, second):
    player_number = 1
    if player_number == 1:
        result = first
    player_number = 2
    if player_number == 1:
        result = second
    return result
```

## After

Split at the second assignment, `newName`: `second_player`.

```python
def score(first, second):
    player_number = 1
    if player_number == 1:
        result = first
    second_player = 2
    if second_player == 1:
        result = second
    return result
```

[Unroll Loop](unroll-loop.md) leaves code like the *Before*; Inline Variable and [Simplify Constant Condition](simplify-constant-condition.md) can then follow.

## Input

- A cursor on the target of an assignment of a whole value (`name = value`) to a local variable.
- `newName`: the name of the new variable.

## Generated form

- The assignment becomes the new variable's first binding: in Python a plain assignment; where variables are declared, a declaration with the old variable's declared type (not the value's, which can change overloads or inference), such as `T newName = value;`.
- Every read that the assignment reaches is renamed: those after it in its block, up to the next assignment of a whole value to the variable in the same block, and those in that next assignment's value.
- Reads in the assignment's own value keep the old name, and so does everything else.

## Preconditions (refuse otherwise)

The tool must prove that the assignment is the only definition that reaches each renamed read, and that it reaches no read that keeps the old name.
A simple sound rule:

- The variable is a local of a function (not a field, global, or module variable), and stays one after the split (in Python, the assignment is not its only binding while it has other uses).
- The assignment assigns it as a whole: not a compound assignment such as `+=`, not a destructuring or chained assignment, not through a reference.
- The assignment is not in the body of a loop, including one made by a backward jump (`goto` in C, C++, C#, and Go).
- Assigning the variable runs no code of its own and ends no object's life observably: in C++ the type is trivially copyable and trivially destructible, and in Rust it has no drop glue.
- Between the assignment and the next whole assignment in its block, the variable is only read: not assigned in a nested statement, by a compound assignment, a loop variable, a pattern, a `catch` or `except` variable, an assignment expression, or an `out`/`ref` argument, and not deleted.
- When the block has no next whole assignment, no read of the variable comes after the block, including through an exception that a handler or a `finally` catches.
  A tool may accept such a read when both hold:
  - the block always leaves the function, because it ends with `return`, with throwing an exception, or with an `if` statement whose every branch does (an `else` is required);
  - nothing around the assignment can catch, observe or suppress an exception, as in the next point.
- When it has one, a read after it is accepted only if no `try`, `using`/`with`, or other construct around the assignment can catch, observe or suppress an exception that skips it to a place that reads the variable.
- No closure, lambda, local function, local class, or comprehension uses the variable, and nothing takes its address or a reference to it.
- `newName` is a [new name](../correctness-and-refusal-principles.md#new-names) in the function and in code nested in it.
- No code reads the variable by its spelling (`eval`, `locals()`, reflection over the frame), and no renamed read has [observed source text](../correctness-and-refusal-principles.md#observed-source-text), C# `nameof` included.
  `[CallerArgumentExpression]` is refused also with `allowCallerInfoChanges`.
- The split creates no unused-variable error (Go: both variables must still be read).

### Python

- Only `name = value` with a single plain-name target; names declared `global` or `nonlocal` are refused.
- `try`, `except*`, and `with` (including `async with`) statements around the assignment count as places that can catch an exception.
- Zero-argument `super()` reads the function's first parameter, also from a comprehension or under another name (`parent = super`).
  So refuse to split the first parameter of any function that uses the name `super` or `__class__`.

## Safety argument

*What changes:* one assignment writes a new variable instead of the old one, and the reads that see its value read the new one.

- The assignment is the only definition that reaches a renamed read, and reaches no other, through order, loop, jump or exception.
- No closure, reference or lookup by spelling uses the variable, and nothing used the new name.
- No expression moves, assigning runs no code of its own, and the new variable has the old one's type.

*Assumptions:* [when the runtime frees an object](../limitations.md#when-the-runtime-frees-an-object).

## Edge cases that must be handled (tests required)

- Each refusal above.
- An assignment in a loop body, with a read before it that sees the previous iteration's value.
- An exception that skips the next assignment and is caught by a `try` or suppressed by a `with` around it.
- A read in an exception handler of a `try` whose body holds the assignment.
- A closure that reads or writes the variable, defined before or after the assignment.
- An assignment that is the variable's only binding, with a read before it.
