# Return from Each Branch

When each branch of an `if` statement ends by assigning the same local variable, and the statement right after the `if` returns that variable, return the value from each branch instead.
The assignments at the ends of the branches become `return` statements, and the `return` after the `if` is deleted.

Other assignments to the variable stay, including earlier ones whose value a branch still reads.
Follow it with Inline Variable or Remove Dead Assignment to remove them.

## Input

- A cursor on the variable in the `return` statement, or on the target of the last assignment of one of the branches.

## Generated form

### Before

```python
def score(game):
    result = ""
    if game.is_tie():
        result = tie_score(game)
    elif game.is_endgame():
        result = endgame_score(game)
    else:
        result = running_score(game, result)
    return result
```

### After

```python
def score(game):
    result = ""
    if game.is_tie():
        return tie_score(game)
    elif game.is_endgame():
        return endgame_score(game)
    else:
        return running_score(game, result)
```

The value's text is kept as it is, including line breaks and comments inside it.
A comment on the deleted `return` statement is dropped, with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)).
Where a language needs it, the value is wrapped so that it parses as a `return` value (Python `yield`, below).

### C#, Java, C++, TypeScript, Rust, Go

The same shape: `if`/`else if`/`else`, each block ending in `name = value;`, followed by `return name;`.
Rust's `if` expression and a trailing `name` expression are not covered.

### Python

`if`/`elif`/`else`, each branch ending in `name = value` with a single plain target, followed by `return name`.
A `yield` or `yield from` value is parenthesized: `name = yield x` becomes `return (yield x)`.

## Safety argument

Between the last assignment of a branch and the `return` after the `if`, nothing runs: leaving a branch evaluates nothing, and reading a local variable has no effect.
So `return value` evaluates the same expressions, in the same order and the same number of times, and returns the same value.
What changes is that the variable no longer holds the value after that point, and the function's code after the `if` (now unreachable, as before) is unchanged.
The preconditions rule out every way to observe the variable after the assignment, and a value whose conversion to the return type would differ.

*Assumptions:* no installed package or debugger reads the function's locals when it returns (see [Reflection and dynamic access](../limitations.md#reflection-and-dynamic-access)).

## Preconditions (refuse otherwise)

- The variable is a local variable of the function that contains the `if` statement: not a global, a field, a variable of an enclosing function, a Python `global` or `nonlocal`, a C++ `static` local, or a parameter passed by reference (C# `ref` and `out`, C++ references, Rust `&mut` bindings), whose value the caller could see.
- Every branch ends with a plain assignment to the variable, except as the next points allow: no compound assignment (`+=`), no chained or multiple assignment, no declaration with a type annotation, and no destructuring.
  An `else` branch is required, so that every path through the `if` assigns.
- A `switch` or `match` is not followed.
  A tool may follow an `if` statement that ends a branch, whose branches then follow the same rules and which needs an `else` too, and may accept a branch that ends with `return` or by throwing, which stays as it is; at least one branch assigns the variable.
  A tool that does not refuses them.
- The statement right after the `if` statement, in the same block, is `return name` and nothing else.
- Nothing can observe the variable after the assignment:
  - no closure, lambda, local function, nested class, or comprehension uses it (a captured variable could be read after the function returns, and Python generator expressions run later);
  - C#, C++: code of the function that `#if` leaves out in this configuration does not mention it;
  - the `if` statement is not inside a `try` with a `finally` clause, a `using` or `with` statement, a `defer` (Go), or a scope whose destructors run after the return value is computed (C++ and Rust local destructors that could see the variable through a reference, such as a scope guard); a Python implementation may refuse any `try` or `with` around the `if`;
  - no reflection or debugging hook can read locals by name (Python `locals()`, `vars()`, `eval`, `exec`, frames and `f_locals`).
- C++: the variable's type is not a reference, and returning the value directly does not change copy elision, conversions, or the selected constructor; refuse unless the value has exactly the function's return type, or is a type the language converts without user-defined code.
  C#, Java, TypeScript, Go: returning the value does not change its conversion to the return type (for example a lambda or a `null` that was typed by the variable's declaration).
- C#, C++: in every configuration, the `if` has the same branches, each assignment is the last statement of its branch, the `return` follows, and the code around them is the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).

## Edge cases that must be handled (tests required)

- An earlier assignment that a branch still reads (`running_score(game, result)`); it stays.
- An `if` without `else`, where the variable keeps its earlier value on the path that does not assign (refused).
- A branch that ends with something other than the assignment, or with a compound assignment (refused).
- An `if` statement at the end of a branch, with and without an `else` (without: refused).
- A closure or generator expression created before the `if` that reads the variable later (refused).
- A `finally` clause that reads the variable after the return (refused).
- A tracer that reads the frame's locals on return (Python `sys.settrace` with `f_locals`) (refused).
- One-line branches (`if c: x=1`), a parenthesized target (`(x) = 1`), and a value that spans lines.
- C#: a branch that has another assignment after the last one, and a `finally` that reads the variable, in another configuration only (refused).
- A `yield` value (Python), which needs parentheses.
- The `if` inside a loop, where the `return` leaves the loop.
