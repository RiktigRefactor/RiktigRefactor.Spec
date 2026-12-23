# Move statement into branches

Draft.

Copy the statement right after an `if`/`else if`/`else` chain to the end of each branch that can reach it, and remove it after the `if`.
[Consolidate duplicate conditional fragments](consolidate-duplicate-conditional-fragments.md) is the opposite.

## Input

- A cursor on the statement; the innermost statement at the cursor must come right after an `if` statement in the same block.

## Generated form

```python
# Before
def fill_cost(res, kind):
    if kind == "night":
        cost = 0
    elif kind == "closed":
        return None
    else:
        cost = 35
    res["cost"] = cost
    return res

# After
def fill_cost(res, kind):
    if kind == "night":
        cost = 0
        res["cost"] = cost
    elif kind == "closed":
        return None
    else:
        cost = 35
        res["cost"] = cost
    return res
```

It is useful before changing a branch on its own.
[Return from each branch](return-from-each-branch.md) is this refactoring applied to `return name`, followed by inlining the variable in each branch.

A branch whose last statement is `return`, `throw`/`raise`, `break`, or `continue` gets no copy: the copy would be unreachable (and in C# and Java, a compile error).
Each copy is indented like its branch (lines inside multi-line string literals are not re-indented).

### C#, Java, C++, TypeScript, Rust, Go

The same shape with braces; a `switch` is not covered, and neither is Rust's `if` as an expression whose value is used.

### Python

`if`/`elif`/`else`; `match` is not covered.

## Why it preserves behavior

The statement after the `if` runs exactly when the branch that ran completes normally.
With an `else`, some branch always runs, and a copy at its end runs exactly when it completes normally.
A branch that ends with a jump never completes normally, so leaving the copy out of it changes nothing.
The copies stay in the same block as the `if`, inside the same `try`, `finally`, `using`/`with`, and loop statements, and their names bind to the same symbols as the statement's.

## Preconditions (refuse otherwise)

- The chain has an `else`.
- At least one branch can complete normally (its last statement is not a jump); otherwise the statement never runs, and removing it is a different refactoring.
- Copying the statement is valid where it goes: no Python `global`, `nonlocal`, or annotated assignment outside a function; no declaration whose scope would shrink to the branch while code after the `if` uses it (C# and Java locals, C++ declarations, Go `:=`, Rust `let`); no label that would be defined twice.
- The layout lets the copies go at the ends of the branches (Python: the statement and the last statement of each branch do not share a line with another statement, and no branch is on its header's line).

## Edge cases that must be handled (tests required)

- An `if` without `else`, and an `if`/`elif` chain without `else` (refused).
- A branch that returns gets no copy; a chain whose every branch leaves (refused).
- An `if` inside a `try`/`finally` inside a loop, with a branch that ends with `continue`.
- A compound statement with a multi-line string that must not be re-indented.
- A `return` statement as the statement.
- Branches indented differently.
- Line continuation inside the statement, and comment lines around it.
- A statement after a loop or a `match` statement (refused).
- One-line branches, and a statement that shares its line (refused).
- A `global` declaration and an annotated assignment at module level (refused).

## Refusal reasons

Each language defines its own refusal codes (see [protocol.md](../protocol.md)); this spec lists none, except `internal-verification-failed`.
