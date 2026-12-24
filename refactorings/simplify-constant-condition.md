# Simplify Constant Condition

Replace an `if` statement whose condition is decided by literals alone with the branch that runs.

It is the step after [Unroll Loop](unroll-loop.md), which leaves `if (i == 1)` in each copy, once the loop variable's value is inlined into the condition.

## Input

- A cursor on the header of an `if` statement, or of one `else if` / `elif` clause of a chain (for example on the `if` or `elif` keyword).

## Accepted conditions

The condition's value must be known from the source text alone, with no evaluation that could be observed, vary, or fail:

- literals of numbers, booleans, strings, and the null value (`null`, `None`, `nil`), and a sign before a number;
- logical not, and, and or;
- equality, inequality, and ordering between two literals of the same kind, where the language defines them without conversions, warnings, or failures.

Names are refused even when they are constants (`const`, `static final`, `#define`, Python `__debug__`): their values can depend on configuration or build flags, and inlining them first is a separate step.
Calls, member access, collection displays, identity comparisons (Python `is`, Java `==` on strings), and comparisons that convert between kinds in ways that can warn or fail (Python bytes with a string, JavaScript `"1" == 1`) are refused.
A condition whose evaluation fails (Python `None < None`) is refused: the original fails there, and neither branch does.

## Generated form

For an `if`:

- Condition true: the body replaces the whole statement, re-indented to the statement's level (or with its braces removed, where that does not change scoping); the `else if` and `else` clauses go away.
- Condition false: the `else` block replaces the statement; or, when the next clause is an `else if` / `elif`, it becomes the `if`; or, with neither, the statement is removed.

For an `else if` / `elif` clause:

- Condition true: its body becomes the chain's `else` block, and the clauses after it go away.
- Condition false: the clause is removed, and the chain goes on with the next clause.

```python
# Before
if 1 == 1:
    points = self.player1_points
else:
    _result += "-"
    points = self.player2_points

# After
points = self.player1_points
```

A block left empty gets the language's empty statement (Python `pass`), and a braced body that declares variables keeps its braces, so the declarations keep their scope (C#, Java, C++, TypeScript `let`/`const`, Go, Rust).

### Python

- The condition is made of `int`, `float`, `complex`, `bool`, `str`, `bytes`, and `None` literals, unary `-` and `+` on numbers, `not`, `and`, `or`, and `==`, `!=`, `<`, `<=`, `>`, `>=` between literals of the same kind (numbers, strings, bytes, or `None`).
  Bytes compared with a string or a number are refused: `python -b` makes that warn, and `-bb` raise.
- Code that never runs still affects how its function, class, or module compiles, so dropping it can change behavior; refuse when the dropped code:
  - is what makes a name that is left local (an assignment, import, `del`, or annotation in a function), global (`global`), or a variable of an enclosing function (`nonlocal`, or an assignment that a nested function or a class body sees);
    at module level, a local and an implicit global are looked up the same way, so that difference alone is fine;
  - has a function's only `yield`, which makes it a generator (an `await` alone is fine: an `async def` is a coroutine either way);
  - has the only zero-argument `super()` or `__class__` in a class's methods, or the only annotation scope, which makes the class body create `__class__` or `__classdict__`, passed to the metaclass as `__classcell__` and `__classdictcell__`;
  - has an annotated assignment in a module or class body, whose presence alone sets up the annotations.
- A string that becomes the first statement of a module, class, or function body becomes its docstring: refuse.
- The `if`, `elif`, and `else:` lines and the dropped branch go away; a comment in them is dropped, with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)).
- Lines inside multi-line strings are not re-indented.
- Introspection can still see that the code is gone (a code object's `co_consts` and `co_varnames`, a class's `__static_attributes__`); the implementation documents that as a limitation.

## Preconditions (refuse otherwise)

- The cursor is on the header of an `if` statement or an `else if` / `elif` clause.
- The condition is accepted (above), and evaluating it succeeds.
- Removing the code that does not run changes no declaration, scope, or compile-time property of the code that is left (Python's cases above).
  Other languages have such cases too: the only `yield` of a C# iterator, a `var` or function declaration that JavaScript hoists out of the branch, and a preprocessor directive (C, C++, C#), which takes effect even in code that never runs.
  Labels in the dropped branch (C, C++, C#, Go) must not be the target of a jump from outside it.
  In C++, refuse inside templates, where a branch of `if constexpr` is not instantiated and the rules differ.
- The result still compiles: where unreachable code is an error (Java), a kept body that cannot complete normally (it ends in `return`, `throw`, `break`, or `continue`) followed by more statements makes them unreachable; refuse, or remove them only as a separate step.
  Where it is only a warning (C#), proceed (see [limitations.md](../limitations.md#not-part-of-behavior)).
- No declaration in the kept body would clash with, or start shadowing, one in the enclosing block once its braces are removed (keep the braces otherwise).
- A string would not become a docstring (Python).

## Safety argument

*What changes:* the condition is no longer evaluated, and the code that never ran is gone.

1. *Same branch.*
   The condition is made of literals and built-in operators, so its value is the same each time, and the branch that stays is the one that always ran.
1. *Nothing else is lost.*
   Evaluating the condition has no effect, cannot fail and gives no warning at run time.
1. *Same meaning of the code that stays.*
   The removed code changed nothing by being there: it declares no name that the rest uses, is no jump target, and does not make its function a generator or change its scopes.
   The kept body has the same scope (its braces stay where it declares something that needs them), and no string in it becomes a docstring.
1. *Same end.*
   Where the kept body can complete, the statement after the `if` runs next, as before.

*Assumptions:* nothing reads the compiled code of the function or the text of its source (see [limitations.md](../limitations.md#reflection-and-dynamic-access)).

## Edge cases that must be handled (tests required)

- Conditions that are true and false, on an `if` with and without an `else`, and on the first, a middle and the last clause of a chain.
- `not`, `and`, `or`, nested, and comparisons of numbers, strings and null values.
- A condition with a name, a call, an identity comparison, or operands of different kinds (refused); one whose evaluation fails, such as Python `None < None` (refused).
- A kept body that declares a variable whose name the enclosing block also uses.
- A kept body that ends in `return` with statements after the `if` (refused in Java).
- An empty branch, and an `if` that is the only statement of its block (Python `pass`).
- Python: dropped code that has the only assignment of a local, the only `yield`, a `global`, or the only `super()` or `__class__` of a class (refused).
- Python: a string that would become a docstring (refused).
- A dropped C# branch with the only `yield`, a dropped JavaScript branch with a `var` that later code uses, and a dropped label that a `goto` targets (refused).
- A comment in the dropped code or header (dropped, with `comment-lost`), and a multi-line string in the kept body.
