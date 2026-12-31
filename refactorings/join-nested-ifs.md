# Join Nested Ifs

Turn an `if` whose body is only another `if` into one `if` whose condition is the short-circuit `and` of both conditions.
[Split And-Condition](split-and-condition.md) is the reverse.

## Input

- A cursor on the outer `if` keyword (Python: or the `elif` keyword; elsewhere, the `if` of an `else if` counts).

## Generated form

### Before

```python
if count := len(items):
    if count > 2 if strict else count > 1:
        return count
```

### After

```python
if (count := len(items)) and (count > 2 if strict else count > 1):
    return count
```

- An operand gets parentheses where `and` would otherwise take it apart:
  - any operator of lower precedence than `and`;
  - Python: `or`, a conditional expression, a lambda, `:=`, `yield`, or an operand that spans lines;
  - C-like languages: `a || b`, `a ? b : c`, an assignment, C# and TypeScript `a ?? b`, a C++ or JavaScript comma expression.
- An operand that is itself an `and` is not wrapped: `if a and b` around `if c and d` becomes `if a and b and c and d`.
- The inner body is indented one level less; lines that begin inside a string literal, or inside an operand, are not re-indented.
- A comment after the inner header goes with the joined header, right before the body as it was.
  A comment inside an operand stays with it, and so does one before the first operand of the outer condition or after the last operand of the inner one, inside the parentheses.
  Any other comment in the outer header, between the two headers, or between the inner statement's end and the outer closing brace is dropped, with [`comment-lost`](../correctness-and-refusal-principles.md#trivia).

### C#, Java, C++, TypeScript, Go

`if (a) { if (b) { ... } }` becomes `if (a && b) { ... }`.
The outer body's braces, if any, go away, and the inner body stays as it is: braced, or a single statement after the joined header.
An initializer of the outer `if` (C++, Go) stays in the joined header.

### Rust

`if a { if b { ... } }` becomes `if a && b { ... }`; `if let` is not covered.

### Python

An `elif a:` with no `else` after it, whose body is only `if b:`, becomes `elif a and b:`.
A body on the inner header's line stays on the joined header's line.
Comment lines below the inner body that are indented as it is belong to the body, and stay with it.

## Safety argument

As for [Split And-Condition](split-and-condition.md#safety-argument), with the same assumptions and hazards, and:

- Flattening an inner `b && c` into `a && b && c` evaluates the same operands under the same conditions when every `&&` is the built-in one.
- C#: a variable that the inner condition declares gets a wider scope, the whole block that contains the joined `if`.
  There it can clash with another declaration, or capture a name that meant a field or a member, and a `goto` back to before the `if` reuses it.

## Preconditions (refuse otherwise)

These rules of [Split And-Condition](split-and-condition.md#preconditions-refuse-otherwise) apply, to both `if` statements and the joined condition:
a plain `if`; the built-in `and` on operands that the language's rule accepts; no `else`; no constant value (C#); directives and macros; the same in every configuration; re-indenting, with Python's form feed; CPython 3.5 and 3.6.

Also:

- The outer body is only the inner `if` statement, which has no label, and no initializer (C++, Go).
- In languages with braces, an `else` after `if (a) if (b) ...` belongs to the inner `if`.
- C#: each of the two conditions has the type `bool` before any conversion, and neither has a constant value.
- C#: no variable that the inner condition declares is:
  - named the same as anything declared or mentioned in the block that would contain it, outside the inner `if`, including nested functions, the outer condition, and code there that `#if` leaves out in this configuration;
  - captured by a lambda, local function, or query expression;
  - aliased by a `ref` local or a pointer.
- C++: the outer condition creates no temporary with a non-trivial destructor.
  Rust: no operand of the joined condition but the last creates a temporary whose type has drop glue.
- [After the edit](../correctness-and-refusal-principles.md#verification-after-transformation), the syntax tree is the old one with only the outer `if` replaced by one `if` whose condition is the `and` of the operands of both conditions (an `and` chain compared as a flat list).

## Edge cases that must be handled (tests required)

Each form, rule and refusal above, and:

- A truth test with an observable effect: Python `__bool__` that counts its calls (joined, with the same count); C# `operator true` that logs (refused).
- C#: an inner `o is T t` or `out var x` used only in the inner body (joined); the same name declared by a later `if` one block deeper, or used after the `if` for a field that it assigns (refused).
- C#: a variable of the inner condition captured by a lambda, with a `goto` back to before the `if` (refused).
- C#: a query expression as either condition, which needs parentheses.
- C#: both bodies without braces; `if (a) if (b) s(); else t();` (refused); `if (x) { if (a) if (b) s(); } else t();`.
- C#: after the outer `if`, an `else` inside an `#if` that is not compiled (refused).
- C#: a body with a multi-line raw or verbatim string, and a `[CallerArgumentExpression]` argument that spans lines, with and without `allowCallerInfoChanges`.
- Python: a multi-line string in the body.
