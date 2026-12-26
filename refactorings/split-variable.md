# Split Variable

(Fowler: *Split Variable*, also called *Split Temporary Variable*.)

Give one assignment of a local variable that is assigned more than once, and the reads that only that assignment reaches, a new variable.
After the split, each variable has one meaning, so it can be renamed or inlined on its own.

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

[Unroll Loop](unroll-loop.md) leaves code like the *Before*; Inline Variable then inlines each variable, and [Simplify Constant Condition](simplify-constant-condition.md) then folds `if 1 == 1`.

## Input

- A cursor on the target of an assignment of a whole value (`name = value`) to a local variable.
- `newName`: the name of the new variable, chosen by the caller.

## Generated form

- The assignment becomes the new variable's first binding: in Python a plain assignment to `newName`; where variables are declared, a declaration with the old variable's declared type (not the value's type, which can change overload resolution or inference), such as `T newName = value;`.
- Every read that the assignment reaches is renamed: the reads after it in its block, up to the next assignment of a whole value to the variable in the same block, and the reads in that next assignment's value.
- Reads in the assignment's own value read the earlier value and keep the old name.
- Nothing else changes; the old variable keeps its other assignments and reads.

## Preconditions (refuse otherwise)

The tool must prove that the assignment is the only definition that reaches each renamed read, and that it reaches no read that keeps the old name.
A simple sound rule, enough for the common cases:

- The variable is a local of a function (not a field, global, or module variable), and the assignment assigns it as a whole (not a compound assignment such as `+=`, not a destructuring or chained assignment, not through a reference).
- The assignment is not in the body of a loop: on the next iteration, its value could reach earlier statements of the body, the loop condition, or the update.
  A backward jump (`goto` in C, C++, C#, and Go) makes a loop too.
- Assigning the variable runs no code of its own and ends no object's life in a way that the program can observe, since the new variable is initialized instead and the old one keeps its value: in C++ the type is trivially copyable and trivially destructible, and in Rust it has no drop glue.
- Between the assignment and the next whole assignment in its block, the variable is only read: not assigned in a nested statement, by a compound assignment, a loop variable, a pattern, a `catch` or `except` variable, an assignment expression, or an `out`/`ref` argument, and not deleted.
- When the block has no next whole assignment, no read of the variable comes after the block (where the value could flow, including through an exception that a handler or a `finally` catches).
  A tool may accept such a read when the block always leaves the function, because it ends with `return`, with throwing an exception, or with an `if` statement whose every branch does (an `else` is required), and when nothing around the assignment can catch or observe an exception, as in the next point.
- When it has one, a read after it is accepted only if no exception can skip it to a place that reads the variable: no `try`, `using`/`with`, or other construct around the assignment can catch or observe the exception, or suppress it.
- No closure, lambda, local function, local class, or comprehension uses the variable, and nothing takes its address or a reference to it: they could read or write it at any time.
- The variable stays a local of the function after the split (in Python, the assignment is not its only binding while it has other uses).
- `newName` follows the rules of [New names](../correctness-and-refusal-principles.md#new-names), in the function and in code nested in it.
- No code reads the variable by its spelling or its source text: `eval`, `locals()`, reflection over the frame, and source-text features such as Python's f-string `=` fields, C# `nameof` and `[CallerArgumentExpression]` (refused also with `allowCallerInfoChanges`).
- The language must not read the variable implicitly: in Python, zero-argument `super()` reads the function's first parameter, so splitting that parameter is refused where `super()` could run in the function (see [Python](#python)).
- The split must not create an unused-variable error (Go: both variables must still be read).

## Python

- Only `name = value` with a single plain-name target; module and class variables, and names declared `global` or `nonlocal`, are refused.
- `try`, `except*`, and `with` (including `async with`) statements around the assignment count as places that can catch an exception: a `with` statement's context manager can suppress it.
- An f-string `=` field and a template string interpolation show the source text, so a renamed read inside one is refused.
  Whitespace, closing parentheses, and comments can come between the expression and the `=`.
- Zero-argument `super()` also reads the first parameter from inside a comprehension, which can run in the function's own frame, and under another name (`parent = super`) where the function uses `__class__`.
  Refusing to split the first parameter of any function that uses the name `super` or `__class__` covers them all.
- The old variable keeps its earlier value until it is assigned again or the function returns, and the new one keeps its value past the old variable's next assignment, which can delay a finalizer; that is a [limitation](../limitations.md#when-the-runtime-frees-an-object).

## Safety argument

*What changes:* one assignment writes a new variable instead of the old one, and the reads that see its value read the new one.

1. *Same value at each renamed read.*
   The preconditions make the assignment the only definition that reaches the read: nothing between them writes the variable, and no path reaches the read without the assignment.
1. *Same value at every other read.*
   The assignment reaches none of them, neither in order, nor through a loop, a jump or an exception, so it does not matter that the old variable keeps its earlier value.
1. *Nobody else sees the variable.*
   No closure, reference or lookup by spelling uses it.
1. *Same evaluation.*
   No expression moves, and assigning or initializing the variable runs no code of its own.
   The new variable has the old one's type, so conversions and overloads stay.
1. *No other name changes.*
   Nothing in the function used or declared the new name.

*Assumptions:* [when the runtime frees an object](../limitations.md#when-the-runtime-frees-an-object) is not behavior.

## Edge cases that must be handled (tests required)

- A read after the next assignment, which keeps the old name, and a read in the next assignment's value, which is renamed.
- An assignment in a loop body, with a read before it that sees the previous iteration's value.
- A read after the end of the assignment's block (the value flows out of an `if` branch).
- An exception that skips the next assignment and is caught by a `try` or suppressed by a `with` statement around it.
- A read in an exception handler of a `try` whose body holds the assignment.
- A closure that reads or writes the variable, defined before or after the assignment.
- A compound assignment, a nested assignment, a deletion, an assignment expression, and a loop variable between the assignment and the next one.
- A new name that is already used in the function, including a global or builtin it reads.
- An assignment that is the variable's only binding, with a read before it.
- Reads of the variable by spelling or source text.
- Python: a first parameter with `super()` called directly, in a comprehension, and under another name.
