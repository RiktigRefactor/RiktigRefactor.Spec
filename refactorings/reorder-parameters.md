# Reorder Parameters

(Part of Fowler's *Change Function Declaration*; also called *Change Signature*.)

Change the order of a function's parameters, and update every call in the workspace so that each argument still reaches the same parameter.

## Input

- A cursor on the declaration of the function, or on any reference to it.
- `parameters`: the names of all the parameters, in the new order.
  A receiver (`self`, `cls`, the `this` parameter of a C# extension method or a TypeScript function, a Rust `self`, a Go receiver) is not listed and stays where it is.
  Python's `*args` and `**kwargs` are listed too, without their stars.
  Refuse if a name is missing, unknown or repeated, or if the order does not change.
  The names are those in the declaration that the cursor resolves to; other declarations of the same function may name their parameters differently, and are matched by position.
- `allowEvaluationOrderChanges` (optional, default `false`): see [Evaluation order](#evaluation-order).

## Generated form

The examples move `qty` before `price`.

### Independent arguments

#### Before

```csharp
decimal Quote(string sku, decimal price, int qty) => price * qty;
var q = Quote(sku, price, 3);
```

#### After

```csharp
decimal Quote(string sku, int qty, decimal price) => price * qty;
var q = Quote(sku, 3, price);
```

The body does not change, in any language.

### Dependent arguments, C# and Python

The arguments keep their written order, and are named:

**Before** (C#):

```csharp
var q = Quote(Sku(), Price(), Qty());
```

**After** (C#):

```csharp
var q = Quote(Sku(), price: Price(), qty: Qty());
```

**Before** (Python):

```python
q = quote(sku(), price(), qty())
```

**After** (Python):

```python
q = quote(sku(), price=price(), qty=qty())
```

Leading arguments that still fill the same positions stay positional.
From the first one that does not, every argument is named.
An argument that the call already names keeps its name and its place in both forms, as long as the call stays valid, since its name decides which parameter it fills.

### Dependent arguments, other languages

Java, C++, TypeScript, Rust and Go have no named arguments, so the tool refuses, unless `allowEvaluationOrderChanges` is given:

#### Before

```java
var q = quote(sku(), price(), qty());
```

#### After, with `allowEvaluationOrderChanges`

```java
var q = quote(sku(), qty(), price());
```

## Evaluation order

Each call takes the first of these that applies:

1. **Reorder the arguments**, when the ones whose order matters are independent (below), and no [omitted argument](#omitted-optional-arguments) requires names.
1. **Name the arguments** and keep their written order, in C# and Python, which evaluate named arguments in the order they are written.
1. **Reorder the arguments anyway**, when `allowEvaluationOrderChanges` is given, with a warning at the call.
1. **Refuse**.
   The refusal reports every blocking call, not only the first, and suggests [Extract Variable](extract-variable.md) for the arguments, and `allowEvaluationOrderChanges`.

Either every call is updated or nothing is.
`allowEvaluationOrderChanges` never replaces one of the first two forms by the third, and lifts no other refusal.
A result that relies on it gets the commit prefix `! r` (see [commit-message-generation.md](../commit-message-generation.md#results-that-rely-on-an-allow-option)).

### Which arguments must be independent

- Every pair of arguments whose relative order changes must be [independent](../correctness-and-refusal-principles.md#evaluation-order).
  Moving one argument past several others changes its order with each of them: from `(a, b, c)` to `(c, b, a)`, all three pairs change.
- Where the language leaves the order of a pair unspecified (any two arguments in C++, except in a braced initializer list; in Go, any two evaluations that are not both calls, receives, or logical operations, including those inside larger arguments), the pair must be independent even if its relative order in the text does not change.
  The compiler may choose its order from the arguments' positions, so moving a third argument can change it.
  This applies to a call only when one of its arguments moves.

An argument here includes everything that is done to pass it:

- its implicit conversions, such as a user-defined conversion, or Java unboxing, which throws on `null`;
- in C++, the construction of the parameter, and in C++ and Rust, the destruction of the argument's temporaries, which follows the order of their creation;
- an `await` or `yield` inside it, which lets other code run, so that it is independent only of arguments that other code cannot affect, and that have no effect other code can see;
- in Rust, moving or mutably borrowing a variable, which counts as writing it: `f(v.len(), v)` cannot become `f(v, v.len())`.

A C++ default that a call leaves out is evaluated at the call, so it is one of the call's arguments for these rules.
A call that leaves out a default whose parameter moves is a call in which an argument moves, even if none of the written ones does.

Two arguments that can both throw are not independent, even if they would throw the same type and message.
So `Quote(x.Sku, x.Price, x.Qty)` is reordered only when the tool proves that at least one of `x.Price` and `x.Qty` cannot throw.

### Order inside the declaration

Some languages also evaluate parts of the declaration in parameter order.
The parts that belong to two parameters whose relative order changes must be independent; `allowEvaluationOrderChanges` does not lift this, since it is about calls.

- Python: default values, and annotations where they are evaluated, run when the `def` does.
- TypeScript: default values and destructuring patterns run at the start of every call.
- C++ and Rust: parameters are destroyed in an order that depends on their position.
  Refuse unless at least one of the two types has no destructor with an observable effect.
  Freeing memory is not an observable effect.
- Python: when a call returns, CPython lets go of the arguments in the order of the parameters, which is a [limitation](../limitations.md#when-the-runtime-frees-an-object).

## Algorithm (normative outline)

1. Resolve the function, and every declaration it must change with: overrides, the members it implements or overrides, C# partial declarations, C++ redeclarations.
   Refuse if any of them is outside the workspace or cannot change.
1. Find every reference to any of these declarations, across the workspace.
   Refuse if any is not one of the references allowed below, or if not every call can be found.
1. For each call, record which parameter each argument fills, the conversion it goes through, and which parameters are left to their defaults.
   Refuse if a call cannot be bound exactly.
1. Reorder the parameters in every declaration.
   Each keeps its name, type, modifiers, attributes, default value and comments.
   Update documentation references that spell the parameter types, such as C# `cref` and Java `{@link}`, where the tool binds them.
1. Rewrite each call by the first form that applies, above.
   A call inside an argument of another call is rewritten too.
1. **Re-binding check**: every recorded reference binds to the same symbol as before, and no call to another overload changes.
1. **Argument check**: at every call, each argument fills the same parameter as before, through the same conversion, and the same parameters are left to their defaults.
   The re-binding check cannot see this: when two parameters have the same type, a call that was missed or rewritten wrongly still compiles and binds to the same function.

## Preconditions (refuse otherwise)

### The function

- It is an ordinary function, method or constructor whose calls are written as calls.
  Refused: lambdas, operators, indexers, delegate types, and the primary constructor of a class, struct or record (the order of a record's components is also that of its deconstruction, its patterns and its `ToString`).
- Nothing outside the source depends on its parameter order: not an entry point, not a member that the language calls by convention, such as C# `Deconstruct` (see [Members with a role](../correctness-and-refusal-principles.md#members-with-a-role) and [Constructors](../correctness-and-refusal-principles.md#constructors)), not foreign or exported to other languages (`extern`, `[DllImport]`, `[UnmanagedCallersOnly]`, `extern "C"`, Java `native`, cgo, a Go function implemented in assembly).
- No lambda or method reference implements it, or a member of its hierarchy: a Java lambda for a functional interface takes its parameters by position, and with parameters of the same type it still compiles.
- It has no attribute, annotation or decorator, on itself or a parameter, unless the implementation knows that it does not depend on parameter positions.
  Ones that do include GCC's `format` and `nonnull`, which count parameters, and C# `[InterpolatedStringHandlerArgument]`, which passes earlier arguments to a later one.
- Its body does not observe the order of its parameters: Python `locals()`, `vars()` and `dir()` without an argument, `eval`, `exec` and frame inspection; JavaScript `arguments` and `eval`.
- It is not overloaded by TypeScript overload signatures or Python `typing.overload`.
- Python: it has no type comment for its signature (`# type: (int, str) -> None`), which gives the types by position.

### The new order

- It is a valid declaration:
  - a variadic parameter (`params`, `...`, a rest parameter) stays last;
  - required parameters stay before optional ones, where the language needs that;
  - Python parameters stay on their side of `/`, `*` and `*args`, and `**kwargs` stays last.
- A parameter whose type or default refers to another parameter still comes after it (C++ `decltype(a)`, TypeScript `b = a`).
- TypeScript: two parameter properties (`constructor(private a, private b)`) keep their relative order, since the order in which they are assigned is the order of the object's keys.
- C++: a function with `auto` parameters is refused if any call gives explicit template arguments, since the order of the invented template parameters changes.
- The new signature does not collide with another overload, hide or override another member, or fill another interface slot.

### The references

- Every reference is a call, or one that does not depend on the signature, such as `nameof`, an import or an export.
  A function used as a value (method groups, delegates, method references, function pointers, callbacks, `functools.partial`) is refused: its calls cannot be updated.
- No call reaches the function without the compiler or the tool binding it there:
  - C# `dynamic`, a call that an `[InterceptsLocation]` method intercepts, and a target of `[UnsafeAccessor]`;
  - Python calls through an attribute, unless the tool proves which function they reach (for `__init__`, see [Constructors](../correctness-and-refusal-principles.md#constructors));
  - TypeScript and JavaScript calls through `any`, an untyped receiver, or a computed member name, unless the tool proves that they reach something else;
  - C++ calls in a template that depend on a template parameter;
  - TypeScript and Go types that the function's container is converted to and that match by structure: their member of the same name is part of the function's hierarchy, and must change with it.
    With parameters of the same type, forgetting one still compiles.
    In Go this includes the interfaces in type assertions and type switches on any value that may hold the type, such as `v.(interface{ Sub(a, b int) })` where `v` is an `any`.
- No call passes arguments that can't be matched to parameters one by one: unpacking (`*args`, `**kwargs`, spread), or a Go call that passes another call's several results.
- No call is one that would fail to bind, such as a Python call with a missing argument: the tool must not make it succeed or change its message.
- No call or declaration is in a macro or a region of conditional compilation.
- No text of a call is observed, since the call's text changes: a Python f-string with `=`, C++ macros that stringize, Rust `assert!`, `dbg!` and `stringify!`.

### Omitted optional arguments

Reordering two optional parameters can put an omitted one before a given one.
With `f(a, b = 1, c = 2)` changed to `f(a, c = 2, b = 1)`, the call `f(x, y)` must become `f(x, b: y)`.
C# and Python use the second form, naming the arguments in their written order, whether or not they are independent; other languages refuse, and `allowEvaluationOrderChanges` does not help.
(Passing `undefined` in TypeScript, or writing out a constant default in C++, is a possible extension.)

### When arguments cannot be named

The second form, and naming after an omitted argument, need every argument from the first moved one on to be nameable.
These are not:

- C#: a call that passes `params` elements one by one, and a call in an expression tree where the compiler does not allow named arguments.
- C#: a call with a `ref`, `out` or `in` parameter whose arguments contain an `await` or a `ref` assignment, since the compiler cannot keep a reference across an `await`, and the assignment can make it refer to something else.
- Python: an argument for a positional-only parameter, or one that `*args` collects.
- Python: a method with overrides that name the parameter differently, since the override that runs decides which names are accepted.
  In C#, the names are those of the declaration that the call binds to.

## Safety argument

- **What changes**: the order of the parameters in the declarations, and the order or the naming of the arguments in the calls.
- **The body** refers to parameters by name, so it means the same, given that nothing in it observes their order.
- **Each parameter receives the same value**: every call is found, and the argument check compares which argument fills which parameter, and through which conversion.
- **Evaluation order**: in the first form, only independent arguments change order.
  In the second, the language evaluates the arguments in written order, which does not change.
  The third gives up this guarantee, at the caller's request, and only for the calls that have a warning.
- **Assumptions**: the workspace is the whole program, and no code inspects the signature by reflection (see [Changed signatures and external callers](../limitations.md#changed-signatures-and-external-callers)).

When code outside the workspace could be calling the function, the tool reports the warning [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).
The warning matters more here than for other changes of a signature: when the parameters have the same type, an outside caller still compiles and passes the wrong values.

## Edge cases that must be handled (tests required)

Tests of calls record the trace of the evaluation.

- Two arguments with side effects, swapped; one moved past two others; each with and without `allowEvaluationOrderChanges`.
- One call that blocks among several that do not: nothing changes, and with two such calls, both are reported.
- `allowEvaluationOrderChanges` in C# and Python: calls that can be named are still named, without a warning.
- Two arguments that can both throw; one that can throw and one literal.
- An argument that writes what another reads: `M(i++, i)`, `M(F(out var n), n)`, Python `f(a := g(), a)`.
- An argument with `await`, and another that reads a field.
- An argument whose implicit conversion has a side effect or throws (Java unboxing of `null`).
- C++ arguments that depend on each other, in a call where only a third one moves; parameters and temporaries whose destructors have side effects.
- C++ defaults with side effects, left out at a call.
- Go: a variable, and a call that changes it.
- Rust: an argument that moves a variable which another reads.
- Parameters of the same type, in every kind of call.
- A local that may be unassigned, beside an argument with a side effect.
- Calls that already name some arguments, in and out of order; an omitted optional argument that moves before a given one.
- C# `params`, called with elements and with an array; Python positional-only and keyword-only parameters.
- A recursive call; a call nested in an argument of another call to the same function.
- Overrides and interface implementations, with different parameter names; TypeScript and Go types that match by structure; a Go type assertion from `any`.
- A Java interface method that a lambda or method reference implements.
- Constructors: calls from `base(...)`, `this(...)` and `super(...)`.
- An overload that the new signature collides with, or that a rewritten call would select.
- The function used as a value.
- Python defaults with side effects; TypeScript defaults that refer to another parameter.
- Comments beside the arguments and parameters that move.
