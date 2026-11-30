# Split and-condition

Turn an `if` whose condition is a short-circuit `and` into two nested `if` statements, splitting at the first `and`.
[Join nested ifs](join-nested-ifs.md) is the reverse.

The second operand then has a statement boundary before it, so a later refactoring (such as [Extract Variable](extract-variable.md)) can move it into a statement of its own inside the outer `if` without changing when it is evaluated.

## Input

- A cursor on the `if` keyword (Python: or the `elif` keyword).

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
Each operand keeps its text, including its parentheses; an operand is wrapped in parentheses only where its new place needs them (Python: an operand that spans lines).
The body is indented one more level; text inside multi-line string literals is not re-indented.

### C#, Java, C++, TypeScript, Go

`if (a && b) { ... }` becomes `if (a) { if (b) { ... } }`.

### Rust

`if a && b { ... }` becomes `if a { if b { ... } }`; `let` chains are not covered.

### Python

`if a and b:` becomes `if a:` with `if b:` inside it.
An `elif a and b:` with no `else` after it becomes `elif a:` with `if b:` inside it.
A body on the header's line stays on the inner header's line: `if a and b: x` becomes `if a:` and `if b: x`.

## Why it preserves behavior

Both forms evaluate `a`; evaluate `b` only when `a` is true; and run the body only when both are true.
What remains is how many times each operand's truth is tested, and when temporaries are destroyed:

- Python: the Language Reference describes `a and b` as returning `a` when `a` is false, and `if` as then testing the truth of that value, which would call a false `a`'s `__bool__` twice where the nested form calls it once.
  CPython compiles a boolean operator in a condition to conditional jumps instead, testing each operand's truth once and releasing its value right after, in both forms; this was checked on CPython 3.12 to 3.15 with `__bool__`, `__len__`, and `__del__` that log their calls.
  An implementation must have a test that fails if its interpreter stops doing this.
- C#: with a user-defined `&` and `operator true`/`operator false`, `a && b` calls `operator false` on `a` and `operator &`, and the `if` then calls `operator true` on the result; the nested form calls `operator true` on each operand.
- C++: an overloaded `operator&&` evaluates both operands and does not short-circuit.
  The temporaries of `a` live until the end of the whole condition, after `b` is evaluated; in the nested form they are destroyed before `b`.
- Rust: the temporaries of `a` are dropped at the end of the whole condition, after `b` is evaluated; in the nested form, before.
- Java, TypeScript, Go: testing a value's truth runs no user code.

## Preconditions (refuse otherwise)

- The condition is a short-circuit `and` of the language's built-in kind: C# `&&` on `bool` operands (not a user-defined `&` with `operator true`/`false`, not `bool?`), C++ the built-in `&&` (not an overloaded `operator&&`), Rust and Go `&&` on `bool`.
- C++: the first operand creates no temporary with a non-trivial destructor; Rust: the first operand creates no temporary whose type has drop glue.
- The `if` has no `else` (Python: no `elif` or `else`), which both ifs would need.
- No comment is inside the condition, where splitting it would lose it.
- The body's indentation can be extended (Python: refuse a form feed in its indentation, which resets the indentation that Python counts).
- After the edit, the syntax tree is the old one with only the `if` replaced by the nested ifs.

## Edge cases that must be handled (tests required)

- An `and` inside an operand, such as in a call's argument, which is not the one that is split.
- An `or` condition with an `and` inside it, `a or b and c` (refused: the condition is an `or`).
- Three operands, split into the first and the rest.
- An `else` (refused).
- A truth test with an observable effect (Python `__bool__` that counts its calls; C# `operator true`).
- Python: `:=` in an operand; an `elif`; a body on the header's line; an operand that spans lines; a multi-line string in the body; a class body.

## Refusal reasons

Each language defines its own refusal codes (see [protocol.md](../protocol.md)); this spec lists none, except `internal-verification-failed`.
