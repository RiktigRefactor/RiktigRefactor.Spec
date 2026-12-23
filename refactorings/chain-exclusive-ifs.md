# Chain exclusive ifs

(Draft.)

Turn an `if` statement and the `if` statement right after it into one `if` / `else if` chain, when at most one of their conditions can be true.

```python
# Before
if points == 0:
    result = "Love"
if points == 1:
    result = "Fifteen"

# After
if points == 0:
    result = "Love"
elif points == 1:
    result = "Fifteen"
```

Once the statements are one chain, other refactorings can restructure it, such as [Return from each branch](return-from-each-branch.md).

## Input

- A cursor on the `if` keyword (or anywhere in the header) of an `if` statement, which may already have `else if` clauses.
- `allowCustomEquality` (optional, default `false`): accept a variable whose type the tool cannot prove; see [Custom equality](#custom-equality).

The statement at the cursor is joined with the next statement of the same block, only.
To chain three statements, apply it twice with the cursor on the same `if`: the result of the first step is again an `if` / `else if` chain followed by an `if`.
Joining two at a time keeps each step's proof and each refusal about one pair of statements, and lets the caller stop at a statement that cannot join.

## Generated form

The `if` keyword of the second statement becomes `else if` (`elif` in Python).
Its condition and body, and any `else if` clauses it has, stay as they are; so do comments and blank lines between the statements.
In languages with braces, the second statement must follow the first's closing brace (`} if` becomes `} else if`), with only whitespace and comments between them.

## Why it preserves behavior

In the original, both statements' conditions are evaluated in turn.
In the chain, the second statement's conditions are evaluated only when no branch of the first statement ran.
So the two differ only when a branch of the first statement runs; the chain then skips the second statement's conditions, and the original evaluates them.
The preconditions make that evaluation a no-op that is false:

- Every condition is `v == literal` (or `literal == v`) for one variable `v`, with literals that are pairwise unequal.
- Evaluating `v == literal` has no effect, cannot throw, and `==` is an equivalence relation between the values `v` can hold and the literals: a value equal to two literals would make the two literals equal.
- Between the first statement's condition that was true and the second statement's conditions, only that branch's body runs, and it cannot change `v`.

So when a branch of the first statement runs, `v` still equals that branch's literal, and every condition of the second statement is false without any effect; the original then runs nothing more, as the chain does.
When no branch of the first statement runs, both forms evaluate the same conditions in the same order.

There is no `else` on either statement: an `else` on the first would have to go, and an `else` on the second would run in the original after a branch of the first ran, but not in the chain.

## Preconditions (refuse otherwise)

- The cursor is on an `if` statement (not an `else if` clause), and the next statement in the same block is an `if` statement.
- Neither statement has an `else` clause.
- Every condition of both statements is `v == literal` or `literal == v`, with `v` the same variable each time, and literals of types whose built-in equality has no effect and cannot throw (integers, booleans, strings, null / `None`, enumeration members where the language compares them by identity).
- The literals are pairwise unequal by the language's own `==`: in Python `1 == True`, `0 == False` and `1 == 1.0`, so those pairs are refused.
- `v` is a local variable or parameter of the function that contains the statements: not a field, a global, a property, or a variable of an enclosing function.
  Reading a field or a property can run code, and a call in a body could change it.
- No body of the first statement can change `v`: it does not assign, delete, or take a reference to `v` (C# `ref`/`out`, C++ `&`, Go `&v`), no closure or nested function assigns `v` (Python `nonlocal`), and no code can assign locals by spelling (Python `locals()` with `exec`, frame `f_locals`, debuggers).
- `==` on `v` is the built-in equality: see below.

### Custom equality

`v == literal` calls user code when `v` holds an object whose type defines equality (Python `__eq__`, C# and C++ `operator==`, Kotlin `equals`).
That code can have effects, throw, or be true for two different literals, so the tool must prove that `v` holds only values of built-in types whose equality with the literals is plain:

- in a statically typed language, from `v`'s declared type (C# `int`, `string`, an `enum`; Java primitives and `String` compared with `==`; C++ arithmetic types and enumerations; refuse a class type with an overloaded `operator==`);
- in Python, when every binding of `v` in the workspace is `v = literal` in its own function, with a literal of the accepted types, so its value is always such a literal (a parameter, or a value computed or read from elsewhere, is not proven).

With `allowCustomEquality`, the tool assumes that `v` has built-in equality without proving it, and the refactoring changes behavior if `v` holds an object whose equality has effects, throws, or is true for two of the literals.
The refusal suggests the option.

## Python

- Literals: `int` (including a negated one, `-1`), `bool`, `str`, and `None`.
  `bytes` (comparing with `str` warns under `python -b`, and raises under `-bb`), `float`, and `complex` are refused.
- `v` is a name that resolves to a local or parameter of the function that directly contains both statements, read without the class-body fallback.
- No body of the first statement binds or deletes `v` (assignment, augmented assignment, `:=`, `for`, `with ... as`, `except ... as`, `import`, `del`, `match` captures); no nested function or lambda assigns it; and nothing in the workspace can reach locals by spelling (`locals()`, `vars()`, `eval`, `exec`, frames and `f_locals`, which since Python 3.13 writes through to the local).
- Statements at module level or in a class body are refused: a call in a body could rebind a module global or a class attribute.

## Edge cases that must be handled (tests required)

- Two statements; three statements chained in two steps; a first statement that already has `elif` clauses; a second statement with `elif` clauses.
- `literal == v`, negative ints, `None`, strings, one-line bodies (`if v == 1: x = 1`), and comments and blank lines between the statements.
- A nested `if` in the first body (the next statement, not the next `if` in the text, is chained).
- A first body that assigns `v` (refused): the original runs both bodies.
- `1` and `True`, or the same literal twice (refused): the original runs both bodies.
- An `else` on the second statement (refused): the original runs it after the first branch.
- A closure that assigns `v` with `nonlocal` and is called from the first body (refused).
- A `v` whose value is an object with a custom `__eq__` (refused, and changed by the option).
- A parameter (refused without `allowCustomEquality`, chained with it).
- Conditions on different variables, on an attribute (`self.points`), or with another operator (refused).

## Refusal reasons

Each language defines its own refusal codes (see [protocol.md](../protocol.md)); this spec lists none, except `internal-verification-failed`.
