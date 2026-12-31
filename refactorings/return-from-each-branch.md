# Return from Each Branch

When each branch of an `if` statement ends by assigning the same local variable, and the statement right after the `if` returns that variable, return the value from each branch instead, and delete the `return` after the `if`.

Other assignments to the variable stay; Inline Variable or Remove Dead Assignment can remove them.

## Input

- A cursor on the variable in the `return` statement, or on the target of the last assignment of one of the branches.

## Generated form

### Before

```python
def score(game):
    result = ""
    if game.is_tie():
        result = tie_score(game)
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
    else:
        return running_score(game, result)
```

- The value's text is kept as it is, including line breaks and comments inside it.
- A comment on the deleted `return` statement is dropped, with the warning [`comment-lost`](../correctness-and-refusal-principles.md#trivia).
- Where a language needs it, the value is wrapped so that it parses: Python `name = yield x` (or `yield from`) becomes `return (yield x)`.
- C#, Java, C++, TypeScript, Rust, Go: the same shape, each block ending in `name = value;`, followed by `return name;`.
  Rust's `if` expression and a trailing `name` expression are not covered.

## Safety argument

*What changes:* the variable no longer holds the value when the function returns.

- Between the last assignment of a branch and the `return`, nothing runs, so the same expressions are evaluated in the same order.
- The preconditions rule out every way to observe the variable after the assignment, and a value whose conversion to the return type would differ.

*Assumptions:* [no installed package or debugger](../limitations.md#reflection-and-dynamic-access) reads the function's locals when it returns.

## Preconditions (refuse otherwise)

- The variable is a local variable of the function that contains the `if` statement: not a global, a field, a variable of an enclosing function, a Python `global` or `nonlocal`, a C++ `static` local, or a parameter passed by reference (C# `ref` and `out`, C++ references, Rust `&mut` bindings).
- There is an `else` branch, and every branch ends with a plain assignment to the variable: no compound assignment (`+=`), no chained or multiple assignment, no declaration with a type annotation, and no destructuring.
  A tool may also accept these, and otherwise refuses them:
  - a branch that ends with an `if` statement whose branches follow the same rules, which needs an `else` too;
  - a branch that ends with `return` or by throwing, which stays as it is, if at least one branch assigns the variable.
- A `switch` or `match` is not followed.
- The statement right after the `if` statement, in the same block, is `return name` and nothing else.
- Nothing can observe the variable after the assignment:
  - no closure, lambda, local function, nested class, or comprehension uses it;
  - C#, C++: code of the function that `#if` leaves out in this configuration does not mention it;
  - the `if` statement is not inside a `try` with a `finally` clause, a `using` or `with` statement, a `defer` (Go), or a scope whose destructors run after the return value is computed (C++ and Rust local destructors that could see the variable through a reference, such as a scope guard); a Python implementation may refuse any `try` or `with` around the `if`;
  - no reflection or debugging hook can read [locals by spelling](../correctness-and-refusal-principles.md#locals-by-spelling).
- C++: the variable's type is not a reference, and returning the value directly does not change copy elision, conversions, or the selected constructor; refuse unless the value has exactly the function's return type, or is a type the language converts without user-defined code.
- C#, Java, TypeScript, Go: returning the value does not change its conversion to the return type (for example a lambda or a `null` that was typed by the variable's declaration).
- C#, C++: in every configuration, the `if` has the same branches, each assignment is the last statement of its branch, the `return` follows, and [the code around them](../correctness-and-refusal-principles.md#conditional-code-around-a-statement) is the same.

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- An earlier assignment that a branch still reads; it stays.
- An `if` statement at the end of a branch, with and without an `else` (without: refused).
- A closure or generator expression created before the `if` that reads the variable later (refused).
- A `finally` clause that reads the variable after the return (refused).
- A tracer that reads the frame's locals on return (Python `sys.settrace` with `f_locals`) (refused).
- One-line branches (`if c: x=1`), a parenthesized target (`(x) = 1`), a value that spans lines, and a `yield` value (Python).
- C#: a branch that has another assignment after the last one, and a `finally` that reads the variable, in another configuration only (refused).
- The `if` inside a loop, where the `return` leaves the loop.
