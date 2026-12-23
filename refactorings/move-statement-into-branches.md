# Move Statement into Branches

Copy the statement right after an `if`/`else if`/`else` chain to the end of each branch that can reach it, and remove it after the `if`.
[Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md) is the opposite.

## Input

- A cursor on the statement; the innermost statement at the cursor must come right after an `if` statement in the same block.
- `allowCallerInfoChanges` (optional, default `false`; see [Caller information](../correctness-and-refusal-principles.md#caller-information)): re-indenting changes the text of an argument that spans lines, which C# `[CallerArgumentExpression]` passes.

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
[Return from Each Branch](return-from-each-branch.md) is this refactoring applied to `return name`, followed by inlining the variable in each branch.

A branch that cannot complete normally gets no copy: the copy would be unreachable (a compile error in Java, a warning in C#).
In Python that is a branch whose last statement is `return`, `raise`, `break`, or `continue`.
In languages whose specification defines reachability (C#, Java), it is a branch whose end point is unreachable by those rules, which also covers `goto`, `yield break`, `while (true)` without a `break`, and a nested `if`/`else` whose branches all leave.
In the other languages, it is a branch whose last statement is a jump, and a copy that is unreachable for another reason is harmless.
Each copy is indented like its branch (lines inside multi-line string literals are not re-indented).

### C#, Java, C++, TypeScript, Rust, Go

The same shape with braces; a `switch` is not covered, and neither is Rust's `if` as an expression whose value is used.

### Python

`if`/`elif`/`else`; `match` is not covered.

## Safety argument

The statement after the `if` runs exactly when the branch that ran completes normally.
With an `else`, some branch always runs, and a copy at its end runs exactly when it completes normally.
A branch that ends with a jump never completes normally, so leaving the copy out of it changes nothing.
The copies stay inside the same `try`, `finally`, `using`/`with`, and loop statements as the `if`.
A copy is inside the scope of its branch, though, and the original was not: a local of the branch can capture a name of the copy, and what leaving the branch runs (a C# `using` declaration, a C++ or Rust destructor) would run after the copy instead of before it.
The preconditions refuse both.

Assumptions: the compiler gives each copy the same meaning as the statement, which the implementation checks by binding each copy again at its new place, including choices that no name spells ([H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name)); and the language's reachability rules are sound, so a branch without a copy never completes normally.

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (capture by the branch), [H-12](../behavior-change-hazards.md#h-12-identity-of-objects-and-functions) (several lambdas or static variables instead of one), [H-13](../behavior-change-hazards.md#h-13-lifetime) (what leaving a branch disposes or destroys), [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives), and [H-20](../behavior-change-hazards.md#h-20-where-code-runs-seen-from-inside) (caller information and interceptors).
Exactly one copy runs whenever the statement ran, so H-7 and H-8 cannot arise once H-13 is refused.

## Preconditions (refuse otherwise)

- The chain has an `else`, and is not a C++ `if constexpr` or `if consteval`.
- In languages with braces, every branch that gets a copy is a block in braces.
- At least one branch can complete normally (see [Generated form](#generated-form)); otherwise the statement never runs, and removing it is a different refactoring.
- Copying the statement is valid where it goes: no Python `global`, `nonlocal`, or annotated assignment outside a function; no declaration into the enclosing block, whose scope would shrink to the branch (C# and Java locals, C++ declarations, Go `:=`, Rust `let`, and TypeScript `let`, `const`, `class`, and functions), even when no code after it uses the name; no label in or on the statement.
  In C# such declarations include a `using` declaration, a local function, and a variable that an expression of the statement declares (`TryGet(key, out var x);`, `_ = o is T t;`).
- Python: no `global` or `nonlocal` declaration that comes after the first copy, in a later branch, declares a name that the statement uses.
  The copy would use the name before its declaration, which is a syntax error.
- In each branch that gets a copy, every name of the statement binds to the same symbol as after the `if`: no local, local function, pattern variable, or `if`-header variable of the branch has that name.
  Assigning a field `x` after the `if` would otherwise assign a branch's own `x`.
- Leaving a branch that gets a copy runs no code: its block does not directly contain a `using` or `await using` declaration (C#, TypeScript), with or without a label before it, and none of its locals, nor a variable of the `if` header, has a non-trivial destructor (C++) or drop glue (Rust).
- The statement contains nothing that is a separate function, type, or variable at each place it is written, unless exactly one branch gets a copy.
  The list is the one of [Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md#preconditions-refuse-otherwise): for example, C# refuses lambdas, anonymous methods, query expressions, and local functions, whose delegates would no longer be equal between branches.
- Re-indenting the statement does not change it: refuse when it has text that a language feature records and that spans lines, such as an expression inside a Python template string or an f-string `=` field that continues onto another line.
  Where the text is caller information (C# `[CallerArgumentExpression]`), refuse unless `allowCallerInfoChanges`, and warn at each affected call.
- No preprocessor directive (C#, C++) is inside the `if` statement, inside the statement, or between them, and in C++ no token of either comes from a macro that expands to part of a statement.
- C#, C++: in every configuration, the `if`, the statement and the code around them are the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).
- The layout lets the copies go at the ends of the branches (Python: the statement and the last statement of each branch do not share a line with another statement, and no branch is on its header's line).

The implementation then analyzes the result again and refuses when it has a new compile error.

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
- A `global` declaration in a later branch of a name that the statement uses (refused).
- An expression that continues onto another line inside a Python template string (refused), and C# `[CallerArgumentExpression]` with an argument that spans lines, with and without `allowCallerInfoChanges`.
- C#: a branch with a local that has the name of a field that the statement assigns (refused).
- C#: a branch with a `using` declaration, where the trace shows the disposal and the statement in order, also with a label before the declaration (refused); the same in a branch that ends with `return`, which gets no copy (accepted).
- C#: a statement with a lambda, added to a `HashSet<Action>` in a loop that takes both branches (refused).
- C#: a branch that ends with `while (true)`, `goto`, `yield break`, or a nested `if`/`else` that always returns (no copy).
- C#: a local declaration, `out var`, a labeled statement, and a local function as the statement (refused).
- C#: an unbraced branch, an `#if` in a branch or between the `if` and the statement, a loop around the `if` that only another configuration has, and an `else` after the statement that only another configuration has (refused).
- C#: a multi-line raw or verbatim string in the statement, whose value stays the same.

## Refusal reasons

Each language defines its own refusal codes (see [request-and-result-protocol.md](../request-and-result-protocol.md)); this spec lists none, except `internal-verification-failed`.
