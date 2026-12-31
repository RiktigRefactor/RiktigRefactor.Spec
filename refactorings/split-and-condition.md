# Split And-Condition

Turn an `if` whose condition is a short-circuit `and` into two nested `if` statements, splitting at the first `and`.
[Join Nested Ifs](join-nested-ifs.md) is the reverse.

## Input

- A cursor on the `if` keyword (Python: or the `elif` keyword; elsewhere, the `if` of an `else if` counts).

## Generated form

### Before

```python
if "age" in request.args and request.args.get("age", type=int) < 6:
    return 0
```

### After

```python
if "age" in request.args:
    if request.args.get("age", type=int) < 6:
        return 0
```

- `a and b and c` becomes `if a` with `if b and c` inside it.
  Parentheses that group operands are respected: `(a && b) && c` has the operands `(a && b)` and `c`.
- Parentheses around the whole condition are dropped.
  Each operand keeps its text, including its parentheses, and gets parentheses only where its new place needs them (Python: an operand that spans lines).
- The body is indented one more level; lines that begin inside a string literal, or inside an operand, are not re-indented.
- A comment after the header goes with the inner header, right before the body as it was.
  A comment inside an operand stays with it; one elsewhere in the condition that splitting would lose is dropped, with [`comment-lost`](../correctness-and-refusal-principles.md#trivia).

### C#, Java, C++, TypeScript, Go

`if (a && b) { ... }` becomes `if (a) { if (b) { ... } }`.
The outer `if` always gets braces, so that no `else` can bind to another `if`.
The body stays as it is: braced, or a single statement after the inner header.
The new braces are placed as the body's own, or in the language's usual style when it has none.
An initializer (`if (init; a && b)` in C++, `if init; a && b` in Go) stays in the outer header.

In C#, `else if (a && b)` with no `else` after it becomes `else if (a) { if (b) { ... } }`.

### Rust

`if a && b { ... }` becomes `if a { if b { ... } }`; `let` chains are not covered.

### Python

An `elif a and b:` with no `else` after it becomes `elif a:` with `if b:` inside it.
A body on the header's line stays on the inner header's line: `if a and b: x` becomes `if a:` and `if b: x`.

## Safety argument

*What changes:* how truth is tested, when temporaries are destroyed, and the scope of the variables that `b` declares:

- Python: from 3.7, CPython compiles a boolean operator in a condition to jumps, testing each operand's truth once and releasing its value right after, in both forms (checked up to 3.15).
  The Language Reference does not promise that, so an implementation must have a test that fails if its interpreter stops doing it.
- C#: a user-defined `&` with `operator true`/`operator false`, or a `dynamic` operand, would make other calls.
- C#: a variable that `b` declares is no longer in scope after the `if`, where its name could silently mean a field; and a `goto` back to before the `if` makes a new variable, which a lambda or a reference would notice.
- C++, Rust: the temporaries of `a` live until after `b` is evaluated; in the nested form, until before it.
  In Rust's `a && b && c`, the temporaries of `b` are dropped before `c` is evaluated; in `if b && c`, after.

Assumptions: `&&` evaluates left to right and short-circuits, as the language specifies; CPython's compilation of conditions; [Values that the language does not allow](../limitations.md#values-that-the-language-does-not-allow).

Hazards that need a check:
[H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) and [H-11](../behavior-change-hazards.md#h-11-copies-of-values) (scope of the variables of `b`),
[H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) and [H-5](../behavior-change-hazards.md#h-5-binding-at-run-time) (operators and conversions),
[H-7](../behavior-change-hazards.md#h-7-order-and-count) (truth tests),
[H-13](../behavior-change-hazards.md#h-13-lifetime) (temporaries),
[H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives),
[H-20](../behavior-change-hazards.md#h-20-where-code-runs-seen-from-inside) (caller information and interceptors).

## Preconditions (refuse otherwise)

- The statement is a plain `if` on an expression: not C++ `if constexpr` or `if consteval`, and not a condition that is a declaration.
- The condition is a short-circuit `and` of the language's built-in kind:
  - C#: every `&&` of the chain binds to the predefined `bool operator &&(bool, bool)`, and every operand's own type, before any conversion, is `bool` (so not `dynamic`, nor a type that converts to `bool`).
  - C++: the built-in `&&`, not an overloaded `operator&&`, which does not short-circuit.
  - Java: `&&` on `boolean` or `Boolean`; Rust and Go: `&&` on `bool`.
- Python: CPython 3.5 and 3.6 can test an operand twice; refuse there where that may happen, unless testing it has no observable effect.
- C#: no operand has a constant value (H-9); use [Simplify Constant Condition](simplify-constant-condition.md) for those.
- C#: no variable that `b` (every operand after the first) declares is:
  - used, or its name mentioned at all, in the containing scope outside the `if` statement, also in code there that `#if` leaves out in this configuration;
  - captured by a lambda, local function, or query expression;
  - aliased by a `ref` local or a pointer.

  A variable that the first operand declares needs no check.
- C++: the first operand creates no temporary with a non-trivial destructor.
  Rust: no operand but the last creates a temporary whose type has drop glue.
- The `if` has no `else` (Python: no `elif` or `else`).
- [Directives and macros](../correctness-and-refusal-principles.md#directives-and-macros): no directive is inside the `if` statement, and no part of a macro in its header.
- C#, C++: the `if` statement is [the same in every configuration](../correctness-and-refusal-principles.md#conditional-code-around-a-statement).
- [Re-indenting](../correctness-and-refusal-principles.md#re-indenting) the body does not change it.
  Python: refuse a form feed in its indentation.
- [After the edit](../correctness-and-refusal-principles.md#verification-after-transformation), the syntax tree is the old one with only the `if` replaced by the nested ifs.

## Edge cases that must be handled (tests required)

Each form, rule and refusal above, and:

- An `and` inside an operand, such as in a call's argument, which is not the one that is split.
- `a or b and c` (refused: the condition is an `or`).
- A truth test with an observable effect: Python `__bool__` that counts its calls (split, with the same count); C# `&` with `operator true`/`false` that log (refused).
- C#: `a && o is T t` and `a && TryGet(out var x)` with the variable used only in the body (split), and assigned after the `if` where a field has the same name (refused).
- C#: `o is T t && t.Ready`, with `t` used after the `if` (split).
- C#: a variable of `b` captured by a lambda, with a `goto` back to before the `if` (refused).
- C#: an unbraced body; `if (x) { if (a && b) s(); } else t();`.
- C#: a body with a multi-line raw or verbatim string, and a `[CallerArgumentExpression]` argument that spans lines, with and without `allowCallerInfoChanges`.
- C#: an `else`, braces, or a call that takes the `if` in a lambda, in one configuration only (refused); an `#if` around another statement next to the `if` (split).
- C#: an `if` in a lambda in the base arguments of a primary constructor.
- Python: `:=` in an operand; a multi-line string in the body; a class body.
