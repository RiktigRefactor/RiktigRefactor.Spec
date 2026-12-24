# Extract Method

(Fowler: *Extract Function*, also called *Extract Method*.)

Move a selected expression or sequence of statements into a new named function or method, and replace the selection with a call of it.

It is [Extract Non-capturing Lambda / IIFE](extract-iife.md) with a name and a new home: the selection, its preconditions and its data flow are the same.
Every variable the selection uses from the enclosing function is passed in as a parameter, and every one it writes that later code reads is returned and assigned at the call.
Only the place of the function changes: it is declared next to the enclosing function instead of where the selection was.
The safety argument of Extract IIFE therefore carries over; this page lists only what the name and the new place add.

```python
# Before
def invoice(items, rate):
    subtotal = sum(i.price for i in items)
    tax = subtotal * rate
    return subtotal + tax

# After
def compute_tax(subtotal, rate):
    return subtotal * rate

def invoice(items, rate):
    subtotal = sum(i.price for i in items)
    tax = compute_tax(subtotal, rate)
    return subtotal + tax
```

## Input

- A range selection, as for [Extract IIFE](extract-iife.md#input): exactly one expression, or a contiguous sequence of whole statements in the same block.
- `newName`: the name of the new function, chosen by the caller.
  It is required: every name check below depends on it, and a name the tool made up would have to be renamed afterwards.
- `allowCallerInfoChanges` (optional, default `false`; see [Caller information](../correctness-and-refusal-principles.md#caller-information)).

## Generated form

The parameters are the selection's inputs in the order the selection first uses them, each under the name of the variable it carries.
A local that has no value before the selection and that the selection assigns is not an input; where the language cannot declare it inside the new function and still assign it at the call, refuse.
Writes are returned as in Extract IIFE: one value directly, several in the language's tuple, record or object form, and assigned at the call.
A variable declared in the selection and used after it is handled as that language's Extract IIFE handles it.
[A selection that returns](extract-iife.md#a-selection-that-returns) is accepted, called and refused as in Extract IIFE: the call is `return newName(...)`, or a bare call where that page says so, and the new function has the enclosing function's return type.
That return type is part of what the selection mentions, below: its type parameters become the new function's own, and the selection is refused when the type cannot be named at the new place.
Parameter and return types are written out; the new function has no default values, attributes, decorators or annotations beyond them, so declaring it evaluates nothing.

The function is declared immediately after the enclosing member or top-level function, with the same indentation, separated by one blank line.
Python and C++ declare it immediately before instead, because there a function must be defined before the code that uses it runs or compiles.

The moved code is the selected text, unchanged except for indentation and where a language section says otherwise (TypeScript `this`).

### C #

A `private static` method of the type that contains the selection, or a `private` instance method when the selection uses `this`, `base` or instance members (then `this` is not passed).
An instance method runs on the same `this`, so, unlike Extract IIFE, nothing is copied and `base.` means the same; neither is refused for that.
Type parameters of the enclosing method (and of enclosing local functions) that the selection mentions become type parameters of the new method, with the same constraints, and the call names them explicitly.
Type parameters of the type are in scope as they are.
Several writes are returned in a tuple, as in Extract IIFE.
The tool does not use `ref` or `out` parameters: they write the caller's variables while the selection runs, which is not the copy-in, copy-out that Extract IIFE's argument is about.
The method is `unsafe` when the selection is in an unsafe context that a member or a statement gave it.

```csharp
// Before
var total = /*[*/price * qty/*]*/;

// After
var total = Total(price, qty);
...
private static decimal Total(decimal price, int qty) => price * qty;
```

- The selection is in the body of a method, constructor, accessor, operator or local function of a class, struct or record, or in a lambda in one.
  Refuse everywhere else: field and property initializers, constructor initializers (`: base(...)`), attribute arguments, default parameter values, top-level statements, interfaces and extension blocks.
- In a struct, a selection in an instance member always becomes an instance method, also when it does not use `this`.
  Calling a static method is a point where the struct's static constructor must run, and ECMA-335 does not promise that an instance member of a `default` value has run it (CoreCLR does run it), so an instance method keeps the points where it can run the same.
  The new method is `readonly` exactly when the enclosing member is (by its own modifier, its accessor's, or the struct's), so that `this` is copied in the same places as before.
  Refuse an instance method in a struct constructor, where `this` is not yet assigned.
- In a class with an explicit static constructor, a selection in an instance member, or in a lambda or local function in one, becomes an instance method too, or is refused.
  Without `beforefieldinit`, calling a static method is a point where the static constructor runs, and another thread that is running it could make the call wait or deadlock.
- Refuse a selection that assigns a `readonly` field or an `init`-only or getter-only property, which only a constructor or `init` accessor may do.
- Refuse when the selection is inside a `checked` or `unchecked` block or expression that is not part of it, and when the enclosing member, type or module has `[SkipLocalsInit]`.
- A private method is not visible in derived types, so they need no check, except types nested in the containing type, which the name check covers.

### C++

A free function with internal linkage (`static`) in the namespace of the enclosing function, when the enclosing function is a free function, or a member function whose selection names no member or nested type of its class.
Otherwise a private member function: non-static when the selection uses `this` or non-static members, else `static`.
A member function is declared in a `private:` section of the class definition (a new one at the end of the class when it has none).
The definition goes immediately before the enclosing function's definition; for a member function defined in the class body, the new member is defined in the class body too, immediately before it.
Parameters are passed by value or by reference following the same rules as Extract IIFE's lambda parameters.

- The enclosing function is defined in a source file that `compile_commands.json` compiles, or is a member function defined in a header of the workspace, where the new member is implicitly or explicitly `inline` like the enclosing one.
  A free function in a header is refused: with internal linkage, an inline function that calls it breaks the one-definition rule, and with external linkage the name could collide with one in a translation unit the check cannot pair it with.
- Every translation unit of the workspace that includes an edited header is re-parsed and checked.
- The selection is in the function's body: refuse member initializer lists, default arguments and default member initializers.
- A non-static member has the cv-qualifiers of the enclosing function, so `this` has the same type; it has no ref-qualifier.
- The new function is never `noexcept`: an exception leaving a `noexcept` function ends the program at once, where before a handler in the enclosing function could catch it.
- The new function is `constexpr` when the enclosing function is `constexpr` or a lambda, and `consteval` when it is `consteval`; otherwise a constant initialization could silently become a dynamic one.
  It is left out only when every path through the selection reaches something that is never evaluated at compile time, such as a `throw` or a call of a function that is not `constexpr`; when only some paths do, the enclosing function can still be a constant on the others.
  Refuse when the selection could be part of a constant evaluation and a compiler could reject the new function as `constexpr`.
- Templates: template parameters of the enclosing function that the selection mentions become template parameters of the new function, named explicitly at the call; a member of a class template is a member of the template, defined with the same template header.
- The return type is written out, or deduced as Extract IIFE's lambda deduces it; the definition comes before the call, so a deduced type is known there.
  For a selection that returns it is always written out.
- Refuse when the selection needs access the new function does not have: the enclosing function is a `friend` of a class whose non-public members the selection uses.

### Java

A `private static` method of the innermost class that contains the selection, or a `private` instance method when the selection uses `this`, `super.` or instance members.
An instance method runs on the same `this` in the same class, so `super.` means the same and is not refused.
Type parameters of the enclosing method that the selection mentions become the new method's own, with the same bounds; so do type parameters of the class when the method is static, which cannot see them.
The call then names the type arguments explicitly (`Order.<T>total(...)`).
The `throws` clause lists the checked exceptions the selection can throw.
Parameters have the names of the locals they carry (no `Arg` suffix, which only a lambda needs).
Several writes are returned in a `private record NewNameResult` nested in the class, declared after the method, with the type variables it mentions as its own; its name passes the same name checks as `newName`.

```java
double total = total(price, qty);
...
private static double total(double price, int qty) { return price * qty; }
```

- The selection is in the body of a method or constructor of a top-level or member class, enum or record, or in a lambda in one.
  Refuse everywhere else: field initializers, initializer blocks, an explicit constructor call's arguments and the statements before it, interfaces, annotations, anonymous classes (enum constant bodies included) and local classes.
- A selection that declares an anonymous or local class, or creates an instance of an inner class (`new Inner()`), in an instance context becomes an instance method, so the class keeps its enclosing instance (serialization and reflection can see it).
- Refuse a selection that assigns a `final` field.
- A `private static` method of a class that is still being initialized makes a thread other than the initializing one wait, as any static member access does; a new one adds such a point only where the enclosing code is an instance member reached while another thread initializes the class, which the tool assumes does not happen (H-14).
- Refuse when a subclass in the workspace declares or inherits a member with the new name: private methods are not inherited, but the JVM resolves a method in superclasses before interfaces, so a subclass's call of an interface's default method of that name would reach the new private method and fail with `IllegalAccessError`.
  A subclass outside the workspace is a [limitation](../limitations.md#changed-signatures-and-external-callers).

### Python

A module-level function, declared immediately before the module-level statement that contains the selection.
A decorator or a class body can call the enclosing function while that statement still runs, so a function declared after it might not exist yet.
`self` (or whatever the method's first parameter is called) is passed like any other variable, and so is a variable of an enclosing function that a nested function's selection reads, under Extract IIFE's rules for it.
The new function is never a method, so no subclass can override it and no attribute lookup on an instance finds it.
It has the same module globals as the enclosing function, so globals and builtins in the moved code are looked up as before.

- Refuse when the selection is at module level or in a class body (no enclosing function).
- The new name becomes a global of the module, looked up by name at each call.
  In addition to the name checks below, refuse when:
  - the name is a builtin, or anything in the module or in a function nested around the call binds it or declares it `global` or `nonlocal`;
  - the module has a `from m import *`, unless `m` is in the workspace and provably does not provide the name;
  - another module in the workspace imports the module with `*`, unless the name starts with `_` or the module's `__all__` is a literal list that does not hold it;
  - any code in the workspace reads the name as an attribute of the module or imports it from the module (it may now be served by a module `__getattr__` or fail), or the module is a package and the name is one of its submodules.
- Refuse a `__x` name (two leading underscores, not a dunder) in a selection inside a class, and as `newName` there: the class body mangles it and the module level does not.
- Refuse a selection whose first statement is a string literal expression: it would become the new function's docstring.
- Refuse a `newName` of the form `_C__x`, which code in a class `C` reaches by writing `__x`.
- An `async def` is not generated; `await` is refused as in Extract IIFE.
- Decorators of the enclosing function and class are not refused.
  A decorator gets the function object; the body still runs inside every call of it, and only a decorator that reads the function's code or source can see the change ([reflection](../limitations.md#reflection-and-dynamic-access)).

### TypeScript

A function declaration at the top level of the module, after the enclosing top-level statement.
Function declarations are hoisted, so it exists before any code of the module runs.
`this` used in the selection is passed as a first parameter named `self`, and each `this` of the selection that means the enclosing function's `this` (not one inside a nested non-arrow function or class) is rewritten to `self`.

When the selection is in a member of a class declaration and uses `this`, or a `private`, `protected` or `#` member, the new function is instead a `static #newName` method of the innermost enclosing class, declared after the enclosing member, and the call is `ClassName.#newName(this, ...)`.
`self` has the type `this` had: the class with its type parameters, which become the method's own with the same constraints, or `typeof ClassName` in a static member.

```typescript
const total = computeTotal(price, qty);
...
function computeTotal(price: number, qty: number): number {
  return price * qty;
}
```

Why a static `#` method and not an instance one:

- `ClassName.#newName` checks the brand of the class itself, which always passes; `this.#newName()` would check the brand of `this`, and throw where the enclosing method was called on another object and the selection used no `#` member.
- `self` is the same object as `this`, so `self.#x` makes the same brand check `this.#x` made, and `private` and `protected` members are accessible in a static method of the same class.
- A `#` name is invisible outside the class body, to subclasses and to reflection, so it takes no role by convention and can only collide with a `#` name of the class or of a class around it.
- Inside the class body, `ClassName` is a binding that cannot be assigned, and static methods exist before any static initializer runs.

Refuse:

- the function form in a file that TypeScript treats as a script: a top-level function there is a global, shared with files the name check cannot pair it with;
- the class form in a class expression or an anonymous class, in a class with a class decorator (the decorator can replace what `ClassName` means, and the new class does not have the brand), where a declaration between the class and the call shadows the class name, and where the compiler options do not allow `#` names;
- a selection whose expressions do not all keep their types when `this` becomes `self` (the polymorphic `this` type, `this` type guards);
- a selection that uses a name `self` for anything else;
- a file that calls `eval` directly.

Types are written out as in Extract IIFE; type parameters of enclosing functions and classes that the selection mentions become the new function's own, with the same constraints, and the call names the type arguments explicitly.

### Rust

A free function in the module of the enclosing item, placed after that item.
When the selection uses `self`, `Self` or generic parameters of an inherent `impl` block, it is instead a private associated function of that block, called as `Self::new_name(...)`.
`self` is passed as a parameter named `this`, as in Extract IIFE, so the function has no receiver and method-call syntax never chooses it.
Parameters follow Extract IIFE's rules for closures.
Generic parameters and `where` clauses the selection needs are copied.
The function is `unsafe` when the selection uses the unsafe context of an enclosing `unsafe fn`.

- Refuse a selection that uses `self` or `Self` in a trait definition or a trait `impl`, which cannot hold another item.
- Extract IIFE's refusal of `const` contexts stands.

### Go

A package-level function declared after the enclosing top-level function.
A method receiver is an ordinary variable and is passed like any other.
The new function is never a method: a new method could make the type satisfy an interface it did not.
Type parameters the selection mentions, of the enclosing function or of the receiver's type, become the new function's own, with the same constraints.

- The name is checked in every file of the package, test files and files of other build constraints included.
- Refuse an exported name when a package in the workspace dot-imports the package.

## Preconditions (refuse otherwise)

- Every precondition of [Extract IIFE](extract-iife.md#preconditions-refuse-otherwise), with only the differences the language sections above name.
- The selection is inside a function body, in one of the places its language section lists.
- Every type the new function's signature mentions can be named at the new place.
  A local type (a local class, record or type alias declared in the enclosing function) cannot be; refuse.
- Every name the selection uses that is not passed in (members, globals, imports, types) binds to the same declaration from the new place, with the same access.
  A local function, a label, or a local type of the enclosing function does not; refuse.
- The selection does not need the enclosing function's context: refuse `yield`, `await`, `arguments`, `new.target`, TypeScript `super`, Python's zero-argument `super()` and `__class__`, and caller information that would change (unless `allowCallerInfoChanges`).
- Compiler state set by directives (`#pragma`, `#nullable`, `#line`) is the same at the new place as at the selection (H-17).
- When the new function has fewer type or template parameters than the code around the selection, the selection holds nothing that exists once per instantiation: a C++ `static` or `thread_local` local, or a C# lambda or method group whose delegate the compiler caches.
  Otherwise the new function takes all of those parameters.
- Attributes, decorators and modifiers of the enclosing function that only act around its body (`synchronized`, `[MethodImpl(MethodImplOptions.Synchronized)]`, `@functools.cache`) need no check: the moved code still runs inside the enclosing function's call.
  Those that change how the body itself is compiled or run are refused (H-18): each language keeps the list it accepts, and refuses an attribute or modifier it does not know.

### Name

- `newName` must be a valid identifier that is not a keyword.
- Adding the function must not change what any existing name refers to, or which overload any existing call chooses, and the new call must reach the new function (H-1).
  Refuse when the name is declared, or used as a simple name or a member name, anywhere the new function is visible: the containing type with all its parts and nested types for a private method, the module or translation unit for a function, the package for Go.
  Refuse when the name is declared in a scope that is visible from there or from the call: base types, enclosing types and namespaces, imports, globals, and locals around the call.
  Overloading an existing method is therefore refused.
- The check reads code the configuration leaves out as text (H-19): refuse when the name appears as a token in a conditionally excluded region of the scope it searches.
- C++: a member name is also found from derived classes, before access is checked, and a name at class scope turns off argument-dependent lookup.
  Refuse a new member when the name is declared or used in a derived class or in any member of the class.
- The new name must not take a role by convention (H-4): no `Main`, `Dispose`, `GetEnumerator`, `toString`, `finalize`, `readObject`, dunder names, `init`, test-framework prefixes, and the like that the language's runtime or common frameworks look up.
  Each language keeps the list.
- The new function must not override or implement anything (H-3): it is private, non-virtual, and its name is in no base type.
  In C++ a member with a base's virtual function's name and signature would override it, private or not.

## Safety argument

*What changes:* the selected code runs inside a new function, called where the selection was, once for each time the selection would have run.

1. *Same as Extract IIFE.*
   Inputs are copied in and writes copied out exactly as Extract IIFE does, so its arguments for order and count, values inside, values after, operations, use of the result and the end of the function hold unchanged.
   Where the new function is an instance method, `this` is the same object or the same variable, not a copy.
1. *It exists when it is called.*
   The function is declared where the language has made it before the enclosing function can run, and declaring it runs no code: it has no defaults, decorators or initializers, and calling it initializes no type that the enclosing function had not.
1. *Same names.*
   Every name in the moved code binds to the same declaration at the new place, the call binds to the new function, and no existing name binds to it; the re-binding check confirms all three.
1. *Same context.*
   The new function has the same access, type parameters, arithmetic, `unsafe` and directive context as the selection had, and nothing declared on the enclosing function changed what the moved code did.
1. *No new dispatch.*
   The new function is private and cannot be overridden, replaced or chosen by another call, so the call always reaches it and nothing else does.
1. *Failure.*
   An exception leaves the new function to the same handlers as before, because the function adds none and promises none (no `noexcept`).

*Assumptions:* as for Extract IIFE; also the new function's name is [not behavior](../limitations.md), and no reflection enumerates the containing type's or module's members or reads a function's code (see [limitations.md](../limitations.md#reflection-and-dynamic-access)).

## Edge cases that must be handled (tests required)

- An expression, a single statement, and several statements with zero, one and several writes read later.
- A variable declared in the selection and used after it.
- A selection that uses `this` or instance members, and one in a static member.
- A struct: a selection that writes a field, one in a `readonly` member, and one that uses no member in a struct with a static constructor.
- A selection in a generic method that mentions a type parameter, and one in a generic class.
- A name that collides with a local, a member, an inherited member, a global, an overload, a name used in a nested type, and a name in conditionally excluded code.
- A selection inside a lambda or local function that uses its parameters.
- A selection whose context differs at the new place: `checked`, `unsafe`, a `#pragma`.
- An enclosing function that runs while its definition is still being evaluated (Python: a decorator that calls it).
- Python: a star import in either direction, `__all__`, a mangled name, a method's `self`, and a nested function reading a variable of its enclosing function.
- TypeScript: a method called with another `this`, a `#` member, a generic class, a decorated class, a script file, and a selection that returns `this`.
- C++: a `noexcept` enclosing function with a handler around the selection, a `constexpr` one used in a constant initializer, a `const` member, a member defined in a header, and a base class that declares the name.
- A selection that returns, where only the return type mentions a type parameter or a local type.
- Every edge case of [Extract IIFE](extract-iife.md#edge-cases-that-must-be-handled-tests-required), and every refusal case of it that this page does not lift, run through Extract Method too.

## Refusal reasons

Each language defines its own refusal codes (see [request-and-result-protocol.md](../request-and-result-protocol.md)); this spec lists none, except `internal-verification-failed`.
