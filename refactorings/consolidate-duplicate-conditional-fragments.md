# Consolidate Duplicate Conditional Fragments

When every branch of an `if`/`else if`/`else` chain ends with the same statement, remove it from each branch and put one copy right after the `if` statement.
[Move Statement into Branches](move-statement-into-branches.md) is the opposite.

## Input

- A cursor on the `if` keyword of the chain's first `if` (not an `else if`).

## Generated form

### Before

```python
if kind == "night":
    cost = 0
    res["cost"] = cost
else:
    cost = 35
    res["cost"] = cost
```

### After

```python
if kind == "night":
    cost = 0
else:
    cost = 35
res["cost"] = cost
```

- The kept copy is the last branch's, re-indented to the `if` statement's level.
- A comment in another copy is kept or, if it would be lost, dropped with the warning [`comment-lost`](../correctness-and-refusal-principles.md#trivia).
- A branch left with no statements gets the language's empty statement or block (Python `pass`, `{}` elsewhere).
- C#, Java, C++, TypeScript, Rust, Go: the same shape with braces.

Not covered: `switch`, Python `match`, and Rust's `if` as an expression whose value is used.

To make a function return a result that it writes into an output parameter in every branch: Extract Variable in each branch, this refactoring, [Extract IIFE](extract-iife.md) of the `if`, then [Return from Each Branch](return-from-each-branch.md).

## Safety argument

*What changes:* the statement runs right after the `if` instead of last in the branch.

- With an `else`, exactly one branch runs, and leaving it evaluates nothing, so the order is the same.
- When the branch leaves earlier (a jump or an exception), the statement does not run either way.
- The statement stays inside the same `try`, `finally`, `using`/`with`, and loop statements.
- The copies are the same statement, also in what no name spells ([H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name)).

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (names at the new place), [H-12](../behavior-change-hazards.md#h-12-identity-of-objects-and-functions) (one lambda or static variable instead of several), [H-13](../behavior-change-hazards.md#h-13-lifetime) (what leaving a branch disposes or destroys), [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives), and [H-20](../behavior-change-hazards.md#h-20-where-code-runs-seen-from-inside) (caller information and interceptors).

## Preconditions (refuse otherwise)

- The chain has an `else`, and is not a C++ `if constexpr` or `if consteval`.
- The `if` statement is directly in a block (or a C# `switch` section), not itself the unbraced body of another statement.
- In languages with braces, every branch is a block in braces.
- Every branch ends with the same statement: the same syntax tree, ignoring positions, and every name in each copy binds to the same symbol (a Python lambda or comprehension in each copy has its own scope; corresponding scopes count as the same).
  So a copy that uses a variable declared in its branch is refused.
- At its new place, every name in the statement still binds to that symbol.
  A variable declared in the header of the `if` (C++ and Go initializers, C++ condition declarations) is not in scope after it.
- The rules of [Moving and copying statements](../correctness-and-refusal-principles.md#moving-and-copying-statements) hold: the statement moves out of its branch, its copies become one, and the kept copy is re-indented.
  The rule on directives and macros applies to the whole `if` statement.
- C#, C++: the `if` statement has the [same surroundings in every configuration](../correctness-and-refusal-principles.md#conditional-code-around-a-statement).
- The layout lets the statement move without changing what else is on its lines (Python: no statement shares a line with a copy, and no branch is on its header's line).
- The result has [no new compile error](../correctness-and-refusal-principles.md#verification-after-transformation), for example in definite assignment or TypeScript's narrowing.

The statement may be a jump (`return x`, `break`); a branch that ends with a different jump is refused.

A statement that every branch *starts* with is not covered: moving it before the `if` needs the condition and the statement to be [independent](../correctness-and-refusal-principles.md#evaluation-order).

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- A branch that can leave before its last statement (a nested `return`).
- An `if` inside a `try`/`finally` inside a loop.
- An `elif` chain whose `else` holds a nested `if` before the statement.
- A branch left empty, first or last.
- As the duplicate: a compound statement with a multi-line string, a comprehension, and an assignment expression.
- Branches indented differently, and copies that differ only in a comment (consolidated).
- One-line branches (`if a: x`) and statements after a semicolon (refused or handled).
- A `global` declaration and an annotated assignment in a class body (refused).
- An expression that continues onto another line inside a Python template string or f-string `=` field (accepted), and C# `[CallerArgumentExpression]` with an argument that spans lines, with and without `allowCallerInfoChanges`.
- C#, refused:
  - a branch with a `using` declaration, where the trace shows the disposal and the statement in order, also with labels before the declaration;
  - a statement with a lambda, added to a `HashSet<Action>` in a loop that takes both branches;
  - a statement that uses a local of its branch with the same name in every branch;
  - a local declaration, `out var`, and a local function as the duplicate;
  - an `#if` in a branch, and a loop around the `if` that only another configuration has.
- C#, accepted: a `switch` section whose `if` branches all end with `break`, and a multi-line raw or verbatim string in the statement, whose value stays the same.
