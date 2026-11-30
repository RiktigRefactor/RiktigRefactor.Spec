# Join nested ifs

Turn an `if` whose body is only another `if` into one `if` whose condition is the short-circuit `and` of both conditions.
[Split and-condition](split-and-condition.md) is the reverse, and its [reasons it preserves behavior](split-and-condition.md#why-it-preserves-behavior) apply here.

## Input

- A cursor on the outer `if` keyword (Python: or the `elif` keyword).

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
The inner body is indented one level less; text inside multi-line string literals is not re-indented.

### C#, Java, C++, TypeScript, Go

`if (a) { if (b) { ... } }` becomes `if (a && b) { ... }`.
C-like languages wrap a lower-precedence operand, such as `a || b`, a conditional `a ? b : c`, or an assignment.

### Rust

`if a { if b { ... } }` becomes `if a && b { ... }`; `if let` is not covered.

### Python

An `elif a:` with no `else` after it, whose body is only `if b:`, becomes `elif a and b:`.
A body on the inner header's line stays on the joined header's line.

## Preconditions (refuse otherwise)

- The outer body is only the inner `if` statement.
- Neither `if` has an `else` (Python: an `elif` or `else`).
- The joined `&&` would be the built-in short-circuit kind on the language's boolean type, as for [Split and-condition](split-and-condition.md#preconditions-refuse-otherwise); C++ and Rust: the outer condition creates no temporary with a non-trivial destructor or drop glue, which would live until after the inner condition.
- No comment is in the outer header, between the two headers, or in the inner condition.
- Python: no line to re-indent has a form feed in its indentation.
- After the edit, the syntax tree is the old one with only the outer `if` replaced by one `if` whose condition is the `and` of the operands of both conditions (an `and` chain compared as a flat list).

## Edge cases that must be handled (tests required)

- An `or` in either condition, which needs parentheses.
- Python: `:=` and a conditional expression, which need parentheses; an operand that spans lines; an `elif`; a body on the inner header's line; a multi-line string in the body.
- `and` chains in both conditions, joined into one chain.
- An `else` on the inner `if` (refused: it would belong to the joined `if`).
- More statements in the outer body after the inner `if` (refused).
- A comment between the two headers (refused).
- A truth test with an observable effect.

## Refusal reasons

Each language defines its own refusal codes (see [protocol.md](../protocol.md)); this spec lists none, except `internal-verification-failed`.
