# Extract Non-capturing Lambda / IIFE

(In C#, also called "extract static lambda".)

Wrap a selected expression or sequence of statements in an immediately-invoked function.
Outer variables are passed as parameters, so the function captures nothing (except `this` in C++ and TypeScript).

## Input

- A range selection: exactly one expression, or contiguous whole statements in the same block.
- `allOccurrences` (optional, default `false`): give every match of the selected expression a call of one function, or refuse (see [All occurrences](#all-occurrences)).
- `newName`: the name of that function, required with `allOccurrences` and not accepted without it.

## Generated form

### C #

A `static` lambda cast to `Func`, or to `Action` for statements that give no value:

```csharp
var total = ((Func<decimal, int, decimal>)(static (price, qty) => price * qty))(price, qty);
```

- Outer variables assigned in the selection and read afterwards are returned, in a tuple when several, and reassigned at the call:

  ```csharp
  (a, b) = ((Func<int, int, (int, int)>)(static (a, b) => { a++; b = a * 2; return (a, b); }))(a, b);
  ```

- `this`, also for instance members, is passed as a parameter.
  Refuse if `this` is a struct and the selection mutates it, or if the selection uses `base.`.

### C++

`[]` lambdas, or `[this]` when the selection uses members.
Locals are passed by value, or by reference where the selection writes to them or copying would change behavior.

```cpp
auto total = [](double price, int qty) { return price * qty; }(price, qty);
```

### Python

Expressions use `lambda`.
Statements use a nested `def` named `_extractedN` (N unique in scope), immediately before its single call; writes are returned and reassigned, as in C#:

```python
def _extracted1(a, b):
    a += 1
    b = a * 2
    return a, b
a, b = _extracted1(a, b)
```

### Java

A lambda cast to a functional interface, whose method is called.
Every local that the selection uses is passed in, and `this` as in C#.

```java
int total = ((IntBinaryOperator) (price, qty) -> price * qty).applyAsInt(price, qty);
```

The interface is a `java.util.function` type only when its parameter and return types match exactly, without boxing, and the selection throws no checked exception.
Otherwise a local interface is declared immediately before the enclosing statement, with exact types and a `throws` clause for the checked exceptions the selection can throw:

```java
interface Extracted1 { double apply(double price, int qty) throws IOException; }
double total = ((Extracted1) (price, qty) -> price * read(qty)).apply(price, qty);
```

- With either interface, refuse an expression that is a call or field access whose erased declared type is not a subtype of the expression's erased type (a generic `list.get(0)`): returning it adds a cast that can throw.
- Writes to more than one outer variable are returned in a local record and assigned back:

  ```java
  record Extracted1Result(int a, int b) {}
  var r = ((Extracted1) (a, b) -> { a++; b = a * 2; return new Extracted1Result(a, b); }).apply(a, b);
  a = r.a();
  b = r.b();
  ```

- When a type mentions a type variable of the enclosing method, the local interface declares it as its own.
- Refuse where no statement can hold a needed declaration (a field initializer, an explicit constructor call's arguments).

### TypeScript

An arrow function; `this` is not passed in.
Types are written out (`typeof x` where a type has no name).

```typescript
const total = ((price: number, qty: number): number => price * qty)(price, qty);
```

Writes are returned in an object, not an array, whose destructuring would use the iterator protocol:

```typescript
({ a, b } = ((a: number, b: number): { a: number; b: number } => { a++; b = a * 2; return { a, b }; })(a, b));
```

### Rust

A closure:

```rust
let total = (|price: f64, qty: i32| -> f64 { price * qty as f64 })(price, qty);
```

- `Copy` values are passed by value.
  Others are passed as `&T` when only read and `&mut T` when mutated, dereferenced in the body where needed.
- A value the selection moves is passed by value, only if the move is unconditional.
- `self` becomes a parameter named `this`.
- Writes to `Copy` locals may instead be returned in a tuple: `(a, b) = (...)(a, b);`.
- Parameter types are written where nameable; closure, `impl Trait` and other unnameable types are inferred, and the type check confirms that they are the same.

### Go

A function literal; writes use multiple return values, and a method receiver is passed like any variable.

```go
total := func(price float64, qty int) float64 { return price * float64(qty) }(price, qty)
a, b = func(a, b int) (int, int) { a++; b = a * 2; return a, b }(a, b)
```

## All occurrences

With [`allOccurrences`](../request-and-result-protocol.md#all-occurrences), one function is assigned to a new local variable, `newName`, and every match in the function that holds the selection becomes a call of it.
Each call evaluates the expression with the current values, so this works where [Extract Variable](extract-variable.md#when-the-value-changes-in-the-middle) must refuse because a value changes in the middle.

### After

```python
def report(a, b, log):
    foo = lambda a, b: a + b
    log(foo(a, b))
    a = a * 2
    log(foo(a, b))
    return foo(a, b)
```

- Only an expression can be selected, not statements.
- Each match must be one that this refactoring accepts as its only selection, with the same parameters.
  So a variable that may be unassigned at a match, an assignment expression, `await` and `yield` are refused; a match that runs conditionally or in a loop is fine.
- Whether values change between matches is not checked.
- The function is assigned immediately before the statement that holds the first match, in the innermost block that holds every match.
- A match in a nested function, lambda, comprehension or class is refused, unless the tool proves that the function's variable gives the same there.
- `newName` follows [New names](../correctness-and-refusal-principles.md#new-names).
- Refuse a selection at module level or in a field initializer, where other code could see the new variable.
- Where types are written, the variable has the type to which the IIFE casts the lambda, such as `Func<decimal, int, decimal>`, or the local interface.
  C++ uses `auto`; TypeScript and Rust infer it from the written parameter types.
- A match that needs other parameter or result types than the first is refused.

## A variable declared in the selection and used after it

It must exist after the call with the same type and value:

- C#, Python: returned like a written variable.
  In C# the declaration, with the same type, moves to the call.
- Java: declared before the call and assigned from the result.
- TypeScript: refused (see [Preconditions](#preconditions-refuse-otherwise)).
- Rust: returned, in a tuple when several, and declared by a `let` at the call, with the same type and `mut`: `let (a, mut b) = (|...| { ...; (a, b) })(...);`.
- Go: returned, and declared at the call with `:=`.
  When the selection also writes other variables, or `:=` would give another type, it is declared before the call with `var` and assigned.
- C++: a single variable is returned by value, and declared at the call with the same type and `const`: `int total = [](double price) -> int { int total = ...; return total; }(price);`.
  Its type must be trivially copyable and not an array, a reference or `volatile`.
  Refuse a `static` variable, one used in a constant expression, and several such variables.
- C++, Rust, Go: refuse when the selection takes the variable's address or a reference to it that lives on, or a closure that lives on captures it by reference.

Refuse anything else that the selection declares and later code uses, such as a function or a type, except a Python `def`, `class` or import, which binds a variable.

## A selection that returns

Selected statements may contain a `return` of the enclosing function when every path through them ends the function, and they are its tail or [no path goes on after them](#not-the-tail).
The moved `return` statements stay as they are, and the call returns too:

```csharp
return ((Func<decimal, decimal>)(static (weight) =>
{
    if (weight > 20) return 15m;
    return 5m;
}))(weight);
```

A `return` of a function nested in the selection does not count, and a selection whose only exit is a `throw` follows the rules for any other selection.

### The tail

The enclosing function is the innermost function, method, constructor, destructor, accessor, operator or lambda around the selection that has a block as its body.
The **tail** is one or more consecutive statements directly in that block, up to its last statement.

Not the tail, so refused unless [no path goes on after them](#not-the-tail):

- Statements in a block nested in the body (a plain block, a branch, a loop, `switch`, `try`, `using`, `lock` or `with`), even when nothing follows it.
- A selection that another statement follows, even one that never runs, such as a C# local function after the last `return`.
- The body or a handler of a C++ function-try-block.
- Top-level code of a file (C# top-level statements).

### Every path

Every path through the selection returns, throws, or never ends.
A path that falls through its end is accepted only in:

- a function that returns no value: a `void` function, a constructor, a setter, a C# `async Task`;
- Python and TypeScript, also when other paths return a value.

In C++, falling through is refused in every function that returns a value, `main` included.
The tool proves that no path does, or refuses; a `switch` over all the enumerators of an `enum` without a `default` can fall through.

### Not the tail

(Python and C#, so far.)

A selection in a branch, a loop, a `try` or a `with` is accepted too, also with code after it, when:

- No path goes on after the selection: the tool proves, by following the statements, that each one returns, throws or never ends.
  - A loop can end, except `while True:` without a `break`.
  - A `with` can suppress an exception, except for a file that the built-in `open` returns.
  - A `finally` clause with a `break` or `continue` takes back the `return`.
- No code that can run after the `return` sees a variable that the selection writes or deletes.
  Within the function, that is only code of a `try` or `with` around the selection: a `finally` clause, a handler, and what follows when an exception is caught or suppressed.
- The function is not an async generator.

A path that falls through is accepted where the selection is last in a branch of an `if` or `match` that ends the function's body, by the rule for the tail.

C#:

- The compiler decides whether the end of the selection can be reached.
- Where a function takes a bare call, a `return;` follows it, unless the selection is the tail or last in such a branch: `Send(order); return;`.
  So the selection cannot be a statement without braces there.
- A `using` declaration is accepted in a selection that returns.

### The call

The call is `return f(...)`, except in these functions, where it is a bare `f(...);` as the last statement:

| Language | Bare call |
| --- | --- |
| C# | `void` functions, constructors, finalizers, accessors without a value (`set`, `init`, `add`, `remove`), and `async` functions without a result (`async Task`, `async ValueTask`, `async void`) |
| Java | `void` methods and lambdas, and constructors |
| C++ | constructors and destructors |
| TypeScript | constructors, setters, and async generators |
| Python | async generators |

C++ and TypeScript `void` functions use `return f(...)`; in TypeScript they can return a value at run time.

- The new function's return type is the enclosing function's declared one, never one inferred from the returned expressions: in Java, `return 1;` and `return 2.0;` can return an `Integer` as `Object`, but not as `double`.
  For a C# or TypeScript `async` function it is the type its `return` statements take: the result type, and in TypeScript also a promise of it.
- The new function is never a generator, and never `async` unless [the selection awaits](#a-selection-that-awaits).
- No variable is copied back.

### Refused

Besides what the [preconditions](#preconditions-refuse-otherwise) refuse, refuse C# `yield break` and C++ `co_return`, and in every language:

- A selection that writes or declares a variable that something else could still use after the call, also in a language that otherwise skips this check because writes are copied back.
  Examples are a closure (lambda, local function, nested `def` or class, generator expression) made outside the selection, a reference or pointer to the variable, and `arguments` in a TypeScript function that is not in strict mode.
  A C++ variable passed by reference is not refused for this.
- An enclosing function whose return type is inferred (a lambda, a TypeScript function without a return type, C++ `auto`), when its type, or the overload chosen for a call that the lambda is passed to, would not be exactly the same.

C#:

- A function that returns by `ref`.
- A selection that assigns a `ref` or `out` parameter of the enclosing function.

C++:

- A `return x;` that returns by value, where `x` is declared outside the selection and passed by reference, unless `x` is trivially copyable and has exactly the return type: it would be copied instead of moved or built in place.
- A returned reference or pointer that could refer to a parameter that the new function takes by value.
- A returned braced list that uses a local constant declared outside the selection: a parameter may not be narrowed there.
- A selection with a local of a class whose moves can be observed, when the enclosing function has an earlier `return` outside the selection, which can prevent building the local in place.
- A selected local, or an object the selection returns, whose address or `this` could be kept and read by a destructor of an object declared before the selection: its storage now ends earlier.
- A selected local or temporary whose destructor can throw.
- Before C++17, a function that returns a class by value.
- A function with a deduced return type, when the selection names that function.
- `[[clang::musttail]]` on a `return` in the selection.

TypeScript:

- Outside strict mode, a selection that reads or writes a parameter of a function that uses `arguments` other than to read single members.
- An async generator or a constructor with a `return` that has a value in the selection.
- A function without a declared return type whose inferred type would change, such as a type predicate (`x is string`) or a union.

Python:

- A selection, also one without `return`, in which only code after a `return` or `raise`, which never runs, reads a variable from outside, unless the variable is passed all the same: the name would mean another variable.
- A selection may return a `def` or class that it defines ([its `__qualname__` changes](../limitations.md#extracted-definitions-the-qualified-name-changes)).
  Refuse when a variable that it uses from outside the selection could still be assigned, also after the enclosing function ended, such as by a closure with `nonlocal` made before the selection.

Rust and Go refuse every `return` that leaves the selection: no argument has been made for them yet (drop order and `defer` with named results).

## A selection that awaits

(C# only, so far.)

The new function is `async` and returns a `Task` or `Task<T>` of what it would return otherwise, and the call is awaited: `var order = await LoadOrder(id);`, or `return await LoadOrder(id);` for [a selection that returns](#a-selection-that-returns).
Accepted in an `async` function that returns `void`, `Task` or `ValueTask`, or is an async iterator.

An awaited async function does three things that the selection did not; refuse (`contains-await`) where one can be seen:

- *It goes on where its caller awaits it.*
  When every `await` in the selection has `ConfigureAwait(false)`, the call gets it too, and when none has, it does not.
  Refuse a mix, and an awaited object other than a task, a `ValueTask`, `Task.Yield()`, or an `IAsyncEnumerable` or `IAsyncDisposable`.
  That the code after the call [can run one callback later](../limitations.md#code-after-an-extracted-await-can-run-one-callback-later) is a limitation.
- *It catches every exception, and throws it again at the `await`*, so `finally` clauses of the selection, and of what it calls, run before the exception filter of a `try` around it.
  Refuse a filter there.
- *It puts back the values that flow with the execution* when it returns: `AsyncLocal`, the current culture, `Activity.Current`, logging scopes.
  Refuse a change of one in the selection, or in code of the workspace that it can run, unless no code of the function runs after the selection.
  Any use that is not plainly a read is a change, and calls that the compiler makes count, such as `Dispose` of a `using`.
  When the workspace has such a change anywhere, also refuse a selection that runs code which can't be followed, such as a delegate.
  A library method that changes one is a [limitation](../limitations.md#values-that-flow-with-the-execution).

Also refuse a selection in an instance member of a struct, since an async method works on a copy of `this`.

## Preconditions (refuse otherwise)

- The selection is a complete expression, or complete statements in a single block.
- No non-local control flow leaves the selection: `return` (except in [A selection that returns](#a-selection-that-returns)), `break`, `continue`, `goto`, `yield`, labels.
- No `await` in the selection, except in C#; see [A selection that awaits](#a-selection-that-awaits).
- The type of the expression and every parameter can be written out explicitly (no anonymous types in C#, etc.).
- Wrapping does not change the type, conversion, or overload resolution of the expression (target typing: `null`, `default`, lambdas, `new()`, collection expressions, implicit conversions).
- Every operation in the selection is on the [allow-list](../correctness-and-refusal-principles.md#allow-lists) of those that mean the same inside a lambda.
- Evaluation order and evaluation count of every subexpression are unchanged.
- Every variable passed in is definitely assigned.
- While the selection runs, nothing else can write a variable that is passed as a copy, and no closure, reference or pointer reaches the variable instead of a copy that the selection writes.
- A mutable value type that is copied is not mutated without being returned.
- When the selection can leave by an exception, no write to a copied variable can be observed afterwards, such as by a handler.
- No variable that is a [constant](../behavior-change-hazards.md#h-9-constants) (a Java `final` local with a constant initializer, a C# `const` local) becomes a parameter, and the selection is not part of an expression the compiler folds or shares as one object (Python tuples and operators over literals, H-12).
- An outer variable used by a closure created in the selection (lambda, local function, anonymous class, nested `def`) is not written, inside or outside the selection, while the closure can still run: the closure would capture the copy.
- The new function's name counts as [caller information](../correctness-and-refusal-principles.md#caller-information), such as C++ `__func__`.

By language:

- C#: no `ref` locals, `ref struct` values, `stackalloc`, pointers or `fixed` across the boundary; no `base.` access; definite-assignment state is preserved.
- C++:
  - object lifetimes, temporary lifetime extension, copy elision, destructor timing, value category and `decltype` of the expression are unchanged;
  - a selection that could be part of a constant evaluation, in a `constexpr` function or lambda, still can be; refuse it before C++17, and when a compiler could find that the new lambda is not `constexpr`.
- Python: no zero-argument `super()`, `__class__`, `locals()`, `globals()` mutation, `nonlocal`/`global` targets, or walrus targets crossing the boundary.
- Java: no `super.` access, `yield` (in a switch expression), or qualified `Outer.this`; no local class declared in the selection and used after it; definite-assignment state is preserved.
- TypeScript:
  - the selected statements do not start with a string literal, which can be or become a directive such as `"use strict"` (with or without `return`);
  - no `arguments`, `new.target`, `super`, `var` or function declarations (hoisted) in the selection;
  - no `let`, `const` or `class` declared in the selection and used after it;
  - every expression in the selection keeps its type (contextual typing of lambdas and object literals, literal types of `const`);
  - no `const enum` or decorator metadata whose emitted code would change.
- Rust:
  - no `?`, `.await`, labeled `break` or `return` out of the selection;
  - not in a `const` context;
  - no temporary with an observable `Drop` (a `MutexGuard`, a type with a user `Drop`) whose lifetime would end at the closure's return instead of the enclosing statement;
  - no conditional move of a value with drop glue;
  - the borrow checker accepts the result.
- Go:
  - no `defer`, `recover()`, `goto`, labels, `fallthrough`, `break`, `continue` or `return` out of the selection;
  - not in a constant expression;
  - an untyped constant expression keeps its type (write the return type it had in context, and refuse non-constant shifts whose type came from context);
  - every type is nameable from the current package.

## Safety argument

*What changes:* the selected code runs inside a function that is created and called at the same point, as many times as before.

- Reading the arguments has no effect and cannot fail; the copies equal the variables while the selection runs, and each write that later code can read is assigned back.
- Operations, conversions and the use of the result are the same.
- A selection that returns: every path ended the function, and the call ends it at the same point, passing the value on without another conversion, copy or `await`.
  Its locals are destroyed before the enclosing function's, as before.
- `allOccurrences`: the shared function captures nothing, has no state, is only called, and is assigned before every call.

*Assumptions:* [not behavior](../limitations.md#not-part-of-behavior), [line numbers](../limitations.md#line-numbers-change), [threads](../limitations.md#threads), [when objects are freed](../limitations.md#when-the-runtime-frees-an-object).

## Edge cases that must be handled (tests required)

For any other selection:

- An expression, a single statement, and several statements with zero, one and several writes that later code reads.
- A variable written only on some paths, and one that an exception leaves half written inside a `try` (refused where a handler could read it).
- A variable declared in the selection and used after it.
- A closure made before the selection that shares a variable the selection writes, and a closure in the selection that captures a variable written later (refused).
- `this` and instance members; a struct that the selection mutates and `base.` or `super.` (refused).
- Target-typed expressions: `null`, `default`, a lambda, a collection expression, an untyped constant.
- A call whose overload depends on the type of the selection, and an argument that needs an implicit conversion.
- A constant that would become a parameter, and a selection inside a constant expression (refused).
- `break`, `continue`, `goto`, `yield` and `await` that leave the selection (refused), and ones wholly inside it.
- Java: a checked exception, types that need boxing, and a field initializer (refused).
- C++: a temporary whose lifetime a reference extends, and a local with a destructor.
- Python: `locals()`, zero-argument `super()`, and a walrus target that crosses the boundary (refused).

For [all occurrences](#all-occurrences):

- A variable that the expression reads is assigned between two matches.
- Matches in both branches of an `if`, after `and`, in a loop, and as the only match.
- A match in a nested function or a comprehension, one where a variable may be unassigned, and a name that is taken (refused).

For [a selection that returns](#a-selection-that-returns):

- The whole body, its last statements, and a single `return`.
- An `if` with a `return` in each branch, a guard clause before the last `return`, and a `return` in a selected loop, `try` and `finally`.
- A path that throws, one that never ends, and one that falls through, in a function without a value and in one with a value.
- A `return` in a nested function only, and a selection that only throws (both keep the form without `return`).
- Almost the tail: followed by a statement, or last in a nested block, loop, `try` or `with` (refused).
- `break`, `continue`, `yield` and `await` next to a `return` (refused).
- A closure made before the selection that reads a variable the selection writes, and runs after the function returned or in the returned expression (refused).
- Returned expressions whose own types differ from the declared return type.
- C# and Java: a `void` method, a constructor, a lambda passed to an overloaded method; C#: `async Task`, `async Task<T>`, a `ref` return, an `out` parameter.
- C++: `main` that falls through, a constructor and a destructor, a function-try-block, a returned move-only outer local, an earlier `return` with a type that prints its moves, a scope guard that reads a selected local, a throwing destructor, a recursive `auto` function, and `musttail`.
- TypeScript: an inferred type predicate, an inferred union, a constructor, an async function that returns a promise, and an async generator with and without a value, with `catch` and `finally` in the selection.
- Python: a generator, a coroutine, an async generator, and a generator expression that reads a variable the selection writes (refused).
- Python: a returned `def` or class: a decorator's wrapper, a recursive function, a class with private names, and one that uses a variable which a closure made before the selection, or the function around the enclosing one, assigns later (refused).
- Python: a variable that only code after a `return` or `raise` reads (refused).
