# Simplify Constant Condition

Replace an `if` statement whose condition is decided by literals with the branch that runs, or take the literals out of a condition that they do not decide.

It follows [Unroll Loop](unroll-loop.md) and [Replace Condition with Known Value](replace-condition-with-known-value.md).

## Input

- A cursor on the header of an `if` statement, or of one `else if` / `elif` clause of a chain.

## Accepted conditions

The condition's value must be known from the source text alone, from:

- literals of numbers, booleans, strings, and the null value (`null`, `None`, `nil`), and a sign before a number;
- logical not, and, and or;
- equality, inequality, and ordering between two literals of the same kind, where the language defines them without conversions, warnings, or failures.

Other parts may be anything where a literal makes them [not matter, or stay](#a-condition-that-is-constant-in-part).

In the constant parts, refuse:

- names, even of constants (`const`, `static final`, `#define`, Python `__debug__`), whose values can depend on configuration: inline them first;
- calls, member access, collection displays, and identity comparisons (Python `is`, Java `==` on strings);
- comparisons that convert between kinds in ways that can warn or fail (Python bytes with a string, JavaScript `"1" == 1`);
- a condition whose evaluation fails (Python `None < None`).

### A condition that is constant in part

In the condition of an `if`, a constant operand of `and` and `or` goes away, or decides:

| Condition | Becomes |
| --- | --- |
| `True and a`, `False or a` | `a` |
| `a and True`, `a or False` | `a` |
| `False and a` | false |
| `True or a` | true |
| `a and False and b`, `a or True or b` | `a and False`, `a or True` (`a` runs, and may have an effect) |

- The rules apply inside `not`, `and` and `or` at any depth, and nowhere else: the operands of a comparison, the arguments of a call and the branches of a conditional expression stay, since there the value is used and not only its truth.
- A constant here is any part that the rules above accept, such as `1 == 1`, and it counts by its truth: `"" or a` becomes `a`.
- When the whole condition gets a value this way, the branch that runs replaces the `if`, as below.
  Otherwise the `if` stays, with the shorter condition.
- When nothing changes, as for `a and False`, refuse.
- An operand that goes away without ever running may be any expression whose absence changes nothing about how the function compiles, by the rules for [dropped branches](#python).
- Parentheses around an operand go where the shorter condition does not need them.
- Taking out a last operand (`a and True`) must not change how often the truth of `a` is tested.
  Refuse before CPython 3.7, unless testing the operands has no effect (see [Split And-Condition](split-and-condition.md#safety-argument)).
  Refuse in C# with a user-defined `&`, and in C++ with an overloaded `&&`.

## Generated form

| Condition | On an `if` | On an `else if` / `elif` clause |
| --- | --- | --- |
| True | The body replaces the whole statement, re-indented to its level (or with its braces removed, where that does not change scoping). | Its body becomes the chain's `else` block, and the clauses after it go away. |
| False | The `else` block replaces the statement; or the next `else if` / `elif` becomes the `if`; or, with neither, the statement is removed. | The clause is removed. |

### Before

```python
if 1 == 1:
    points = self.player1_points
else:
    points = self.player2_points
```

### After

```python
points = self.player1_points
```

- A block left empty gets the language's empty statement (Python `pass`).
- A braced body that declares variables keeps its braces (C#, Java, C++, TypeScript `let`/`const`, Go, Rust).
- The header lines and the dropped branch go away; a comment in them is dropped, with [`comment-lost`](../correctness-and-refusal-principles.md#trivia).
- [Lines inside string literals](../correctness-and-refusal-principles.md#re-indenting) are not re-indented.

### Python

- The constant parts are made of `int`, `float`, `complex`, `bool`, `str`, `bytes`, and `None` literals, unary `-` and `+` on numbers, `not`, `and`, `or`, and `==`, `!=`, `<`, `<=`, `>`, `>=` between literals of the same kind (numbers, strings, bytes, or `None`).
  Bytes compared with a string or a number are refused: that can warn (`python -b`) or raise (`-bb`).
- Code that never runs still affects how its function, class, or module compiles; refuse when the dropped code:
  - is what makes a name that is left local (an assignment, import, `del`, or annotation in a function), global (`global`), or a variable of an enclosing function (`nonlocal`, or an assignment that a nested function or a class body sees);
    at module level, a difference between a local and an implicit global alone is fine;
  - has a function's only `yield` (an `await` alone is fine);
  - has the only zero-argument `super()` or `__class__` in a class's methods, or the only annotation scope, which makes the class body create `__class__` or `__classdict__`, passed to the metaclass as `__classcell__` and `__classdictcell__`;
  - has an annotated assignment in a module or class body, which sets up the annotations.
- No string becomes a [docstring](../correctness-and-refusal-principles.md#docstrings).
- Limitation: introspection can see that the code is gone (`co_consts`, `co_varnames`, a class's `__static_attributes__`).

## Preconditions (refuse otherwise)

- The cursor is on the header of an `if` statement or an `else if` / `elif` clause, and the condition is accepted.
- Removing the code that does not run changes no declaration, scope, or compile-time property of the code that is left.
  Besides [Python's cases](#python), such code is:
  - C#: the only `yield` of an iterator;
  - JavaScript: a `var` or function declaration that is hoisted out of the branch;
  - C, C++, C#: a preprocessor directive;
  - C, C++, C#, Go: a label that is the target of a jump from outside the dropped branch.
- C++: not inside a template.
- The result still compiles: where unreachable code is an error (Java), refuse a kept body that cannot complete normally (it ends in `return`, `throw`, `break`, or `continue`) followed by more statements, or remove those only as a separate step.
  Where it is only a warning (C#), [proceed](../limitations.md#not-part-of-behavior).
- No declaration in the kept body would clash with, or start shadowing, one in the enclosing block once its braces are removed (keep the braces otherwise).

## Safety argument

*What changes:* the constant condition or operands are no longer evaluated, and the code that never ran is gone.

1. *Same branch:* literals and built-in operators give the same value each time, without effect, failure or warning.
1. *Same meaning of the code that stays:* the removed code declares no name that the rest uses, is no jump target, and does not change how the function compiles; the kept body has the same scope.
1. *Same end:* where the kept body can complete, the statement after the `if` runs next, as before.
1. *Shorter condition:* the same operands run in the same order, with the same truth and the same number of truth tests.

*Assumptions:* nothing reads the compiled code of the function or the text of its source (see [Reflection and dynamic access](../limitations.md#reflection-and-dynamic-access)).

## Edge cases that must be handled (tests required)

Each form, rule and refusal above, and:

- The first, a middle and the last clause of a chain, with and without an `else`.
- Each row of the table, also nested in `not`, `and` and `or`, with an `a` whose truth test has an effect, and one that would raise if it ran.
- `True and (a or b)` as a whole condition and as an operand of `and`; an operand that spans lines; a comment beside a constant (dropped, with `comment-lost`).
- `(a and True) == b` and `f(True and a)` (refused).
- An operand that never runs and has the only `:=` of a local, or the only `yield` (refused).
- An empty branch, and an `if` that is the only statement of its block.
