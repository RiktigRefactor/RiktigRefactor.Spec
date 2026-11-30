# Consolidate duplicate conditional fragments

Draft.

When every branch of an `if`/`else if`/`else` chain ends with the same statement, remove it from each branch and put one copy right after the `if` statement.
[Move statement into branches](move-statement-into-branches.md) is the opposite.

## Input

- A cursor on the `if` keyword of the chain's first `if` (not an `else if`).

## Generated form

```python
# Before
def fill_cost(res, kind, age):
    if kind == "night":
        cost = 0
        res["cost"] = cost
    elif age < 15:
        cost = 25 + age
        res["cost"] = cost
    else:
        cost = 35
        res["cost"] = cost

# After
def fill_cost(res, kind, age):
    if kind == "night":
        cost = 0
    elif age < 15:
        cost = 25 + age
    else:
        cost = 35
    res["cost"] = cost
```

A function that writes its result into an output parameter in every branch can become one that returns it: after Extract Variable in each branch and this refactoring, the `if` only assigns `cost`, so [Extract IIFE](extract-iife.md) of it returns the value and [Return from each branch](return-from-each-branch.md) can follow.

The kept copy is the last branch's, re-indented to the `if` statement's level (lines inside multi-line string literals are not re-indented).
A branch left with no statements gets the language's empty statement or block (Python `pass`, `{}` elsewhere).

### C#, Java, C++, TypeScript, Rust, Go

The same shape: `if`/`else if`/`else` blocks.
Braces make an empty block valid.
A `switch` is not covered.
Rust's `if` as an expression whose value is used is not covered.

### Python

`if`/`elif`/`else`; `match` is not covered.

## Why it preserves behavior

With an `else`, exactly one branch runs.
When it reaches its last statement, running that statement and then leaving the `if` is the same as leaving the `if` and running it next: leaving a branch evaluates nothing.
When the branch leaves earlier (`return`, `throw`, `break`, `continue`, an exception), the statement does not run either way, since the `if` is left in the same way.
The statement stays in the same block, inside the same `try`, `finally`, `using`/`with`, and loop statements.
Each copy is the same statement, so running the kept copy is running the copy of the branch that ran.

## Preconditions (refuse otherwise)

- The chain has an `else`: otherwise the statement would also run when no branch runs.
- Every branch ends with the same statement: the same syntax tree, ignoring positions, and every name in each copy binds to the same symbol (a lambda, closure, or comprehension in each copy has its own scope; corresponding scopes count as the same).
- The copies have the same text apart from indentation, so keeping one loses no comment; or the implementation keeps the comments and refuses only when one would be lost.
- The statement is not a declaration whose meaning depends on where it is written: Python `global`, `nonlocal`, and annotated assignments outside a function (recorded differently inside an `if`); C# and Java local declarations whose scope is the branch (`var cost = ...` declares a variable that does not exist after the `if`), C++ declarations, Go `:=`, Rust `let`.
  A declaration that only the moved copy needs could be hoisted, but that is a separate step.
- The layout lets the statement move without changing what else is on its lines (Python: no statement shares a line with a copy, and no branch is on its header's line).

A statement that every branch ends with may be a jump (`return x`, `break`); it moves too.
A branch that ends with a different jump has no trailing duplicate and is refused.

Only trailing duplicates are consolidated.
A statement that every branch starts with would run before the condition instead of after it; moving it before the `if` is a separate refactoring that needs the condition and the statement to be [independent](../principles.md#evaluation-order).

## Edge cases that must be handled (tests required)

- An `if` without `else`, and an `if`/`elif` chain without `else` (refused).
- A branch that ends with `return` while the others end with the statement (refused).
- A branch that can leave before its last statement (a nested `return`); its behavior is unchanged.
- An `if` inside a `try`/`finally` inside a loop; the statement stays inside them.
- An `elif` chain whose `else` holds a nested `if` before the statement.
- A branch left empty (Python `pass`), first or last.
- A compound statement as the duplicate, with a multi-line string that must not be re-indented.
- A comprehension and an assignment expression in the duplicate.
- Branches indented differently.
- Copies that differ only in a comment (refused).
- One-line branches (`if a: x`) and statements after a semicolon (refused or handled).
- A `global` declaration and an annotated assignment in a class body (refused).

## Refusal reasons

Each language defines its own refusal codes (see [protocol.md](../protocol.md)); this spec lists none, except `internal-verification-failed`.
