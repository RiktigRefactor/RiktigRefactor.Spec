# Chain Exclusive Ifs

Turn an `if` statement and the `if` statement right after it into one `if` / `else if` chain, when at most one of their conditions can be true.

## Input

- A cursor on the header of an `if` statement, which may already have `else if` clauses.
- `allowCustomEquality` (optional, default `false`; Python only): see [Custom equality](#custom-equality).

Only the next statement of the same block is joined.
To chain three statements, apply it twice with the cursor on the same `if`.

## Generated form

### Before

```python
if points == 0:
    result = "Love"
# One point.
if points == 1:
    result = "Fifteen"
```

### After

```python
if points == 0:
    result = "Love"
# One point.
elif points == 1:
    result = "Fifteen"
```

The second `if` keyword becomes `else if` (`elif` in Python).
Everything else stays, including comments and blank lines between the statements.
Nothing is re-indented, so `allowCallerInfoChanges` has nothing to allow.

Go requires `} else if` on one line: blank lines between the statements go away, and a comment there is dropped, with [`comment-lost`](../correctness-and-refusal-principles.md#trivia).

## Safety argument

*What changes:* when a branch of the first statement runs, the second statement's conditions are no longer evaluated.

They would have been false without any effect: `v` still equals that branch's constant, which is unequal to every constant of the second statement in the type `T` that all conditions compare in, and `==` in `T` is an equivalence relation that has no effect and cannot throw.

Assumptions:

- [Threads](../limitations.md#threads)
- [Reflection and dynamic access](../limitations.md#reflection-and-dynamic-access): nothing outside the workspace's source assigns the locals of a running function.
- [Values that the language does not allow](../limitations.md#values-that-the-language-does-not-allow), such as a pointer to `v` kept from a call that got it as an `out` argument.
- C#: [Expression trees rewritten into assignments](../limitations.md#expression-trees-rewritten-into-assignments)
- With `allowCustomEquality`, `v` has the built-in equality.

Hazards that need a check:
[H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) and [H-5](../behavior-change-hazards.md#h-5-binding-at-run-time) (which `==` and conversions),
[H-7](../behavior-change-hazards.md#h-7-order-and-count) (skipped evaluations, including an initializer),
[H-9](../behavior-change-hazards.md#h-9-constants) and [H-10](../behavior-change-hazards.md#h-10-arithmetic-context) (converted constants, rounding),
[H-11](../behavior-change-hazards.md#h-11-copies-of-values) (writes through an alias or closure),
[H-14](../behavior-change-hazards.md#h-14-initialization-of-the-types-or-modules-involved) (a constant whose reading initializes a type),
[H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives).

## Preconditions (refuse otherwise)

### The statements

- The cursor is on an `if` statement (not an `else if` clause), and the next statement in the same block is an `if` statement.
- Neither statement has an `else` clause.
- No `if` or `else if` of either has an initializer (C++, Go) or declares a variable in its condition, and none is a C++ `if constexpr` or `if consteval`.
- In languages with braces, the last body of the first statement is in braces, so that `else` cannot bind to an inner `if`.
- Neither statement has a label.
  C, C++: no `case` or other label is inside a body of the first statement.
- Between the statements there are only whitespace and comments, and no preprocessor directive.
  No conditional directive (`#if` and the like) is inside either statement, and in C++ no token of a header comes from a macro that expands to part of the statement.
- C#, C++: both statements are [the same in every configuration](../correctness-and-refusal-principles.md#conditional-code-around-a-statement).

### The conditions

- Every condition of both statements is `v == constant` or `constant == v`, with the same variable `v`.
  In JavaScript and TypeScript, the operator is `===`; `==` is refused.
  Parentheses around the condition or an operand are looked through.
- A constant is a literal, a literal number with a sign, or, in C# and C++, a member of an enumeration.
  Other named constants (`const`, `static final`), and enumeration members in the other languages, are refused, since [their values can depend on configuration](simplify-constant-condition.md#accepted-conditions).
- Every condition binds to a built-in `==` of [the table below](#types-of-the-variable), and evaluates it in the same type `T`, after the language's conversions of `v` and the constant.
- Each constant of the first statement is unequal to each constant of the second, both converted to `T`.
  Compare values, not names or spellings: two enumeration members can have one value, and in Python `1 == True` and `0 == False`.
  Constants within one statement need no comparison.
  C#, C++: when a constant is a member of an enumeration in the workspace, no `#if` that can differ between configurations is in the project or one that it uses.

### The variable

- `v` has a type in [the table](#types-of-the-variable).
- `v` is a local variable or by-value parameter of the function that directly contains the statements: not a field, a global, a property, a `static` local, or a variable of an enclosing function.
  C#: a parameter of a primary constructor is refused.
- `v` is not a reference (C# `ref`, `in`, `out` and `ref readonly` parameters and `ref` locals; C++ references), nor C or C++ `volatile`.
- C#, C++: code of the function that `#if` leaves out in this configuration does not mention `v`.
- Every use of `v` in the function, including nested functions and C# query clauses (each is a lambda), is one of these:
  - a read of its value, also in a C# expression tree;
  - its declaration or an assignment to it (including compound assignment, increment, and a pattern or loop that binds it), in the function itself and outside the first statement;
  - C#: an `out` argument, outside the first statement, of a call that returns no reference or `ref struct`, and has no argument or receiver that is a `ref struct`.
    This holds too for the call that declares `v` with `out var v`, and for the `Deconstruct` of a positional pattern that declares `v`, such as `is (var v, var w)`.

Everything else is refused, wherever it is in the function (`int& r = v;` before the statements lets a body change `v`):

- any assignment in the first statement or in a nested function, and deletion;
- C#: `ref` (also `return ref v` and `() => ref v`), `in`, an extension method with a `ref this` or `in this` parameter, `&v`;
- C#, where nothing at the use shows the reference:
  - an operand of a user-defined operator, compound assignment operator or conversion whose parameter is `in`;
  - a pattern (also in a `switch`, and on an element of a tuple literal), a deconstruction or a `foreach` that uses `Deconstruct`, `GetEnumerator` or a property of an extension whose receiver is `ref`, `in` or `ref readonly`;
- C++: `&v`, binding to a reference, capture by reference;
- Go: `&v`, a method with a pointer receiver;
- any other reference to `v` or its address.

### Types of the variable

| Language | Accepted types of `v` | Notes |
| --- | --- | --- |
| C# | `bool`, `char`, `sbyte` to `ulong`, enumerations, `string`, and the nullable forms of the value types | `null` is a constant for `string` and nullable types, in the same `T` as the others and unequal to them. `T` is the type that the predefined operator compares in, such as `int` for a `byte`. Refused: `float`, `double`, `decimal`, `nint`, `nuint`, `object`, `dynamic`, type parameters, and any type with a user-defined `==` or conversion. |
| Java | `boolean`, `byte`, `short`, `char`, `int`, `long`, and `String` compared with `==` | `null` is a constant for `String`. Refused: `float`, `double`, boxed types (unboxing can throw), and enumerations (the first read runs the static initializer). |
| C++ | `bool`, character and integer types, and enumerations | `T` is the type after the usual arithmetic conversions, so `-1` and `4294967295` are equal for an `unsigned` variable. Refused: floating-point types, pointers, and class types. |
| TypeScript, JavaScript | any | Constants are number, string, and boolean literals and `null`; numbers are compared as the values they round to. |
| Go | integer types, `string`, and `bool`, including named types over them | Refused: floating-point and complex types, and interfaces. |
| Rust | integer types, `bool`, and `char` | Refused: floating-point types and any type whose `PartialEq` is not the primitive one. |
| Python | see [below](#python) | |

### Custom equality

Python's `v == literal` calls the `__eq__` of the object, which can have effects, throw, or be true for two literals.
So `v` is accepted only when every binding of `v` is `v = literal` in its own function, with a literal of the accepted types; a parameter or a computed value is not proven.

With `allowCustomEquality`, the tool assumes that `v` has built-in equality ([shared rules](../correctness-and-refusal-principles.md#options-that-lift-a-refusal)).
The refusal suggests the option.
The result has a warning at the variable in the first condition that says what was assumed, but none when the equality is proven anyway.

## Conditions on an attribute or a field

Conditions such as `self.points == 0` are refused in every language, since a body can change the attribute.
First [Extract Variable](extract-variable.md) of `self.points` before the first statement, with the other conditions as its `additionalOccurrences`; it must prove that no body changes the attribute, or be given `allowFewerEvaluations`.
In Python, the chain then needs `allowCustomEquality`.

## Python

- Literals: `int` (also with a sign), `bool`, `str`, and `None`.
  `bytes` (comparing with `str` can warn or raise), `float`, and `complex` are refused.
- `v` is a name that resolves to a local or parameter of the function that directly contains both statements, read without the class-body fallback.
- Bindings that [The variable](#the-variable) refuses in the first statement are assignment, augmented assignment, `:=`, `for`, `with ... as`, `except ... as`, `import`, `del`, and `match` captures.
  No nested function or class binds `v` or declares it `nonlocal`.
- Nothing in the workspace can reach [locals by spelling](../correctness-and-refusal-principles.md#locals-by-spelling).
- Statements at module level or in a class body are refused.

## JavaScript and TypeScript

- Refuse when the function uses `eval` or `with`, or uses `arguments` while `v` is a parameter (`arguments[0] = 1` can assign it).
- The narrowing of `v` in the chain can make a later comparison a type error, which refuses the result.

## After the edit

Besides the [shared checks](../correctness-and-refusal-principles.md#verification-after-transformation), the result must parse as the first statement's clauses followed by the second's in one chain.

## Edge cases that must be handled (tests required)

Each form, rule and refusal above, and:

- Three statements chained in two steps; Python one-line bodies.
- A nested `if` in the first body (the next statement, not the next `if` in the text, is chained).
- A first body that leaves with `return` or `continue`.
- A closure called from the first body that assigns `v` (refused), and one that only reads it (chained).
- C#: a `ref` or `out` parameter that aliases a field that a body assigns (refused).
- C#: each hidden reference to `v` above, in a body (refused), and the same with by-value parameters (chained).
- C#: a local function or lambda that returns `ref v`, called in a body as the target of an assignment (refused).
- C#: `v` declared by a positional pattern whose `Deconstruct` also returns a `ref struct` that keeps the reference (refused), and by one with only plain `out` parameters (chained).
- C#: a query whose `select` clause assigns `v`, enumerated in a body (refused), and one that only reads it (chained).
- C#: an expression tree that passes `v` by reference, compiled and run in a body (refused), and one that reads it, from a lambda and from a query (chained).
- C#: `int.TryParse(s, out v)` or `out var v` before the statements (chained).
- C#, refused: `'A'` and `65`; `uint v` compared with `-1` (in `long`) and `1` (in `uint`); after the second statement, an `else` inside an `#if` that is not compiled.
- C++: `float v` with `16777216` and `16777217` (refused).
