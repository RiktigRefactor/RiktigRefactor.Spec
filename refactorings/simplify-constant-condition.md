# Simplify Constant Condition

Replace an `if` statement whose condition is decided by literals with the branch that runs, or take the literals out of a condition that they do not decide.

It is the step after [Unroll Loop](unroll-loop.md), which leaves `if (i == 1)` in each copy, once the loop variable's value is inlined into the condition.

## Input

- A cursor on the header of an `if` statement, or of one `else if` / `elif` clause of a chain (for example on the `if` or `elif` keyword).

## Accepted conditions

The condition's value must be known from the source text alone, with no evaluation that could be observed, vary, or fail:

- literals of numbers, booleans, strings, and the null value (`null`, `None`, `nil`), and a sign before a number;
- logical not, and, and or;
- equality, inequality, and ordering between two literals of the same kind, where the language defines them without conversions, warnings, or failures.

Names are refused even when they are constants (`const`, `static final`, `#define`, Python `__debug__`): their values can depend on configuration or build flags, and inlining them first is a separate step.
Other parts of the condition may be anything where a literal makes them [not matter, or stay](#a-condition-that-is-constant-in-part).
In the constant parts, calls, member access, collection displays, identity comparisons (Python `is`, Java `==` on strings), and comparisons that convert between kinds in ways that can warn or fail (Python bytes with a string, JavaScript `"1" == 1`) are refused.
A condition whose evaluation fails (Python `None < None`) is refused: the original fails there, and neither branch does.

### A condition that is constant in part

After [Replace Condition with Known Value](replace-condition-with-known-value.md), a condition is often `True and age < 6`.
In the condition of an `if`, where only the truth of the value is used, a constant operand of `and` and `or` goes away, or decides:

| Condition | Becomes | Why |
| --- | --- | --- |
| `True and a`, `False or a` | `a` | The constant is never the answer. |
| `a and True`, `a or False` | `a` | The answer is as true as `a` is. |
| `False and a` | false | `a` never runs. |
| `True or a` | true | `a` never runs. |
| `a and False and b`, `a or True or b` | `a and False`, `a or True` | `b` never runs, but `a` does, and may have an effect, so the constant stays. |

- The rules apply inside `not`, `and` and `or` at any depth, since only truth is used there too, and nowhere else.
  `r = 1 and a` and `f(a and 1)` use the value, which is another one: `a and True` is `True` where `a` is `5`.
  So the operands of a comparison, the arguments of a call and the branches of a conditional expression stay as they are.
- A constant here is any part that the rules above accept, such as `1 == 1`, and it counts by its truth: `"" or a` becomes `a`.
- When the whole condition gets a value this way, the branch that runs replaces the `if`, as below.
  Otherwise the `if` stays, with the shorter condition.
- When nothing changes, as for `a and False`, the refactoring is refused.
- An operand that goes away without ever running may be any expression whose absence changes nothing about how the function compiles; the rules are those for [dropped branches](#python).
- Parentheses around an operand go where the shorter condition does not need them.

It is safe to take out a last operand (`a and True`) only where the language tests the truth of `a` as often as before.
CPython compiles the condition of an `if` to jumps, so it tests each operand once in both forms; before 3.7 it may test the value of the `and` again, so refuse there unless testing the operands has no effect (see [Split And-Condition](split-and-condition.md#safety-argument)).
In C# with a user-defined `&`, and in C++ with an overloaded `&&`, refuse.

## Generated form

For an `if` whose condition has a value:

- Condition true: the body replaces the whole statement, re-indented to the statement's level (or with its braces removed, where that does not change scoping); the `else if` and `else` clauses go away.
- Condition false: the `else` block replaces the statement; or, when the next clause is an `else if` / `elif`, it becomes the `if`; or, with neither, the statement is removed.

For an `else if` / `elif` clause:

- Condition true: its body becomes the chain's `else` block, and the clauses after it go away.
- Condition false: the clause is removed, and the chain goes on with the next clause.

### Before

```python
if 1 == 1:
    points = self.player1_points
else:
    _result += "-"
    points = self.player2_points
```

### After

```python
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
- The condition is accepted (above), and evaluating its constant parts succeeds.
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

When the `if` stays with a shorter condition:

1. *Same operands run, in the same order.*
   A constant operand that goes away has no effect, and it never stopped the operands after it from running; an operand that goes away for another reason stood after a constant that did.
1. *Same truth.*
   `and` and `or` are as true with the constants as without them, by the table, and in the condition of an `if` nothing but the truth is used.
1. *Same number of truth tests*, by the rule on the last operand.

*Assumptions:* nothing reads the compiled code of the function or the text of its source (see [limitations.md](../limitations.md#reflection-and-dynamic-access)).

## Edge cases that must be handled (tests required)

- Conditions that are true and false, on an `if` with and without an `else`, and on the first, a middle and the last clause of a chain.
- `not`, `and`, `or`, nested, and comparisons of numbers, strings and null values.
- A condition with a name, a call, an identity comparison, or operands of different kinds (refused); one whose evaluation fails, such as Python `None < None` (refused).
- `True and a`, `a and True`, `False or a`, `a or False`, and the same nested in `not`, `and` and `or`, with an `a` whose truth test has an effect.
- `False and a` and `True or a`, where `a` would raise.
- `a and False` (refused: `a` runs), and `a and False and b` (`b` goes away).
- `True and (a or b)` as a whole condition and as an operand of `and`; an operand that spans lines; a comment beside a constant (dropped, with `comment-lost`).
- `(a and True) == b` and `f(True and a)` (refused: the value is used).
- An operand that never runs and has the only `:=` of a local, or the only `yield` (refused).
- A kept body that declares a variable whose name the enclosing block also uses.
- A kept body that ends in `return` with statements after the `if` (refused in Java).
- An empty branch, and an `if` that is the only statement of its block (Python `pass`).
- Python: dropped code that has the only assignment of a local, the only `yield`, a `global`, or the only `super()` or `__class__` of a class (refused).
- Python: a string that would become a docstring (refused).
- A dropped C# branch with the only `yield`, a dropped JavaScript branch with a `var` that later code uses, and a dropped label that a `goto` targets (refused).
- A comment in the dropped code or header (dropped, with `comment-lost`), and a multi-line string in the kept body.
