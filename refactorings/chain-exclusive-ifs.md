# Chain Exclusive Ifs

Turn an `if` statement and the `if` statement right after it into one `if` / `else if` chain, when at most one of their conditions can be true.

## Before

```python
if points == 0:
    result = "Love"
if points == 1:
    result = "Fifteen"
```

## After

```python
if points == 0:
    result = "Love"
elif points == 1:
    result = "Fifteen"
```

Once the statements are one chain, other refactorings can restructure it, such as [Return from Each Branch](return-from-each-branch.md).

## Input

- A cursor on the `if` keyword (or anywhere in the header) of an `if` statement, which may already have `else if` clauses.
- `allowCustomEquality` (optional, default `false`; Python only): accept a variable whose type the tool cannot prove; see [Custom equality](#custom-equality).

The statement at the cursor is joined with the next statement of the same block, only.
To chain three statements, apply it twice with the cursor on the same `if`: the result of the first step is again an `if` / `else if` chain followed by an `if`.
Joining two at a time keeps each step's proof and each refusal about one pair of statements, and lets the caller stop at a statement that cannot join.

## Generated form

The `if` keyword of the second statement becomes `else if` (`elif` in Python).
Its condition and body, and any `else if` clauses it has, stay as they are; so do comments and blank lines between the statements.
Nothing is re-indented, so no caller information changes, and `allowCallerInfoChanges` has nothing to allow.

### Before

```csharp
if (points == 0)
{
    result = "Love";
}
// One point.
if (points == 1)
{
    result = "Fifteen";
}
```

### After

```csharp
if (points == 0)
{
    result = "Love";
}
// One point.
else if (points == 1)
{
    result = "Fifteen";
}
```

Go requires `else` on the line of the closing brace, so there the result is `} else if`, on one line.
Blank lines between the statements go away, and a comment between them is dropped, with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)), since it has no place that keeps its meaning.

## Safety argument

In the original, both statements' conditions are evaluated in turn.
In the chain, the second statement's conditions are evaluated only when no branch of the first statement ran.
So the two differ only when a branch of the first statement runs; the chain then skips the second statement's conditions, and the original evaluates them.
The preconditions make that evaluation a no-op that is false:

- Every condition compares one variable `v` with a constant, and all of them compare in the same type `T`, so `v` is converted to the same value each time.
- In `T`, `==` is an equivalence relation, has no effect, and cannot throw.
  The constants of the two statements are pairwise unequal once converted to `T`, and a value equal to two of them would make them equal.
- Between the first statement's condition that was true and the second statement's conditions, only that branch's body runs, and it cannot change `v`: no assignment is in it, and nothing else can reach `v`.

So when a branch of the first statement runs, `v` still equals that branch's constant, and every condition of the second statement is false without any effect; the original then runs nothing more, as the chain does.
When no branch of the first statement runs, both forms evaluate the same conditions in the same order.

There is no `else` on either statement: an `else` on the first would have to go, and an `else` on the second would run in the original after a branch of the first ran, but not in the chain.

Assumptions:

- No other thread writes `v` (see [Threads](../limitations.md#threads)).
- Nothing outside the workspace's source, such as an installed package or a debugger, assigns the locals of a running function (see [Reflection and dynamic access](../limitations.md#reflection-and-dynamic-access)).
- Unsafe code does not use a pointer or reference to `v` that it kept from a call that got `v` as an `out` argument, which is not valid once that call has returned, and nothing overwrites the characters of a string (see [Values that the language does not allow](../limitations.md#values-that-the-language-does-not-allow)).
- C#: no code takes an expression tree over `v` apart and rewrites it into an assignment (see [Expression trees rewritten into assignments](../limitations.md#expression-trees-rewritten-into-assignments)).
- With `allowCustomEquality`, `v` has the built-in equality.

The hazards that need a check are:

- [H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) and [H-5](../behavior-change-hazards.md#h-5-binding-at-run-time): which `==` and which conversions the conditions use.
- [H-7](../behavior-change-hazards.md#h-7-order-and-count): evaluations that the chain skips, including the initializer of an `if`.
- [H-9](../behavior-change-hazards.md#h-9-constants) and [H-10](../behavior-change-hazards.md#h-10-arithmetic-context): the values of the constants after conversion, and rounding.
- [H-11](../behavior-change-hazards.md#h-11-copies-of-values): writes to `v` through an alias or a closure.
- [H-14](../behavior-change-hazards.md#h-14-initialization-of-the-types-or-modules-involved): a constant whose reading initializes a type.
- [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration): directives between the statements or in them.

## Preconditions (refuse otherwise)

### The statements

- The cursor is on an `if` statement (not an `else if` clause), and the next statement in the same block is an `if` statement.
- Neither statement has an `else` clause.
- No `if` or `else if` of either statement has an initializer (C++, Go) or declares a variable in its condition, and none is a C++ `if constexpr` or `if consteval`.
- In languages with braces, the last body of the first statement is a block in braces.
  After an unbraced body, `else` could bind to an inner `if`: `if (v == 0) if (w) a();` followed by `if (v == 1) b();`.
- Neither statement has a label.
  In C and C++, no `case` or other label is inside a body of the first statement either: a jump to it runs the body although its condition is false.
- Between the statements there are only whitespace and comments, and no preprocessor directive.
  No conditional directive (`#if` and the like) is inside either statement, and in C++ no token of a header comes from a macro that expands to part of the statement.
- C#, C++: in every configuration, both statements and the code around them are the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).

### The conditions

- Every condition of both statements is `v == constant` or `constant == v`, with `v` the same variable each time.
  In JavaScript and TypeScript, the operator is `===`; `==` is refused.
  Parentheses around the condition or an operand are looked through.
- A constant is a literal, a literal number with a sign, or, in C# and C++, a member of an enumeration.
  Other named constants (`const`, `static final`), and enumeration members in the other languages, are refused, as for [Simplify Constant Condition](simplify-constant-condition.md#accepted-conditions): their values can depend on configuration.
- Every condition binds to a built-in `==` of [the table below](#types-of-the-variable), and evaluates it in the same type `T`, after the language's conversions of `v` and the constant.
- Each constant of the first statement, converted to `T`, is unequal to each constant of the second statement, converted to `T`.
  Compare values, not names or spellings: two members of an enumeration can have one value, and in Python `1 == True` and `0 == False`.
  C#, C++: when a constant is a member of an enumeration in the workspace, no `#if` that can differ between configurations is in the project or one that it uses, since it could give two members one value there.
  Constants within one statement need no comparison, since that statement's own conditions do not change.

### The variable

- `v` is a local variable or by-value parameter of the function that directly contains the statements: not a field, a global, a property, a `static` local, or a variable of an enclosing function.
  Reading a field or a property can run code, and a call in a body could change it.
  In C#, a parameter of a primary constructor is refused, since the compiler can make it a field.
- `v` is not itself a reference: C# `ref`, `in`, `out`, and `ref readonly` parameters and `ref` locals, and C++ references, are refused.
  C and C++ `volatile` variables are refused: their reads are observable.
- C#, C++: code of the function that `#if` leaves out in this configuration does not mention `v`.
- Every use of `v` in the function, including nested functions, is one that this list allows.
  In C#, the clauses of a query expression are nested functions too, since each is a lambda that can assign `v`, and runs when the query is enumerated.
  A lambda or a query clause is judged the same whether it becomes a delegate or an expression tree, so one that only reads `v`, such as `db.Users.Where(u => u.Id == id)`, is accepted.
  - a read of its value;
  - its declaration or an assignment to it (including compound assignment, increment, and a pattern or loop that binds it), in the function itself and outside the first statement;
  - C#: an `out` argument, outside the first statement, of a call that returns no reference or `ref struct`, and that has no argument or receiver that is a `ref struct`, so that the reference cannot outlive the call; this rule holds as well for the call that declares `v`, with `out var v`, and for the `Deconstruct` of a positional pattern that declares `v`, such as `is (var v, var w)`, which gets the variable itself as an `out` argument.

  Everything else is refused: any assignment in the first statement or in a nested function, any other reference to `v` or its address (C# `ref`, also in `return ref v` or `() => ref v`, and `in`, an extension method with a `ref this` or `in this` parameter, `&v`, and the uses below that do not say so; C++ `&v`, binding to a reference, or capture by reference; Go `&v`, or a method with a pointer receiver), and deletion.
  In C#, these uses also pass a reference to `v`, though nothing at the use says so, and are refused:
  - an operand of a user-defined operator, compound assignment operator or conversion whose parameter is `in`;
  - a pattern (also in a `switch`, and on an element of a tuple literal), a deconstruction or a `foreach` that uses `Deconstruct`, `GetEnumerator` or a property of an extension whose receiver is `ref`, `in` or `ref readonly`.

  Where the reference is made does not matter: `int& r = v;` before the statements lets a body change `v`.
- `v` has a type in the table.

### Types of the variable

| Language | Accepted types of `v` | Notes |
| --- | --- | --- |
| C# | `bool`, `char`, `sbyte` to `ulong`, enumerations, `string`, and the nullable forms of the value types | `null` is a constant for `string` and nullable types; it is in the same type `T` as the others and unequal to them. `T` is the type that the predefined operator compares in, such as `int` for a `byte`. Refused: `float`, `double`, `decimal`, `nint`, `nuint`, `object`, `dynamic`, type parameters, and any type with a user-defined `==` or conversion. |
| Java | `boolean`, `byte`, `short`, `char`, `int`, `long`, and `String` compared with `==` | `null` is a constant for `String`. Refused: `float`, `double`, boxed types, whose unboxing can throw, and enumerations, whose first read runs the static initializer. |
| C++ | `bool`, character and integer types, and enumerations | `T` is the type after the usual arithmetic conversions, so `-1` and `4294967295` are equal for an `unsigned` variable. Refused: floating-point types, pointers, and class types. |
| TypeScript, JavaScript | any | `===` runs no user code and converts nothing. Constants are number, string, and boolean literals and `null`; numbers are compared as the values they round to. |
| Go | integer types, `string`, and `bool`, including named types over them | Refused: floating-point and complex types, and interfaces. |
| Rust | integer types, `bool`, and `char` | Refused: floating-point types and any type whose `PartialEq` is not the primitive one. |
| Python | see [below](#python) | |

### Custom equality

In Python, `v == literal` calls the `__eq__` of the object that `v` holds.
That code can have effects, throw, or be true for two different literals, so the tool must prove that `v` holds only values of built-in types.
It accepts `v` when every binding of `v` is `v = literal` in its own function, with a literal of the accepted types.
A parameter, or a value that is computed or read from elsewhere, is not proven, so most real uses need the option.

With `allowCustomEquality`, the tool assumes that `v` has built-in equality without proving it, and the refactoring changes behavior if `v` holds an object whose equality has effects, throws, or is true for two of the literals.
The refusal suggests the option.
With it, the result has a warning at the variable in the first condition that says what was assumed; when the equality is proven anyway, there is no warning.

The option lifts no other precondition.
The other languages do not have it: the type of `v` is declared, or the operator runs no user code, and an overloaded `==` is refused.

## Conditions on an attribute or a field

Conditions such as `self.points == 0` are refused in every language, since a body can change the attribute.
To chain them, first make every condition read one local: [Extract Variable](extract-variable.md) of `self.points` before the first statement, with the other conditions as its `additionalOccurrences`.
That step has to prove that no body changes the attribute, or the caller has to allow it there with `allowFewerEvaluations`.
In Python, the chain then needs `allowCustomEquality`, as the local is not bound to a literal.

## Python

- Literals: `int` (including one with a sign, `-1`), `bool`, `str`, and `None`.
  `bytes` (comparing with `str` warns under `python -b`, and raises under `-bb`), `float`, and `complex` are refused.
- `v` is a name that resolves to a local or parameter of the function that directly contains both statements, read without the class-body fallback.
- The uses of `v` that [The variable](#the-variable) allows are reads, and bindings in its own function outside the first statement.
  So no body of the first statement binds or deletes `v` (assignment, augmented assignment, `:=`, `for`, `with ... as`, `except ... as`, `import`, `del`, `match` captures), and no nested function or class binds it or declares it `nonlocal`.
- Nothing in the workspace can reach locals by spelling (`locals()`, `vars()`, `eval`, `exec`, frames and `f_locals`, which since Python 3.13 writes through to the local).
- Statements at module level or in a class body are refused: a call in a body could rebind a module global or a class attribute.

## JavaScript and TypeScript

- Refuse when the function uses `eval` or `with`, or uses `arguments` while `v` is a parameter: in sloppy mode, `arguments[0] = 1` assigns the parameter.
- The narrowing of `v` in the chain can make a later comparison a type error, which refuses the result.

## After the edit

The result is analyzed again.
Refuse when it does not parse as the first statement's clauses followed by the second's in one chain, when a name binds to another symbol, or when there is a new compile error.

## Edge cases that must be handled (tests required)

- Two statements; three statements chained in two steps; a first statement that already has `else if` clauses; a second statement with `else if` clauses.
- `literal == v`, negative integers, the null value, strings, and comments and blank lines between the statements; Python one-line bodies (`if v == 1: x = 1`).
- A nested `if` in the first body (the next statement, not the next `if` in the text, is chained).
- A first body that assigns `v` (refused): the original runs both bodies.
- The same constant in both statements, and Python `1` and `True` (refused): the original runs both bodies.
- An `else` on the first statement, and on the second (refused): the original runs it after the first branch.
- A closure that assigns `v` and is called from the first body (refused), and one that only reads it (chained).
- Conditions on different variables, on an attribute or a field, or with another operator (refused).
- An unbraced first body that ends in an `if` without `else` (refused).
- A first body that leaves with `return` or `continue`.
- Python: a `v` whose value is an object with a custom `__eq__` (refused, and changed by the option, with the warning); a parameter (refused without `allowCustomEquality`, chained with it).
- C#: `ref int r = ref v;` before the statements, with a body that assigns `r`; `v` as a `ref` or `out` parameter that aliases a field that a body assigns; an extension method with `ref this` called on `v` in a body (all refused).
- C#: in a body, a user-defined conversion, a binary operator and a compound assignment operator with an `in` parameter that get `v`, and a positional pattern, a property pattern, a pattern on a tuple literal with `v` in it, and a `foreach` that call an extension with a by-reference receiver (all refused); the same with by-value parameters (chained).
- C#: a local function or lambda that returns `ref v`, called in a body as the target of an assignment (refused).
- C#: `v` declared by a positional pattern whose `Deconstruct` also returns a `ref struct` that keeps the reference (refused), and by one that has only plain `out` parameters (chained).
- C#: a query whose `select` clause assigns `v`, enumerated in a body (refused), and one that only reads it (chained).
- C#: an expression tree that reads `v`, from a lambda, such as a predicate of `IQueryable.Where`, and from a query (chained).
- C#: an expression tree that passes `v` by reference, compiled and run in a body (refused).
- C#: `v` assigned by `int.TryParse(s, out v)` or `out var v` before the statements (chained).
- C#: a `byte`, a `string` with `null`, an `int?` with `null`, and an enumeration (chained); two members of an enumeration with one value, and `'A'` and `65` (refused).
- C#: `uint v` compared with `-1`, which compares in `long`, and with `1`, which compares in `uint` (refused).
- C#: `double`, `decimal`, `object`, `dynamic`, and a class or struct with its own `==` (refused).
- C#: an `#if` or `#region` between the statements (refused); after the second one, an `else` inside an `#if` that is not compiled (refused).
- C++: `float v` with `16777216` and `16777217`, and `unsigned v` with `-1` and `4294967295` (refused); an initializer in the second statement (refused); a `volatile` variable; a `case` label in the first body (refused).
- Java: a `float` variable, and an enumeration compared after `null` (refused).
- JavaScript: `==` with `""` and `"0"` (refused).
- Go: a comment between the statements (dropped, with `comment-lost`), and an initializer in the second statement (refused).
