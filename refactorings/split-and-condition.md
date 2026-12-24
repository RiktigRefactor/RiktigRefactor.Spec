# Split And-Condition

Turn an `if` whose condition is a short-circuit `and` into two nested `if` statements, splitting at the first `and`.
[Join Nested Ifs](join-nested-ifs.md) is the reverse.

The second operand then has a statement boundary before it, so a later refactoring (such as [Extract Variable](extract-variable.md)) can move it into a statement of its own inside the outer `if` without changing when it is evaluated.

## Input

- A cursor on the `if` keyword (Python: or the `elif` keyword; elsewhere, the `if` of an `else if` counts).
- `allowCallerInfoChanges` (optional, default `false`; see [Caller information](../correctness-and-refusal-principles.md#caller-information)): re-indenting the body changes the text of an argument that spans lines, which C# `[CallerArgumentExpression]` passes.

## Generated form

```python
# Before
if "age" in request.args and request.args.get("age", type=int) < 6:
    return 0

# After
if "age" in request.args:
    if request.args.get("age", type=int) < 6:
        return 0
```

`a and b and c` becomes `if a` with `if b and c` inside it: the first operand, and the rest of the chain.
Parentheses that group operands are respected: `(a && b) && c` has the operands `(a && b)` and `c`.
Parentheses around the whole condition are dropped.
Each operand keeps its text, including its parentheses; an operand is wrapped in parentheses only where its new place needs them (Python: an operand that spans lines).
The body is indented one more level; lines that begin inside a string literal, or inside an operand, are not re-indented.
A comment after the header goes with the inner header, right before the body as it was.
A comment inside an operand stays with it; a comment elsewhere in the condition that splitting it would lose is dropped, with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)).

### C#, Java, C++, TypeScript, Go

`if (a && b) { ... }` becomes `if (a) { if (b) { ... } }`.
The outer `if` always gets braces, also when the body has none, so that no `else` can bind to another `if`.
The body stays as it is: braced, or a single statement after the inner header.
The new braces are placed as the body's own, or in the language's usual style when it has none.
An initializer (`if (init; a && b)` in C++, `if init; a && b` in Go) stays in the outer header.

```csharp
// Before
if (order != null && order.Total > limit)
{
    Review(order);
}

// After
if (order != null)
{
    if (order.Total > limit)
    {
        Review(order);
    }
}
```

In C#, `else if (a && b)` with no `else` after it becomes `else if (a) { if (b) { ... } }`.

### Rust

`if a && b { ... }` becomes `if a { if b { ... } }`; `let` chains are not covered.

### Python

`if a and b:` becomes `if a:` with `if b:` inside it.
An `elif a and b:` with no `else` after it becomes `elif a:` with `if b:` inside it.
A body on the header's line stays on the inner header's line: `if a and b: x` becomes `if a:` and `if b: x`.

## Safety argument

Both forms evaluate `a`; evaluate `b` only when `a` is true; and run the body only when both are true.
What remains is how each operand's truth is tested, when temporaries are destroyed, and which scope holds the variables that `b` declares:

- Python: the Language Reference describes `a and b` as returning `a` when `a` is false, and `if` as then testing the truth of that value, which would call a false `a`'s `__bool__` twice where the nested form calls it once.
  CPython compiles a boolean operator in a condition to conditional jumps instead, testing each operand's truth once and releasing its value right after, in both forms; this was checked on CPython 3.12 to 3.15 with `__bool__`, `__len__`, and `__del__` that log their calls.
  An implementation must have a test that fails if its interpreter stops doing this.
- C#: with a user-defined `&` and `operator true`/`operator false`, `a && b` calls `operator false` on `a` and `operator &`, and the `if` then calls `operator true` on the result; the nested form calls `operator true` on each operand.
  With a `dynamic` operand, the runtime chooses among these calls, and the nested form converts each operand on its own instead.
  When every operand has the type `bool` and every `&&` is the predefined one, nothing is called or converted in either form, and both are true for the same operands as long as each is `true` or `false`.
  For a `bool` whose byte is neither 0 nor 1 they can differ, since the compiler may combine the operands of `&&` with a bitwise `and`; that is a [limitation](../limitations.md#values-that-the-language-does-not-allow).
- C#: a variable that an `if` condition declares (`out var x`, `is T x`) is in scope in the block that contains the `if`, also after it.
  A variable of `a` keeps that scope, but a variable of `b` is in scope only inside the outer body afterwards.
  A use of the name after the `if` would fail to compile or, if a field has the same name, silently mean the field.
  A lambda or a reference would see another variable: a `goto` back to before the `if` reuses the variable of the containing block, but makes a new one for the inner block.
- C++: an overloaded `operator&&` evaluates both operands and does not short-circuit.
  The temporaries of `a` live until the end of the whole condition, after `b` is evaluated; in the nested form they are destroyed before `b`.
- Rust: the temporaries of `a` are dropped at the end of the whole condition, after `b` is evaluated; in the nested form, before.
  In `a && b && c`, the temporaries of `b` are dropped before `c` is evaluated, since `b` is a second operand; in `if b && c` it is the first, and they are dropped after `c`.
- Java, TypeScript, Go: testing a value's truth runs no user code; Java unboxes a `Boolean` operand once in both forms, at the same point.

Assumptions: the language evaluates `&&` left to right and short-circuits, as its specification says; for Python, CPython's compilation of conditions, as above.
Definite assignment and pattern matching treat the body the same in both forms, since it is reached only when both operands are true; the implementation checks the result for new compile errors.

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) and [H-11](../behavior-change-hazards.md#h-11-copies-of-values) (the scope of the variables that `b` declares), [H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) and [H-5](../behavior-change-hazards.md#h-5-binding-at-run-time) (the operators and conversions), [H-7](../behavior-change-hazards.md#h-7-order-and-count) (truth tests), [H-13](../behavior-change-hazards.md#h-13-lifetime) (temporaries), [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives), and [H-20](../behavior-change-hazards.md#h-20-where-code-runs-seen-from-inside) (caller information and interceptors).

## Preconditions (refuse otherwise)

- The statement is a plain `if` on an expression: not C++ `if constexpr` or `if consteval`, whose branches may not be instantiated, and not a condition that is a declaration.
- The condition is a short-circuit `and` of the language's built-in kind:
  - C#: every `&&` of the chain binds to the predefined `bool operator &&(bool, bool)`, and every operand's own type, before any conversion, is `bool`.
    This refuses a user-defined `&` with `operator true`/`false`, a type that converts to `bool`, and `dynamic`; `bool?` does not compile there.
  - C++: the built-in `&&` (not an overloaded `operator&&`).
  - Java: `&&` on `boolean` or `Boolean`; Rust and Go: `&&` on `bool`.
- C#: no operand has a constant value (H-9); [Simplify Constant Condition](simplify-constant-condition.md) is the step for those.
- C#: no variable that `b` (every operand after the first) declares is:
  - used, or its name mentioned at all, in the containing scope outside the `if` statement, also in code there that `#if` leaves out in this configuration;
  - captured by a lambda, local function, or query expression;
  - aliased by a `ref` local or a pointer.

  A variable that the first operand declares needs no check.
- C++: the first operand creates no temporary with a non-trivial destructor.
  Rust: no operand but the last creates a temporary whose type has drop glue.
- The `if` has no `else` (Python: no `elif` or `else`), which both ifs would need.
- No preprocessor directive (C#, C++) is inside the `if` statement, and in C++ no token of its header comes from a macro that expands to part of the condition.
- C#, C++: in every configuration, the `if` statement and the code around it are the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).
- Re-indenting the body does not change it: refuse when it has text that a language feature records and that spans lines, such as an expression inside a Python template string or an f-string `=` field that continues onto another line.
  Where the text is caller information (C# `[CallerArgumentExpression]`), refuse unless `allowCallerInfoChanges`, and warn at each affected call.
- The body's indentation can be extended (Python: refuse a form feed in its indentation, which resets the indentation that Python counts).
- After the edit, the syntax tree is the old one with only the `if` replaced by the nested ifs, every name binds to the same symbol, and there is no new compile error.

## Edge cases that must be handled (tests required)

- An `and` inside an operand, such as in a call's argument, which is not the one that is split.
- An `or` condition with an `and` inside it, `a or b and c` (refused: the condition is an `or`).
- Three operands, split into the first and the rest.
- An `else` (refused).
- A truth test with an observable effect: Python `__bool__` that counts its calls (split, with the same count); C# `&` with `operator true`/`false` that log (refused).
- C#: a `dynamic` operand, and an operand of a type with an implicit conversion to `bool` (refused).
- C#: `a && o is T t` and `a && TryGet(out var x)` with the variable used only in the body (split), and assigned after the `if` where a field has the same name (refused).
- C#: `o is T t && t.Ready`, with `t` used after the `if` (split: `t` stays in the outer header).
- C#: a variable of `b` captured by a lambda, with a `goto` back to before the `if` (refused).
- C#: `(a && b) && c`, parentheses around the whole condition, `a || b && c` (refused), and a constant operand (refused).
- C#: `else if (a && b)` without an `else` (split) and with one (refused); an unbraced body; an `if` that is itself the unbraced body of another `if` that has an `else`, `if (x) { if (a && b) s(); } else t();`.
- C#: a body with a multi-line raw or verbatim string, an `#if` or `#pragma` (refused), and a `[CallerArgumentExpression]` argument that spans lines, with and without `allowCallerInfoChanges`.
- C#: after the `if`, an `else` inside an `#if` that is not compiled; braces around the `if`, or a call that takes it in a lambda, that only one configuration has (all refused); an `#if` around another statement next to the `if` (split).
- C#: an `if` in a lambda in the base arguments of a primary constructor.
- Rust: a middle operand with a temporary that has drop glue (refused).
- Python: `:=` in an operand; an `elif`; a body on the header's line; an operand that spans lines; a multi-line string in the body; a class body.

## Refusal reasons

Each language defines its own refusal codes (see [request-and-result-protocol.md](../request-and-result-protocol.md)); this spec lists none, except `internal-verification-failed`.
