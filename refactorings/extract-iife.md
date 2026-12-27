# Extract Non-capturing Lambda / IIFE

(In C#, also called "extract static lambda".)

Wrap a selected expression or sequence of statements in an immediately-invoked function.
Variables the code would capture from the surrounding scope are passed in as parameters instead, so the function captures nothing (except `this` in C++ and TypeScript, see below).

## Input

- A range selection covering exactly one expression, or a contiguous sequence of whole statements in the same block.
- `allOccurrences` (optional, default `false`): give every match of the selected expression a call of one function, or refuse (see [All occurrences](#all-occurrences)).
- `newName`: the name of that function, required with `allOccurrences` and not accepted without it.

## Generated form

### C #

Uses `Func`/`Action` with a `static` lambda.

#### Before

```csharp
var total = /*[*/price * qty/*]*/;
```

#### After

```csharp
var total = ((Func<decimal, int, decimal>)(static (price, qty) => price * qty))(price, qty);
```

Statements use `Action<...>` (or `Func<...>` when values flow out).

**Writes to outer variables**: since `Func`/`Action` cannot have `ref`/`out` parameters, any outer variable assigned in the selection and read afterwards is returned in a tuple and reassigned at the call site:

```csharp
(a, b) = ((Func<int, int, (int, int)>)(static (a, b) => { a++; b = a * 2; return (a, b); }))(a, b);
```

`this` and instance members used in the selection are passed explicitly as a parameter.
Refuse if `this` is a struct and the selection mutates it, or if the selection uses `base.`.

### C++

Uses `[]` lambdas, or `[this]` when the selection uses members.
Captured locals are passed as parameters (by reference where the selection writes to them or where copying would change behavior).

```cpp
auto total = [](double price, int qty) { return price * qty; }(price, qty);
```

### Python

A `lambda` can only hold an expression, so expressions use `lambda` and statements use a nested `def` named `_extractedN` (N chosen to be unique in scope), defined immediately before its single call:

```python
def _extracted1(a, b):
    a += 1
    b = a * 2
    return a, b
a, b = _extracted1(a, b)
```

Writes are returned and reassigned at the call site, as in C#.

### Java

A lambda cannot be called directly, so it is cast to a functional interface and its method is called.
Lambdas can only capture effectively final locals, so every local the selection uses is passed in, as in C#.
`this` and instance members are passed explicitly, as in C#.

```java
int total = ((IntBinaryOperator) (price, qty) -> price * qty).applyAsInt(price, qty);
```

The interface is a `java.util.function` type only when its parameter and return types match exactly, without boxing (`Function`, `Supplier` and `BiFunction` for reference types; `IntUnaryOperator`, `DoubleSupplier`, `ToIntFunction` and the like for primitives) and the selection throws no checked exception.
Boxing would change `==` on the parameters and could add a `NullPointerException` on unboxing.
In every other case the tool declares a local interface immediately before the enclosing statement, with exact types and a `throws` clause listing the checked exceptions the selection can throw:

```java
interface Extracted1 { double apply(double price, int qty) throws IOException; }
double total = ((Extracted1) (price, qty) -> price * read(qty)).apply(price, qty);
```

With either interface, refuse an expression that is a call or field access whose erased declared type is not a subtype of the expression's erased type (a generic `list.get(0)`): returning it from the function adds a cast that the original did not have, and that throws on heap pollution.

Writes to more than one outer variable are returned in a local record and assigned back:

```java
record Extracted1Result(int a, int b) {}
var r = ((Extracted1) (a, b) -> { a++; b = a * 2; return new Extracted1Result(a, b); }).apply(a, b);
a = r.a();
b = r.b();
```

Local interfaces and records are implicitly static, so when a type mentions a type variable of the enclosing method, the local interface declares it as its own type parameter.
Where no statement can hold the declaration (a field initializer, an explicit constructor call's arguments), refuse.

### TypeScript

An arrow function called immediately.
Arrow functions take `this` from the enclosing scope, so `this` is not passed in (like C++ `[this]`).

```typescript
const total = ((price: number, qty: number): number => price * qty)(price, qty);
```

Writes are returned in an object and assigned back with object destructuring, which, unlike array destructuring, does not use the iterator protocol:

```typescript
({ a, b } = ((a: number, b: number): { a: number; b: number } => { a++; b = a * 2; return { a, b }; })(a, b));
```

Types are written out (`typeof x` is allowed where a type has no name).

### Rust

A closure called immediately.

```rust
let total = (|price: f64, qty: i32| -> f64 { price * qty as f64 })(price, qty);
```

Values of `Copy` types are passed by value.
Other values the selection only reads are passed as `&T`, and values it mutates as `&mut T`, so nothing moves and writes go straight to the caller's variable (the body dereferences them where needed).
A value the selection moves is passed by value only if the move is unconditional.
`self` becomes a parameter named `this`.
Writes to `Copy` locals may instead be returned in a tuple and assigned with destructuring assignment, `(a, b) = (...)(a, b);`.
Parameter types are written where nameable; closure, `impl Trait` and other unnameable types are left to inference, and the type check confirms the inferred types are the same.

### Go

A function literal called immediately.

```go
total := func(price float64, qty int) float64 { return price * float64(qty) }(price, qty)
```

Writes use multiple return values: `a, b = func(a, b int) (int, int) { a++; b = a * 2; return a, b }(a, b)`.
A method receiver is an ordinary variable and is passed like any other.

## All occurrences

With [`allOccurrences`](../request-and-result-protocol.md#all-occurrences), one function is assigned to a new local variable, `newName`, and every match in the function that holds the selection becomes a call of it.
The expression is then in one place, and each call still evaluates it there and then, with the current values.
So this works where [Extract Variable](extract-variable.md#when-the-value-changes-in-the-middle) must refuse because a value changes in the middle.

### Before

```python
def report(a, b, log):
    log(a + b)
    a = a * 2
    log(a + b)
    return a + b
```

### After

```python
def report(a, b, log):
    foo = lambda a, b: a + b
    log(foo(a, b))
    a = a * 2
    log(foo(a, b))
    return foo(a, b)
```

It is the same as wrapping each match in an IIFE of its own, and then sharing one function between them.

- Only an expression can be selected, not statements.
- Each match must be one that this refactoring accepts as its only selection, with the same parameters.
  So a variable that may be unassigned at a match, an assignment expression, `await` and `yield` are refused, and a match that runs conditionally or in a loop is fine.
- That the values stay the same is not needed, so nothing is checked for it.
- The function is assigned immediately before the statement that holds the first match, in the innermost block that holds every match.
  Creating it has no effect and can't fail, so it doesn't matter that a match may not run.
- A match in a nested function, lambda, comprehension or class is refused, unless the tool proves that the function's variable gives the same there.
- The new name follows the rules of [New names](../correctness-and-refusal-principles.md#new-names).
- The scope is the function that holds the selection.
  Refuse a selection at module level, or in a field initializer, where the new variable would be a member that other code can see.
- In a language that writes types, the variable has the type to which the IIFE casts the lambda, such as `Func<decimal, int, decimal>`, or the local interface.
  C++ uses `auto`, and TypeScript and Rust infer the type from the written parameter types.
  A match that needs other parameter or result types than the first is refused.

## A variable declared in the selection and used after it

Such a variable must still exist after the call, with the same type and value:

- C# and Python: it is returned like a variable that the selection writes.
  In C# the declaration moves to the call, with the same type; in Python the assignment at the call binds it.
- Java: it is declared before the call and assigned from the result.
- TypeScript: refused (see [Preconditions](#preconditions-refuse-otherwise)).
- Rust: it is returned, in a tuple when there are several, and declared by a `let` at the call, with the same type and `mut` where it was: `let (a, mut b) = (|...| { ...; (a, b) })(...);`.
- Go: it is returned, and declared at the call with `:=`.
  When the selection also writes other variables, or `:=` would give another type, it is declared before the call with `var` and assigned from the result, so that `:=` cannot declare a second variable.
- C++: a single variable is returned by value, and declared at the call with the same type and `const` as in the selection: `int total = [](double price) -> int { int total = ...; return total; }(price);`.
  Its type must be trivially copyable and not an array, a reference or `volatile`, so that no copy or destructor can be observed.
  It is refused when the variable is `static`, when it is used in a constant expression, and when there are several such variables: with structured bindings, `decltype` and lambda captures could behave differently.
- C++, Rust and Go: refused when the selection takes the variable's address or a reference to it that lives on, or a closure that lives on captures it by reference, because the variable after the call is another one.

Anything else that the selection declares and later code uses, such as a function or a type, is refused, except a Python `def`, `class` or import, which binds a variable.

## A selection that returns

A selection of statements may contain a `return` of the enclosing function when every path through it ends the function, and it is the function's tail or [no path goes on after it](#not-the-tail).
The call then ends the function too: `return` is part of the generated form, and the moved `return` statements stay as they are.

### Before

```csharp
decimal Shipping(Order order)
{
    var weight = order.Weight;
    /*[*/if (weight > 20) return 15m;
    return 5m;/*]*/
}
```

### After

```csharp
decimal Shipping(Order order)
{
    var weight = order.Weight;
    return ((Func<decimal, decimal>)(static (weight) =>
    {
        if (weight > 20) return 15m;
        return 5m;
    }))(weight);
}
```

This section applies only when the selection contains a `return` that belongs to the enclosing function.
A `return` of a function nested in the selection does not count, and a selection whose only exit is a `throw` follows the rules for any other selection.

### The tail

The enclosing function is the innermost function, method, constructor, destructor, accessor, operator or lambda around the selection that has a block as its body.
The selection is its **tail** when it is one or more consecutive statements directly in that block, and the last one is the block's last statement.

These are not the tail, and are refused unless [no path goes on after them](#not-the-tail):

- Statements in a block nested in the body: a plain block, a branch, a loop, a `switch`, a `try`, `using`, `lock` or `with`, even when nothing follows that statement.
- A selection that another statement follows, even one that never runs, such as a C# local function declared after the last `return`.
- The body or a handler of a C++ function-try-block.
- Top-level code of a file, which is not a function body (C# top-level statements).

### Every path

Every path through the selection returns, throws, or never ends.
A path that reaches the end of the selection (falls through) is accepted only when falling off the end of the enclosing function and of the new one give the caller the same result:

- The enclosing function returns no value: a `void` function, a constructor, a setter, a C# `async Task`.
- Python and TypeScript, also when other paths return a value: the new function gives `None` or `undefined`, and so did the enclosing one.

In every other function a path that falls through is refused.
C# and Java compilers already reject one.
In C++ it is refused in every function that returns a value, `main` included: `main` returns 0 there, and the new function has undefined behavior.
The tool proves that a C++ path does not fall through, and refuses when it cannot; a `switch` over all the enumerators of an `enum` without a `default` can fall through.

### Not the tail

(Python and C#, so far.)

`return f(...)` ends the function from anywhere, so a selection in a branch, a loop, a `try` or a `with` is accepted too, also with code after it, when:

- No path goes on after the selection: each one returns, throws or never ends.
  The tool proves that by following the statements.
  A loop counts as one that can end, except `while True:` without a `break`; a `with` as one that can suppress an exception, except for a file that the built-in `open` returns; and a `finally` clause with a `break` or `continue` as one that takes back the `return`.
- No code that can run after the `return` sees a variable that the selection writes or deletes.
  Within the function, that is only code of a `try` or `with` around the selection: a `finally` clause, a handler, and what follows when an exception is caught or suppressed.
- The function is not an async generator, where the call is no `return`.

A path that does fall through is accepted where the selection is last in a branch of an `if` or `match` that ends the function's body, by the rule for the tail.

In C#, the compiler already decides whether the end of the selection can be reached.
Where a function takes a bare call, a `return;` follows it, unless the selection is the tail or last in such a branch: `Send(order); return;`.
So the selection cannot be a statement without braces there, which has room for one statement.
A `using` declaration is accepted in a selection that returns, since its block ends with the function.

#### Before

```python
def score(first, second):
    if first >= 4 or second >= 4:
        lead = first - second                           # [
        if lead >= 2:
            return "Win"
        return "Advantage"                              # ]
    return f"{first}-{second}"
```

#### After

```python
def endgame(first, second):
    lead = first - second
    if lead >= 2:
        return "Win"
    return "Advantage"

def score(first, second):
    if first >= 4 or second >= 4:
        return endgame(first, second)
    return f"{first}-{second}"
```

### The call

The call is `return f(...)`, wherever the language allows it and it does the same as the selection did.
A bare call `f(...);` as the last statement is used instead in these functions, where `return f(...)` is illegal or differs and falling off the end is the same as `return;`:

| Language | Bare call |
| --- | --- |
| C# | `void` functions, constructors, finalizers, accessors without a value (`set`, `init`, `add`, `remove`), and `async` functions without a result (`async Task`, `async ValueTask`, `async void`) |
| Java | `void` methods and lambdas, and constructors |
| C++ | constructors and destructors |
| TypeScript | constructors, setters, and async generators |
| Python | async generators |

A C++ or TypeScript `void` function uses `return f(...)`, which is legal there.
In TypeScript it is also needed: a `void` function can return a value at run time, which a bare call would drop.

The new function's return type is the enclosing function's declared one, never one inferred from the returned expressions.
A Java method that returns `Object` and has `return 1;` and `return 2.0;` can return the `Integer` 1, which a new function that returned `double` would turn into 1.0.
For a C# or TypeScript `async` function it is the type its `return` statements take: the result type, and in TypeScript also a promise of it.
The new function itself is never a generator, and never `async` unless [the selection awaits](#a-selection-that-awaits).

No variable is copied back, because nothing in the function runs after the call.

### Refused

`break`, `continue`, `goto`, `yield` and `await` that leave the selection are refused as in any other selection, and so are C# `yield break` and C++ `co_return`.

In every language, refuse:

- A selection that writes or declares a variable that something other than the selection could still use after the call.
  The write stays in the new function's copy, so the other code would see the old value.
  Examples are a closure (lambda, local function, nested `def` or class, generator expression) made outside the selection, a reference or pointer to the variable, and the `arguments` object of a TypeScript function that is not in strict mode.
  A language that otherwise skips this check, because the writes are copied back, needs it here.
  A C++ variable passed by reference is not a copy, so writes to it are not refused for this.
- An enclosing function whose return type is inferred (a lambda, a TypeScript function without a return type, C++ `auto`), when its type, or the overload chosen for a call that the lambda is passed to, would not be exactly the same.

C#:

- A function that returns by `ref`.
- A selection that assigns a `ref` or `out` parameter of the enclosing function: the caller would not see the write.

Java has no refusals of its own here.

C++:

- A `return x;` that returns by value, where `x` is declared outside the selection and passed by reference, unless `x` is trivially copyable and has exactly the return type.
  In the enclosing function `x` was moved, or built in place as the result; through a reference it is copied, which can call another constructor or not compile.
- A returned reference or pointer that could refer to a parameter that the new function takes by value.
- A braced list that is returned and uses a local constant declared outside the selection: a constant may be converted to a narrower type there, and in the new function it is a parameter, which is not a constant.
- A selection with a local of a class whose moves can be observed, when the enclosing function has an earlier `return` outside the selection.
  The earlier `return` can stop the compiler from building that local in place as the result, and in the new function nothing stops it.
- A selected local, or an object the selection returns, whose address or `this` could be kept and read by a destructor of an object declared before the selection.
  Its storage lasted until the enclosing function ended, and now ends before that destructor runs.
- A selected local or temporary whose destructor can throw: the result already exists by then, and the order in which it and the outer locals are destroyed can change.
- Before C++17, a function that returns a class by value: `return f(...)` needs a copy or move constructor there, and a compiler may call it.
- A function with a deduced return type, when the selection names that function: its type is not yet known where the new function is defined.
- `[[clang::musttail]]` on a `return` in the selection: it needs the caller to have the signature of the function called.

TypeScript:

- Outside strict mode, a selection that reads or writes a parameter of a function that uses `arguments` other than to read single members: writing through `arguments` changes the parameter, and the new function has its own copy.
- An async generator with a `return` that has a value in the selection.
  Such a `return` awaits its value inside the selection's own `try`; `return f(...)` awaits it after the selection's `catch` and `finally`.
  When every `return` has no value, `return f(...)` would still await once more, which is why the call is bare.
- A constructor with a `return` that has a value in the selection.
- A function without a declared return type whose inferred type would change.
  TypeScript infers a type predicate (`x is string`) only from a `return` in the function itself, and a union from the returned expressions together.

Python:

- A selection in which only code after a `return` or `raise`, which never runs, reads a variable from outside, unless the variable is passed all the same.
  The read makes the variable no input, so in the new function the name would mean another variable.
  This also applies to a selection without `return`.

A selection may return a `def` or class that it defines, as a decorator returns its wrapper.
Its `__qualname__` then names the new function, which is a [limitation](../limitations.md#extracted-definitions-the-qualified-name-changes).
Such a definition is a closure created in the selection, so the [precondition](#preconditions-refuse-otherwise) on those applies, and matters more here, because it runs after the enclosing function ended.
Refuse when a variable that it uses from outside the selection could still be assigned, such as by a closure with `nonlocal` made before the selection.

The closure check above is the one that a Python implementation is most likely to have skipped.

Rust and Go refuse every `return` that leaves the selection: no argument has been made for them yet (drop order and `defer` with named results).

## A selection that awaits

(C# only, so far.)

The new function is `async` and returns a `Task` or `Task<T>` of what it would return otherwise, and the call is awaited: `var order = await LoadOrder(id);`, or `return await LoadOrder(id);` for [a selection that returns](#a-selection-that-returns).
Accepted in an `async` function that returns `void`, `Task` or `ValueTask`, or is an async iterator.

An awaited async function does three things that the selection did not, so refuse (`contains-await`) where one of them can be seen:

- *It goes on where its caller awaits it.*
  When every `await` in the selection has `ConfigureAwait(false)`, the call gets it too, and when none has, it does not.
  Refuse a mix, since where the code goes on then depends on which `await` had to wait, and an awaited object other than a task, a `ValueTask`, `Task.Yield()`, or an `IAsyncEnumerable` or `IAsyncDisposable`.
  With some contexts, the code after the call [can run one callback later](../limitations.md#code-after-an-extracted-await-can-run-one-callback-later), which is a limitation.
- *It catches every exception, and throws it again at the `await`.*
  The `finally` clauses of the selection, and of what it calls, run before an exception filter of a `try` around it, instead of after it: refuse a filter there.
- *It puts back the values that flow with the execution* when it returns: `AsyncLocal`, the current culture, `Activity.Current`, logging scopes.
  Refuse a change of one in the selection, or in code of the workspace that it can run, unless no code of the function runs after the selection.
  Any use that is not plainly a read is a change, and calls that the compiler makes count, such as `Dispose` of a `using`.
  When the workspace has such a change anywhere, also refuse a selection that runs code which can't be followed, such as a delegate.
  A library method that changes one is a [limitation](../limitations.md#values-that-flow-with-the-execution).

Also refuse a selection in an instance member of a struct, since an async method works on a copy of `this`.

## Preconditions (refuse otherwise)

- TypeScript: the selected statements do not start with a string literal. It can be a directive such as `"use strict"`, or become one of the new function (with or without `return`).
- The selection is a complete expression, or complete statements in a single block.
- No non-local control flow leaves the selection: `return`, `break`, `continue`, `goto`, `yield`, labels.
  (Future refactorings will help users eliminate these first.)
  The one exception is `return` in the function's tail, under the rules of [A selection that returns](#a-selection-that-returns).
- No `await` in the selection, except in C#; see [A selection that awaits](#a-selection-that-awaits).
- The type of the expression and every parameter can be written out explicitly (no anonymous types in C#, etc.).
- Wrapping does not change the type, conversion, or overload resolution of the expression (target typing: `null`, `default`, lambdas, `new()`, collection expressions, implicit conversions).
- Evaluation order and evaluation count of every subexpression are unchanged.
- No variable that is a [constant](../behavior-change-hazards.md#h-9-constants) (a Java `final` local with a constant initializer, a C# `const` local) becomes a parameter, and the selection is not part of an expression the compiler folds or shares as one object (Python tuples and operators over literals, H-12).
- A closure created in the selection (lambda, local function, anonymous class, nested `def`) that uses an outer variable would capture the new parameter, a copy, instead of the variable.
  Refuse unless that variable is not written, inside or outside the selection, while the closure can still run.
- C#: no `ref` locals, `ref struct` values, `stackalloc`, pointers or `fixed` across the boundary; no `base.` access; definite-assignment state is preserved.
- C++: object lifetimes, temporary lifetime extension, copy elision, destructor timing, value category and `decltype` of the expression are unchanged.
- C++: a selection that could be part of a constant evaluation, in a `constexpr` function or lambda, still can be; refuse it before C++17, where no lambda is `constexpr`, and when a compiler could find that the new lambda is not.
- Python: no zero-argument `super()`, `__class__`, `locals()`, `globals()` mutation, `nonlocal`/`global` targets, or walrus targets crossing the boundary.
- Java: no `super.` access, `yield` (in a switch expression), or qualified `Outer.this`; no local class declared in the selection and used after it; definite-assignment state is preserved; a variable declared in the selection and used after it is declared before the call and assigned from the result.
- TypeScript: no `arguments`, `new.target`, `super`, `var` or function declarations (hoisted to the enclosing function) in the selection; no `let`, `const` or `class` declared in the selection and used after it (the temporal dead zone and `const` could not be kept); every expression in the selection keeps its type (contextual typing of lambdas and object literals, literal types of `const`); no `const enum` or decorator metadata whose emitted code would change.
- Rust: no `?`, `.await`, labeled `break` or `return` out of the selection; not in a `const` context (closures cannot be called there); no temporary with an observable `Drop` (a `MutexGuard`, a type with a user `Drop`) whose lifetime would end at the closure's return instead of the enclosing statement; no conditional move of a value with drop glue; the borrow checker accepts the result.
- Go: no `defer` (it would run when the function literal returns), `recover()`, `goto`, labels, `fallthrough`, `break`, `continue` or `return` out of the selection; not in a constant expression; an untyped constant expression keeps its type (write the return type it had in context, and refuse non-constant shifts whose type came from context); every type is nameable from the current package.
- Where a language cannot express the form in a given context, the tool refuses: Java where no statement can hold a needed local declaration, Rust `const` contexts, Go constant expressions.

## Safety argument

*What changes:* the selected code runs inside a function that is created and called at the same point, once for each time the selection would have run.
Variables from outside are copied in at the call, and the ones that are needed afterwards are copied out at the return.

1. *Same order and count.*
   The call is where the selection was.
   Reading the arguments has no effect and cannot fail, because each is a plain variable that is definitely assigned.
1. *Same values inside.*
   A copy equals the variable for as long as the selection runs, because nothing else can write the variable in that time, and no closure, reference or pointer to it exists that would reach one and not the other.
   For a mutable value type, the copy is also not mutated without being returned.
1. *Same values after.*
   Each variable that the selection can write and later code can read is returned and assigned.
   If the selection can leave by an exception, no such write can be observed afterwards.
   After a selection that returns, no code of the enclosing function reads a variable, except C++ destructors, which see the write because the variable is passed by reference; anything else that could read a variable the selection wrote is refused.
1. *Same operations.*
   Every operation in the selection is on the allow-list of operations that mean the same inside a lambda, with the same conversions, operators and overloads.
1. *Same use of the result.*
   The call's type and conversion are those of the selection, and the surrounding code did not depend on the selection being a variable or a [constant](../behavior-change-hazards.md#h-9-constants), or on a variable that becomes a parameter being one.
1. *Same end of the function* (only for [a selection that returns](#a-selection-that-returns)).
   Every path through the selection ended the enclosing function, and the call is that function's last statement, so it ends there too, and nothing is skipped or added.
   The selection is not nested in a statement of the enclosing function, so no loop, handler or `finally` is between the moved `return` and the caller.
   The value is converted to the same type at the same `return` statement as before, inside the selection's own `try` blocks, and `return f(...)` passes it on without another conversion, copy or `await`.
   A path that falls through gives no value, `None` or `undefined`, as the enclosing function did.
   The selection's own locals are destroyed or disposed before the enclosing function's, as before, because they were declared later.
   CPython instead releases locals in the order it first met them, so the finalizers of the two functions' locals can run in another order; that is a [limitation](../limitations.md#when-the-runtime-frees-an-object).

With `allOccurrences`, the calls share one function where each would have had its own.

1. *No code can tell.*
   The variable is only called, never passed on or compared, and the function captures nothing and has no state of its own.
1. *It is there at every call.*
   The variable is assigned once, in a block that holds every call and before the statement of the first.
   When a loop repeats that block, the variable gets an equal function again before the next call.
1. *No other name changes.*
   Nothing in the scope used or declared the new name.

*Assumptions:* the stack frame, with the generated function's name in it, and the line numbers are [not behavior](../limitations.md), while the name as [caller information](../correctness-and-refusal-principles.md#caller-information), such as C++ `__func__`, is; a thread does not race with the selection on a variable it can reach.

## Edge cases that must be handled (tests required)

For any other selection:

- An expression, a single statement, and several statements with zero, one and several writes that later code reads.
- A variable that the selection writes only on some paths, and one that an exception leaves half written inside a `try` (refused where a handler could read it).
- A variable declared in the selection and used after it.
- A closure made before the selection that shares a variable the selection writes, and a closure in the selection that captures a variable written later (refused).
- `this` and instance members; a struct that the selection mutates and `base.` or `super.` (refused).
- Target-typed expressions: `null`, `default`, a lambda, a collection expression, an untyped constant.
- A call whose overload depends on the type of the selection, and an argument that needs an implicit conversion.
- A constant that would become a parameter, and a selection inside a constant expression (refused).
- `break`, `continue`, `goto`, `yield` and `await` that leave the selection (refused), and ones wholly inside it.
- Java: a selection that throws a checked exception, one whose types need boxing, and one in a field initializer (refused).
- C++: a temporary whose lifetime a reference extends, and a local with a destructor.
- Python: `locals()`, zero-argument `super()`, and a walrus target that crosses the boundary (refused).

For [all occurrences](#all-occurrences):

- A variable that the expression reads is assigned between two matches.
- Matches in both branches of an `if`, after `and`, in a loop, and as the only match.
- A match in a nested function or a comprehension, one where a variable may be unassigned, and a name that is taken (refused).

For [a selection that returns](#a-selection-that-returns):

- The whole body, the last statements of it, and a single `return`.
- An `if` with a `return` in each branch, a guard clause before the last `return`, and a `return` in a loop, a `try` and a `finally` that are part of the selection.
- A path that throws and one that never ends.
- A path that falls through, in a function without a value and in one with a value.
- A `return` in a nested function only, and a selection that only throws (both keep the form without `return`).
- A selection that is almost the tail: followed by a statement, or last in a nested block, loop, `try` or `with` (refused).
- `break`, `continue`, `yield` and `await` next to a `return` (refused).
- A closure made before the selection that reads a variable the selection writes, and runs after the function returned or in the returned expression (refused).
- Returned expressions whose own types differ from the declared return type.
- C# and Java: a `void` method, a constructor, a lambda passed to an overloaded method; C#: `async Task`, `async Task<T>`, a `ref` return, an `out` parameter.
- C++: `main` that falls through, a constructor and a destructor, a function-try-block, a returned move-only outer local, an earlier `return` with a type that prints its moves, a scope guard that reads a selected local, a throwing destructor, a recursive `auto` function, and `musttail`.
- TypeScript: an inferred type predicate, an inferred union, a constructor, an async function that returns a promise, and an async generator with and without a value, with `catch` and `finally` in the selection.
- Python: a generator, a coroutine, an async generator, and a generator expression that reads a variable the selection writes (refused).
- Python: a returned `def` or class of the selection: a decorator's wrapper, a recursive function, and a class with private names.
- Python: a returned `def` or class that uses a variable which a closure made before the selection, or the function around the enclosing one, assigns later (refused).
- Python: a variable that only code after a `return` or `raise` reads (refused).
