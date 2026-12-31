# Move Statement into Branches

Copy the statement right after an `if`/`else if`/`else` chain to the end of each branch that can reach it, and remove it after the `if`.
[Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md) is the opposite.

Useful before changing a branch on its own, and for filling the branches of an [empty conditional](introduce-empty-conditional.md).
[Return from Each Branch](return-from-each-branch.md) is this refactoring applied to `return name`, followed by inlining the variable in each branch.

## Input

- A cursor on the statement; the innermost statement at the cursor must come right after an `if` statement in the same block.

## Generated form

### Before

```python
if kind == "night":
    cost = 0
elif kind == "closed":
    return None
else:
    cost = 35
res["cost"] = cost
```

### After

```python
if kind == "night":
    cost = 0
    res["cost"] = cost
elif kind == "closed":
    return None
else:
    cost = 35
    res["cost"] = cost
```

A branch that cannot complete normally gets no copy:

- Python: its last statement is `return`, `raise`, `break`, or `continue`.
- C#, Java: its end point is unreachable by the language's rules, which also covers `goto`, `yield break`, `while (true)` without a `break`, and a nested `if`/`else` whose branches all leave.
- Other languages: its last statement is a jump; a copy that is unreachable for another reason is harmless.

A branch that holds only an empty statement, such as Python's `pass`, gets the copy in place of it, unless that would lose a comment.
Each copy is indented like its branch.

C#, Java, C++, TypeScript, Rust, Go: the same shape with braces.
Not covered: `switch`, Python `match`, and Rust's `if` as an expression whose value is used.

## Safety argument

*What changes:* the statement runs last in the branch instead of right after the `if`.

- With an `else`, some branch always runs, and a copy at its end runs exactly when it completes normally, as the statement did.
- The copies stay inside the same `try`, `finally`, `using`/`with`, and loop statements.
- A copy is inside the scope of its branch, so the preconditions refuse capture by a local of the branch, and code that leaving the branch runs.
- Each copy means the same as the statement, also in what no name spells ([H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name)).

*Assumptions:* the language's reachability rules are sound.

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (capture by the branch), [H-12](../behavior-change-hazards.md#h-12-identity-of-objects-and-functions) (several lambdas or static variables instead of one), [H-13](../behavior-change-hazards.md#h-13-lifetime) (what leaving a branch disposes or destroys), [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives), and [H-20](../behavior-change-hazards.md#h-20-where-code-runs-seen-from-inside) (caller information and interceptors).

## Preconditions (refuse otherwise)

- The chain has an `else`, and is not a C++ `if constexpr` or `if consteval`.
- In languages with braces, every branch that gets a copy is a block in braces.
- At least one branch can complete normally (see [Generated form](#generated-form)).
- The rules of [Moving and copying statements](../correctness-and-refusal-principles.md#moving-and-copying-statements) hold: the statement moves into each branch that gets a copy, becomes several unless exactly one branch gets a copy, and is re-indented.
  The rule on directives and macros applies to the `if` statement, the statement, and what is between them.
- Python: no `global` or `nonlocal` declaration that comes after the first copy, in a later branch, declares a name that the statement uses (a syntax error).
- In each branch that gets a copy, every name of the statement binds to the same symbol as after the `if`: no local, local function, pattern variable, or `if`-header variable of the branch has that name.
- C#, C++: the `if` and the statement have the [same surroundings in every configuration](../correctness-and-refusal-principles.md#conditional-code-around-a-statement).
- The layout lets the copies go at the ends of the branches (Python: the statement does not share a line with another one, and, in each branch that gets a copy, neither does the last statement, and the branch is not on its header's line).
- The result has [no new compile error](../correctness-and-refusal-principles.md#verification-after-transformation).

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- A chain whose every branch leaves (refused).
- An `if` inside a `try`/`finally` inside a loop, with a branch that ends with `continue`.
- A branch that is only `pass`: replaced by the copy, but kept when it has a comment, and when it follows another statement.
- A compound statement with a multi-line string, and a `return`, as the statement.
- Branches indented differently, line continuation inside the statement, and comment lines around it.
- A statement after a loop or a `match` statement (refused).
- A one-line branch that gets a copy (refused), and one that gets none, such as `if a: return None` (accepted).
- A `global` declaration and an annotated assignment at module level, and a `global` declaration in a later branch of a name that the statement uses (refused).
- An expression that continues onto another line inside a Python template string or f-string `=` field (accepted), and C# `[CallerArgumentExpression]` with an argument that spans lines, with and without `allowCallerInfoChanges`.
- C#, refused:
  - a branch with a local that has the name of a field that the statement assigns;
  - a branch with a `using` declaration, where the trace shows the disposal and the statement in order, also with a label before the declaration (accepted in a branch that ends with `return`);
  - a statement with a lambda, added to a `HashSet<Action>` in a loop that takes both branches;
  - a local declaration, `out var`, a labeled statement, and a local function as the statement;
  - an `#if` in a branch or between the `if` and the statement, and a loop around the `if`, or an `else` after the statement, that only another configuration has.
- C#, accepted: a branch that ends with `while (true)`, `goto`, `yield break`, or a nested `if`/`else` that always returns (no copy), and a multi-line raw or verbatim string in the statement, whose value stays the same.
