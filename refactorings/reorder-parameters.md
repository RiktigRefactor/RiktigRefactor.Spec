# Reorder Parameters

(Part of Fowler's *Change Function Declaration*; also called *Change Signature*.)

Change the order of a function's parameters, and update every call in the workspace so that each argument still reaches the same parameter.

## Input

- A cursor on the declaration of the function, or on any reference to it.
- `parameters`: the names of all the parameters, in the new order.
  - A receiver (`self`, `cls`, the `this` parameter of a C# extension method or a TypeScript function, a Rust `self`, a Go receiver) is not listed and stays where it is.
  - Python's `*args` and `**kwargs` are listed without their stars.
  - Refuse if a name is missing, unknown or repeated, or if the order does not change.
  - The names are those in the declaration that the cursor resolves to; other declarations of the function are matched by position.
- `allowEvaluationOrderChanges` (optional, default `false`): see [Evaluation order](#evaluation-order).

## Generated form

These move `qty` before `price`, in the declaration `decimal Quote(string sku, decimal price, int qty)`.
The body does not change.

| Call | Language | Before | After |
| --- | --- | --- | --- |
| Independent arguments | all | `Quote(sku, price, 3)` | `Quote(sku, 3, price)` |
| Dependent arguments | C# | `Quote(Sku(), Price(), Qty())` | `Quote(Sku(), price: Price(), qty: Qty())` |
| | Python | `quote(sku(), price(), qty())` | `quote(sku(), price=price(), qty=qty())` |
| | Java, C++, TypeScript, Rust, Go | `quote(sku(), price(), qty())` | Refused; with `allowEvaluationOrderChanges`, `quote(sku(), qty(), price())` |

In the named form, leading arguments that still fill the same positions stay positional; from the first one that does not, every argument is named.
An argument that the call already names keeps its name and its place in both forms, as long as the call stays valid.

## Evaluation order

Each call takes the first of these that applies:

1. **Reorder the arguments**, when the ones whose order matters are independent (below), and no [omitted argument](#omitted-optional-arguments) requires names.
1. **Name the arguments** and keep their written order, in C# and Python.
1. **Reorder the arguments anyway**, when `allowEvaluationOrderChanges` is given, with a warning at the call.
   It [lifts](../correctness-and-refusal-principles.md#options-that-lift-a-refusal) no other refusal.
1. **Refuse**.
   The refusal reports every blocking call, and suggests [Extract Variable](extract-variable.md) for the arguments, and `allowEvaluationOrderChanges`.

Either every call is updated or nothing is.

### Which arguments must be independent

- Every pair of arguments whose relative order changes must be [independent](../correctness-and-refusal-principles.md#evaluation-order).
  Moving one argument past several others changes its order with each: from `(a, b, c)` to `(c, b, a)`, all three pairs change.
- In a call where an argument moves, a pair whose order the language leaves unspecified must be independent even if its order in the text does not change, since the compiler may choose by position:
  - C++: any two arguments, except in a braced initializer list;
  - Go: any two evaluations that are not both calls, receives, or logical operations, including those inside larger arguments.
- Two arguments that can both throw are not independent, even with the same type and message.
  So `Quote(x.Sku, x.Price, x.Qty)` is reordered only when at least one of `x.Price` and `x.Qty` provably cannot throw.

An argument includes everything that is done to pass it:

- its implicit conversions, such as a user-defined one, or Java unboxing, which throws on `null`;
- in C++, the construction of the parameter, and in C++ and Rust, the destruction of the argument's temporaries, which follows the order of their creation;
- an `await` or `yield` inside it, which makes it independent only of arguments that other code cannot affect, and that have no effect other code can see;
- in Rust, moving or mutably borrowing a variable, which counts as writing it: `f(v.len(), v)` cannot become `f(v, v.len())`;
- a C++ default that the call leaves out, which counts as an argument of the call, and as one that moves when its parameter does.

### Order inside the declaration

The parts of the declaration that belong to two parameters whose relative order changes must be independent; `allowEvaluationOrderChanges` does not lift this.

- Python: default values, and annotations where they are evaluated, when the `def` runs.
- TypeScript: default values and destructuring patterns, at the start of every call.
- C++ and Rust: the destruction of the parameters.
  Refuse unless at least one of the two types has no destructor with an observable effect; freeing memory is not one.

## Algorithm (normative outline)

1. Resolve the function, and every declaration it must change with: overrides, the members it implements or overrides, C# partial declarations, C++ redeclarations.
   Refuse if any of them is outside the workspace or cannot change.
1. Find every reference to any of these declarations.
   Refuse if any is not one of the [references](#the-references) allowed, or if not every call can be found.
1. For each call, record which parameter each argument fills, the conversion it goes through, and which parameters are left to their defaults.
   Refuse if a call cannot be bound exactly.
1. Reorder the parameters in every declaration, each with its name, type, modifiers, attributes, default value and comments.
   Update documentation references that spell the parameter types, such as C# `cref` and Java `{@link}`, where the tool binds them.
1. Rewrite each call by the first form that applies, also one inside an argument of another call.
1. [Verify](../correctness-and-refusal-principles.md#verification-after-transformation); no call to another overload changes.
1. **Argument check**: at every call, each argument fills the same parameter as before, through the same conversion, and the same parameters are left to their defaults.
   The re-binding check cannot see this: with parameters of the same type, a call rewritten wrongly still compiles.

## Preconditions (refuse otherwise)

### The function

- It is an ordinary function, method or constructor whose calls are written as calls.
  Refused: lambdas, operators, indexers, delegate types, and the primary constructor of a class, struct or record (a record's order is also that of its deconstruction, patterns and `ToString`).
- Nothing outside the source depends on its parameter order: not an entry point, not a member that the language calls by convention, such as C# `Deconstruct` (see [Members with a role](../correctness-and-refusal-principles.md#members-with-a-role) and [Constructors](../correctness-and-refusal-principles.md#constructors)), not foreign or exported to other languages (`extern`, `[DllImport]`, `[UnmanagedCallersOnly]`, `extern "C"`, Java `native`, cgo, a Go function implemented in assembly).
- No lambda or method reference implements it, or a member of its hierarchy (a Java functional interface).
- It has no attribute, annotation or decorator, on itself or a parameter, unless the implementation knows that it does not depend on parameter positions.
  GCC's `format` and `nonnull` and C# `[InterpolatedStringHandlerArgument]` do depend on them.
- Its body does not observe the order of its parameters: [locals by spelling](../correctness-and-refusal-principles.md#locals-by-spelling), `dir()` included but not `with`, and JavaScript `arguments`.
- It is not overloaded by TypeScript overload signatures or Python `typing.overload`.
- Python: it has no type comment for its signature (`# type: (int, str) -> None`).

### The new order

- It is a valid declaration:
  - a variadic parameter (`params`, `...`, a rest parameter) stays last;
  - required parameters stay before optional ones, where the language needs that;
  - Python parameters stay on their side of `/`, `*` and `*args`, and `**kwargs` stays last.
- A parameter whose type or default refers to another parameter still comes after it (C++ `decltype(a)`, TypeScript `b = a`).
- TypeScript: two parameter properties (`constructor(private a, private b)`) keep their relative order, which is that of the object's keys.
- C++: a function with `auto` parameters is refused if any call gives explicit template arguments.
- The new signature does not collide with another overload, hide or override another member, or fill another interface slot.

### The references

- [Every call is found](../correctness-and-refusal-principles.md#every-call-is-found): all of its rules hold.
  A Go call that passes another call's several results is refused like unpacking.
- Every other reference does not depend on the signature, such as `nameof`, an import or an export.
- No call reaches the function without the compiler or the tool binding it there:
  - C# `dynamic`, a call that an `[InterceptsLocation]` method intercepts, and a target of `[UnsafeAccessor]`;
  - Python calls through an attribute, unless the tool proves which function they reach (for `__init__`, see [Constructors](../correctness-and-refusal-principles.md#constructors));
  - TypeScript and JavaScript calls through `any`, an untyped receiver, or a computed member name, unless the tool proves that they reach something else;
  - C++ calls in a template that depend on a template parameter.
- TypeScript and Go types that the function's container is converted to and that match by structure: their member of the same name is part of the function's hierarchy, and must change with it.
  In Go this includes the interfaces in type assertions and type switches on any value that may hold the type, such as `v.(interface{ Sub(a, b int) })` where `v` is an `any`.
- No call or declaration is in a macro or a region of conditional compilation.
- No call has [observed source text](../correctness-and-refusal-principles.md#observed-source-text).

### Omitted optional arguments

Reordering two optional parameters can put an omitted one before a given one: with `f(a, b = 1, c = 2)` changed to `f(a, c = 2, b = 1)`, `f(x, y)` must become `f(x, b: y)`.
C# and Python then name the arguments in their written order, whether or not they are independent; other languages refuse, and `allowEvaluationOrderChanges` does not help.
(Passing `undefined` in TypeScript, or writing out a constant default in C++, is a possible extension.)

### When arguments cannot be named

Naming needs every argument from the first moved one on to be nameable.
These are not:

- C#: a call that passes `params` elements one by one, and a call in an expression tree where the compiler does not allow named arguments.
- C#: a call with a `ref`, `out` or `in` parameter whose arguments contain an `await` or a `ref` assignment.
- Python: an argument for a positional-only parameter, or one that `*args` collects.
- Python: a method with overrides that name the parameter differently, since the override that runs decides.
  In C#, the names are those of the declaration that the call binds to.

## Safety argument

*What changes:* the order of the parameters in the declarations, and the order or the naming of the arguments in the calls.

- The body refers to parameters by name, and does not observe their order.
- Every call is found, and the argument check shows that each parameter receives the same value.
- Only independent arguments change order, or none do when named, except in calls with the warning of `allowEvaluationOrderChanges`.

*Assumptions:* [changed signatures and external callers](../limitations.md#changed-signatures-and-external-callers), [when the runtime frees an object](../limitations.md#when-the-runtime-frees-an-object) (CPython lets go of arguments in parameter order).

Warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace); with parameters of the same type, an outside caller still compiles and passes the wrong values.

## Edge cases that must be handled (tests required)

Tests of calls record the trace of the evaluation.

- Each refusal and each dependence above.
- C# `params`, called with elements and with an array; Python positional-only and keyword-only parameters.
- Two arguments that can both throw; one that can throw and one literal.
- A local that may be unassigned, beside an argument with a side effect.
- Two arguments with side effects, swapped; one moved past two others; each with and without `allowEvaluationOrderChanges`.
- One call that blocks among several that do not: nothing changes, and with two such calls, both are reported.
- `allowEvaluationOrderChanges` in C# and Python: calls that can be named are still named, without a warning.
- An argument that writes what another reads: `M(i++, i)`, `M(F(out var n), n)`, Python `f(a := g(), a)`; in Go a variable, and a call that changes it; in Rust one that moves a variable which another reads.
- C++: arguments that depend on each other, in a call where only a third one moves; parameters and temporaries whose destructors have side effects; defaults with side effects, left out at a call.
- Parameters of the same type, in every kind of call.
- Calls that already name some arguments, in and out of order; an omitted optional argument that moves before a given one.
- A recursive call; a call nested in an argument of another call to the same function.
- Overrides and interface implementations, with different parameter names; TypeScript and Go types that match by structure; a Go type assertion from `any`; a Java interface method that a lambda or method reference implements.
- Constructors: calls from `base(...)`, `this(...)` and `super(...)`.
- An overload that the new signature collides with, or that a rewritten call would select.
- Comments beside the arguments and parameters that move.
