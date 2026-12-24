# Join Nested Ifs

Turn an `if` whose body is only another `if` into one `if` whose condition is the short-circuit `and` of both conditions.
[Split And-Condition](split-and-condition.md) is the reverse, and its [safety argument](split-and-condition.md#safety-argument) applies here, with the additions [below](#safety-argument).

## Input

- A cursor on the outer `if` keyword (Python: or the `elif` keyword; elsewhere, the `if` of an `else if` counts).
- `allowCallerInfoChanges` (optional, default `false`; see [Caller information](../correctness-and-refusal-principles.md#caller-information)): re-indenting the body changes the text of an argument that spans lines, which C# `[CallerArgumentExpression]` passes.

## Generated form

```python
# Before
if count := len(items):
    if count > 2 if strict else count > 1:
        return count

# After
if (count := len(items)) and (count > 2 if strict else count > 1):
    return count
```

An operand is wrapped in parentheses where `and` would otherwise take it apart: any operator of lower precedence than `and`, and (Python) `or`, a conditional expression, a lambda, `:=`, `yield`, or an operand that spans lines.
An operand that is itself an `and` is not wrapped: `if a and b` around `if c and d` becomes `if a and b and c and d`, which evaluates and tests the same operands in the same order.
The inner body is indented one level less; lines that begin inside a string literal, or inside an operand, are not re-indented.
A comment after the inner header goes with the joined header, right before the body as it was.
A comment inside an operand stays with it.
Any other comment in the outer header, between the two headers, in the inner condition, or between the inner statement's end and the outer closing brace is dropped, with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)).

### C#, Java, C++, TypeScript, Go

`if (a) { if (b) { ... } }` becomes `if (a && b) { ... }`.
C-like languages wrap a lower-precedence operand, such as `a || b`, a conditional `a ? b : c`, an assignment, C# and TypeScript `a ?? b` (JavaScript does not even parse `a ?? b && c`), or a C++ or JavaScript comma expression.
The outer body may have braces or not; its braces go away, and the inner body stays as it is: braced, or a single statement after the joined header.
An initializer of the outer `if` (C++, Go) stays in the joined header.

```csharp
// Before
if (order != null)
{
    if (order.IsLate || order.Total > limit)
    {
        Review(order);
    }
}

// After
if (order != null && (order.IsLate || order.Total > limit))
{
    Review(order);
}
```

### Rust

`if a { if b { ... } }` becomes `if a && b { ... }`; `if let` is not covered.

### Python

An `elif a:` with no `else` after it, whose body is only `if b:`, becomes `elif a and b:`.
A body on the inner header's line stays on the joined header's line.

## Safety argument

Both forms evaluate the same operands in the same order, as for [Split And-Condition](split-and-condition.md#safety-argument), with the same assumptions and hazards.
Flattening an inner `b && c` into `a && b && c` groups the operands as `(a && b) && c`, which evaluates the same operands under the same conditions when every `&&` is the built-in one.
What differs from Split And-Condition is the direction in which scopes change: in C#, a variable that the inner condition declares was in scope only in the outer body, and is in scope in the whole block that contains the joined `if` afterwards.
There it can clash with another declaration, or capture a name that meant a field or a member, and a `goto` back to before the `if` reuses it instead of making a new one.

## Preconditions (refuse otherwise)

- Both statements are a plain `if` on an expression, as for [Split And-Condition](split-and-condition.md#preconditions-refuse-otherwise).
- The outer body is only the inner `if` statement, which has no label.
- The inner `if` has no initializer (C++, Go): it runs between the two conditions, and the joined header has no place for it.
- Neither `if` has an `else` (Python: an `elif` or `else`).
  In languages with braces, an `else` after `if (a) if (b) ...` belongs to the inner `if`.
- Every `&&` of the joined condition would be the built-in short-circuit kind, on operands that the language's rule in [Split And-Condition](split-and-condition.md#preconditions-refuse-otherwise) accepts.
  In C#, each of the two conditions has the type `bool` before any conversion, so an `if` that calls `operator true` or an implicit conversion, or whose condition is `dynamic`, is refused.
- C#: neither condition, nor an operand of either, has a constant value (H-9).
- C#: no variable that the inner condition declares is:
  - named the same as anything declared or mentioned in the block that would contain it, outside the inner `if`, including nested functions, the outer condition, and code there that `#if` leaves out in this configuration;
  - captured by a lambda, local function, or query expression;
  - aliased by a `ref` local or a pointer.
- C++: the outer condition creates no temporary with a non-trivial destructor, which would live until after the inner condition.
  Rust: no operand of the joined condition but the last creates a temporary whose type has drop glue.
- No preprocessor directive (C#, C++) is inside the outer `if` statement, and in C++ no token of the headers comes from a macro that expands to part of them.
- C#, C++: in every configuration, the outer `if` statement and the code around it are the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).
- Re-indenting the body does not change it, with the same rule and option as for [Split And-Condition](split-and-condition.md#preconditions-refuse-otherwise).
- Python: no line to re-indent has a form feed in its indentation.
- After the edit, the syntax tree is the old one with only the outer `if` replaced by one `if` whose condition is the `and` of the operands of both conditions (an `and` chain compared as a flat list); every name binds to the same symbol, and there is no new compile error.

## Edge cases that must be handled (tests required)

- An `or` in either condition, which needs parentheses.
- Python: `:=` and a conditional expression, which need parentheses; an operand that spans lines; an `elif`; a body on the inner header's line; a multi-line string in the body.
- `and` chains in both conditions, joined into one chain.
- An `else` on the inner `if` (refused: it would belong to the joined `if`).
- More statements in the outer body after the inner `if` (refused).
- A comment between the two headers (dropped, with `comment-lost`).
- A truth test with an observable effect: Python `__bool__` that counts its calls (joined, with the same count); C# `operator true` that logs (refused).
- C#: a `dynamic` condition, and a condition of a type with an implicit conversion to `bool` (refused).
- C#: an inner `o is T t` or `out var x` used only in the inner body (joined); the same name declared by a later `if` one block deeper (in the same block, the original does not compile), or used after the `if` for a field that it assigns (refused).
- C#: a variable of the inner condition captured by a lambda, with a `goto` back to before the `if` (refused).
- C#: `??`, `?:`, an assignment, `||`, and a query expression as either condition, which need parentheses.
- C#: outer and inner bodies without braces; `if (a) if (b) s(); else t();` (refused: the `else` is the inner one's); a joined `if` that is itself followed by the `else` of another, `if (x) { if (a) if (b) s(); } else t();`.
- C#: after the outer `if`, an `else` inside an `#if` that is not compiled (refused).
- C#: a body with a multi-line raw or verbatim string, an `#if` or `#pragma` (refused), and a `[CallerArgumentExpression]` argument that spans lines, with and without `allowCallerInfoChanges`.

## Refusal reasons

Each language defines its own refusal codes (see [request-and-result-protocol.md](../request-and-result-protocol.md)); this spec lists none, except `internal-verification-failed`.
