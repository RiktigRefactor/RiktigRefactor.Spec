# Extract Method

(Fowler: *Extract Function*, also called *Extract Method*.)

Move a selected expression or sequence of statements into a new named function or method, and replace the selection with a call of it.

It is [Extract Non-capturing Lambda / IIFE](extract-iife.md) with a name and a new home: the selection, its preconditions and its data flow are the same, and every variable the selection uses from the enclosing function is passed in as a parameter, and every one it writes that later code reads is returned and assigned at the call.
Only the place of the function changes: it is declared next to the enclosing function instead of where the selection was.
The safety argument of Extract IIFE therefore carries over; this page lists only what the new place adds.

```python
# Before
def invoice(items, rate):
    subtotal = sum(i.price for i in items)
    tax = subtotal * rate
    return subtotal + tax

# After
def invoice(items, rate):
    subtotal = sum(i.price for i in items)
    tax = compute_tax(subtotal, rate)
    return subtotal + tax

def compute_tax(subtotal, rate):
    return subtotal * rate
```

## Input

- A range selection, as for [Extract IIFE](extract-iife.md#input): exactly one expression, or a contiguous sequence of whole statements in the same block.
- `newName`: the name of the new function, chosen by the caller.
- `allowCallerInfoChanges` (optional, default `false`; see [Caller information](../principles.md#caller-information)).

## Generated form

The parameters are the selection's inputs in the order the selection first reads them, each under the name of the variable it carries.
Writes are returned as in Extract IIFE: one value directly, several in the language's tuple, record or object form, and assigned at the call.
A variable declared in the selection and used after it is declared before the call and assigned from the result.

The function is declared immediately after the enclosing member or top-level function, with the same indentation, separated by one blank line.

### C #

A `private static` method of the type that contains the selection, or a `private` instance method when the selection uses `this` or instance members (then `this` is not passed).
Type parameters of the enclosing method (and of enclosing local functions) that the selection mentions become type parameters of the new method, with the same constraints, and the call names them explicitly.
Several writes are returned in a tuple, as in Extract IIFE; the tool does not use `ref` or `out` parameters, which would alias instead of copy.

```csharp
// Before
var total = /*[*/price * qty/*]*/;

// After
var total = Total(price, qty);
...
private static decimal Total(decimal price, int qty) => price * qty;
```

- In a `struct`, an instance method is refused when the selection writes `this` or a field (as in Extract IIFE), and when the enclosing member is `readonly` and the new one would not be.
- The selection is in a method, constructor, accessor, operator or local function of a class, struct or record; refuse in field initializers, constructor initializers (`: base(...)`), attribute arguments and top-level statements.

### C++

A free function with internal linkage (`static`) when the selection uses no members, declared immediately before the enclosing function definition.
When the selection uses `this` or members, a private non-virtual member function: declared in the class definition after the last private member, and defined immediately after the enclosing member function's definition.
Parameters are passed by `const&`, by value or by reference following the same rules as Extract IIFE's lambda parameters.

- The enclosing function is defined in a source file the workspace compiles once (a `.cpp` in `compile_commands.json`), or, for a member function defined in the class body or a header, the new member is also defined inline in the class body.
  A free function in a header is refused (internal linkage in a header would give each translation unit its own copy).
- Templates: template parameters the selection mentions become template parameters of the new function, deduced or named explicitly at the call; a member of a class template becomes a member of the template.
- `const` and `noexcept` of the new member follow the enclosing function's.

### Java

A `private static` method of the class, or a `private` instance method when the selection uses `this` or instance members.
Type parameters of the enclosing method that the selection mentions become the new method's own, with the same bounds.
The `throws` clause lists the checked exceptions the selection can throw.
Several writes are returned in a `private record NewNameResult` nested in the class, declared after the method.

```java
double total = total(price, qty);
...
private static double total(double price, int qty) { return price * qty; }
```

- Refuse in a field initializer, an initializer block, an explicit constructor call's arguments, an interface (a `private` interface method is allowed only where the language version allows it), an anonymous class, a lambda, and a local class whose captured variables the selection uses.

### Python

A module-level function, declared after the enclosing top-level `def` or `class`.
`self` (or whatever the method's first parameter is called) is passed like any other variable; the new function is never a method, so no subclass can override it and no attribute lookup on an instance finds it.

- Refuse when the selection is at module level or in a class body (no enclosing function).
- The new name becomes a global of the module, so in addition to the name checks below: refuse when another module in the workspace imports the module with `*` and the name does not start with `_`, and when the module defines `__all__` or `__getattr__`.
- Refuse private names (`__x`) used in a class body, since the new function would not mangle them.
- An `async def` is not generated; `await` is refused as in Extract IIFE.

### TypeScript

A function declaration at the top level of the module, after the enclosing top-level declaration.
When the selection uses `this`, or a `private`, `protected` or `#` member, it is instead a `static #newName` method of the innermost enclosing named class, with `this` passed as a first parameter named `self` whose type is the class (with its type parameters as the method's own), and the call is `ClassName.#newName(this, ...)`.
`self.#x` performs the same brand check as `this.#x`, and `ClassName` inside the class body always refers to the class.

```typescript
const total = computeTotal(price, qty);
...
function computeTotal(price: number, qty: number): number {
  return price * qty;
}
```

- Refuse in a file that is not a module (no `import` or `export`): a top-level function there is a global.
- Refuse in an anonymous class, a class expression, and where a local declaration shadows the class name.
- Types are written out as in Extract IIFE; type parameters of enclosing functions that the selection mentions become the new function's own.

### Rust

A free function (or an associated function in the enclosing `impl` block when the selection uses `self` or `Self`, taking `self` by the same kind of reference the enclosing method has), placed after the enclosing item.
Parameters follow Extract IIFE's rules for closures.
Generic parameters and `where` clauses the selection needs are copied.

### Go

A function declared after the enclosing top-level function.
A method receiver is an ordinary variable and is passed like any other.
Type parameters the selection mentions become the new function's own, with the same constraints.

## Preconditions (refuse otherwise)

- Every precondition of [Extract IIFE](extract-iife.md#preconditions-refuse-otherwise), except those that are about the lambda form only (for example, Java's local interface placement or C# delegate types), which this page replaces with the per-language rules above.
- The selection is inside a function body (see each language).
- Every type and type parameter the selection's inputs and result have can be named at the new function's place.
  A local type (a local class, record or type alias declared in the enclosing function) cannot be; refuse.
- Every name the selection uses that is not passed in (members, globals, imports, types) binds to the same declaration from the new place.
  This is what the re-binding check confirms.
- The selection does not need the enclosing function's context: refuse `yield`, `await`, `base`/`super`, `arguments`, `new.target`, Python's zero-argument `super()` and `__class__`, caller information that would change (unless `allowCallerInfoChanges`), and `checked`/`unchecked` contexts, `unsafe`, `#pragma` or `#nullable` state that differs at the new place (H-17).
- Attributes or decorators that apply to the enclosing function and change what its body does (`[MethodImpl]`, `@contextmanager`, `synchronized`, `[SkipLocalsInit]`, `@functools.cache`) are refused unless the tool can show the new function behaves the same without them (H-18).

### Name

- `newName` must be a valid identifier that is not a keyword.
- Adding the function must not change what any existing name refers to, or which overload any existing call chooses (H-1):
  refuse when any member, local, global or type with that name is visible at the new place or at the call, including inherited and outer-scope members, and, for methods, members of derived types (a new method can hide or be hidden by one).
  Overloading an existing method is refused.
- The new name must not take a role by convention (H-4): no `Main`, `Dispose`, `toString`, `finalize`, dunder names, `init`, test-framework prefixes, and the like that the language's runtime or common frameworks look up.
- The new method must not override or implement anything (H-3): it is private and, where the language has it, non-virtual.

## Safety argument

*What changes:* the selected code runs inside a new function, called where the selection was, once for each time the selection would have run.

1. *Same as Extract IIFE.*
   Inputs are copied in and writes copied out exactly as Extract IIFE does, so its arguments for order and count, values inside, values after, operations and use of the result hold unchanged.
1. *Same names.*
   Every name in the moved code binds to the same declaration at the new place, and no existing name binds to the new function; the re-binding check confirms both.
1. *Same context.*
   The new function has the same access, type parameters, arithmetic, `unsafe`, nullable and pragma context as the selection had, and none of the enclosing function's attributes or decorators changed what the moved code did.
1. *No new dispatch.*
   The new function is private and cannot be overridden, so the call always reaches it.

*Assumptions:* as for Extract IIFE; also the new function's name is [not behavior](../limitations.md), and no reflection enumerates the containing type's members (see [limitations.md](../limitations.md#reflection-and-dynamic-access)).

## Edge cases that must be handled (tests required)

- An expression, a single statement, and several statements with zero, one and several writes read later.
- A variable declared in the selection and used after it.
- A selection that uses `this` or instance members, and one in a static member.
- A selection in a generic method that mentions a type parameter.
- A name that collides with a local, a member, an inherited member, a global, and an overload.
- A selection inside a lambda or local function that uses its parameters.
- A selection whose context differs at the new place: `checked`, `unsafe`, a decorator, a `#pragma`.
- Every refusal case of Extract IIFE that is not about the lambda form, run through Extract Method too.

## Refusal reasons

Each language defines its own refusal codes (see [protocol.md](../protocol.md)); this spec lists none, except `internal-verification-failed`.
