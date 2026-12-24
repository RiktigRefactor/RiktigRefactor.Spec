# Consolidate Duplicate Conditional Fragments

When every branch of an `if`/`else if`/`else` chain ends with the same statement, remove it from each branch and put one copy right after the `if` statement.
[Move Statement into Branches](move-statement-into-branches.md) is the opposite.

## Input

- A cursor on the `if` keyword of the chain's first `if` (not an `else if`).
- `allowCallerInfoChanges` (optional, default `false`; see [Caller information](../correctness-and-refusal-principles.md#caller-information)): re-indenting changes the text of an argument that spans lines, which C# `[CallerArgumentExpression]` passes.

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

A function that writes its result into an output parameter in every branch can become one that returns it: after Extract Variable in each branch and this refactoring, the `if` only assigns `cost`, so [Extract IIFE](extract-iife.md) of it returns the value and [Return from Each Branch](return-from-each-branch.md) can follow.

The kept copy is the last branch's, re-indented to the `if` statement's level (lines inside multi-line string literals are not re-indented).
A comment in another copy is kept or, if it would be lost, dropped with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)).
A branch left with no statements gets the language's empty statement or block (Python `pass`, `{}` elsewhere).

### C#, Java, C++, TypeScript, Rust, Go

The same shape: `if`/`else if`/`else` blocks.
Braces make an empty block valid.

```csharp
// Before
if (isNight)
{
    cost = 0;
    Record(cost);
}
else
{
    cost = 35;
    Record(cost);
}

// After
if (isNight)
{
    cost = 0;
}
else
{
    cost = 35;
}
Record(cost);
```

A `switch` is not covered.
Rust's `if` as an expression whose value is used is not covered.

### Python

`if`/`elif`/`else`; `match` is not covered.

## Safety argument

With an `else`, exactly one branch runs.
When it reaches its last statement, running that statement and then leaving the `if` is the same as leaving the `if` and running it next, as long as leaving a branch evaluates nothing.
The preconditions refuse the branches where it does: one with a C# `using` declaration, or a C++ or Rust local whose destruction runs code.
When the branch leaves earlier (`return`, `throw`, `break`, `continue`, an exception), the statement does not run either way, since the `if` is left in the same way.
The statement stays in the same block, inside the same `try`, `finally`, `using`/`with`, and loop statements.
Each copy is the same statement, so running the kept copy is running the copy of the branch that ran.
That needs more than equal text: a construct that is a different function, type, or static variable at each place it is written becomes one where there were several, which is refused.

Assumptions: the compiler gives the kept copy the same meaning as the copies, which the implementation checks by binding it again at its new place, including choices that no name spells ([H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name)).

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (names at the new place), [H-12](../behavior-change-hazards.md#h-12-identity-of-objects-and-functions) (one lambda or static variable instead of several), [H-13](../behavior-change-hazards.md#h-13-lifetime) (what leaving a branch disposes or destroys), [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives), and [H-20](../behavior-change-hazards.md#h-20-where-code-runs-seen-from-inside) (caller information and interceptors).
No expression is evaluated a different number of times or in another order, so H-7 and H-8 cannot arise once H-13 is refused.

## Preconditions (refuse otherwise)

- The chain has an `else`: otherwise the statement would also run when no branch runs.
  It is not a C++ `if constexpr` or `if consteval`.
- The `if` statement is directly in a block (or a C# `switch` section), so that there is a place right after it.
  An `if` that is itself the unbraced body of another statement is refused.
- In languages with braces, every branch is a block in braces.
- Every branch ends with the same statement: the same syntax tree, ignoring positions, and every name in each copy binds to the same symbol (a Python lambda or comprehension in each copy has its own scope; corresponding scopes count as the same).
  A copy that uses a variable declared in its branch binds to a different symbol in each branch, so it is refused.
- At its new place, every name in the statement still binds to that symbol.
  A variable declared in the header of the `if` (C++ and Go initializers, C++ condition declarations) is not in scope after it.
- Leaving a branch runs no code: no branch block directly contains a `using` or `await using` declaration (C#, TypeScript), with or without a label before it (`L: using var d = ...;`), and no local of a branch, or variable of the `if` header, has a non-trivial destructor (C++) or drop glue (Rust).
  Otherwise the statement would run after the disposal instead of before it, and outside the handling of its exceptions.
- The statement contains nothing that is a separate function, type, or variable at each place it is written:
  - C#: no lambda, anonymous method, query expression, or local function.
    The delegates of two copies are not equal, and those of one lambda are, so a `HashSet<Action>`, `==`, or unsubscribing an event could tell.
  - Java: no lambda, method reference, or local or anonymous class.
  - C++: no lambda and no `static` local; Rust: no closure and no `static` or other item.
  - TypeScript, Go, and Python make a new function object each time a function expression runs, so they accept them.
- Re-indenting the kept copy does not change it: refuse when the statement has text that a language feature records and that spans lines, such as an expression inside a Python template string or an f-string `=` field that continues onto another line.
  Where the text is caller information (C# `[CallerArgumentExpression]`), refuse unless `allowCallerInfoChanges`, and warn at each affected call.
- The statement is not a declaration whose meaning depends on where it is written: Python `global`, `nonlocal`, and annotated assignments outside a function (recorded differently inside an `if`); C# and Java local declarations whose scope is the branch (`var cost = ...` declares a variable that does not exist after the `if`), C++ declarations, Go `:=`, Rust `let`.
  In C# this includes a `using` declaration, a local function, and a variable that an expression of the statement declares into the enclosing block (`TryGet(key, out var x);`, `_ = o is T t;`).
  A declaration in a block nested in the statement, such as the variable of a `foreach`, moves with it.
  A declaration that only the moved copy needs could be hoisted, but that is a separate step.
- The statement has no label, and is not labeled.
- No preprocessor directive (C#, C++) is inside the `if` statement, and in C++ no token of it comes from a macro that expands to part of a statement.
- C#, C++: in every configuration, the `if` statement and the code around it are the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).
- The layout lets the statement move without changing what else is on its lines (Python: no statement shares a line with a copy, and no branch is on its header's line).

The implementation then analyzes the result again and refuses when it has a new compile error, for example in definite assignment or TypeScript's narrowing.

A statement that every branch ends with may be a jump (`return x`, `break`); it moves too.
A branch that ends with a different jump has no trailing duplicate and is refused.

Only trailing duplicates are consolidated.
A statement that every branch starts with would run before the condition instead of after it; moving it before the `if` is a separate refactoring that needs the condition and the statement to be [independent](../correctness-and-refusal-principles.md#evaluation-order).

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
- Copies that differ only in a comment (consolidated; a lost comment gives `comment-lost`).
- One-line branches (`if a: x`) and statements after a semicolon (refused or handled).
- A `global` declaration and an annotated assignment in a class body (refused).
- An expression that continues onto another line inside a Python template string (refused), and C# `[CallerArgumentExpression]` with an argument that spans lines, with and without `allowCallerInfoChanges`.
- C#: a branch with a `using` declaration, where the trace shows the disposal and the statement in order, also with labels before the declaration (refused).
- C#: a statement with a lambda, added to a `HashSet<Action>` in a loop that takes both branches (refused).
- C#: a statement that uses a local of its branch with the same name in every branch (refused).
- C#: a local declaration, `out var`, and a local function as the duplicate (refused).
- C#: an unbraced branch, an `if` that is the unbraced body of a loop, an `#if` in a branch, and a loop around the `if` that only another configuration has (refused).
- C#: a `switch` section whose `if` branches all end with `break`.
- C#: a multi-line raw or verbatim string in the statement, whose value stays the same.

## Refusal reasons

Each language defines its own refusal codes (see [request-and-result-protocol.md](../request-and-result-protocol.md)); this spec lists none, except `internal-verification-failed`.
