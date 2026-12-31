# Convert Static Method to Instance Method

Turn a static method (or free function) into an instance method on the type of one of its parameters.
That parameter becomes the receiver (`this`, `self`), at every call site too.

This is the inverse of [Make Method Static](make-method-static.md), except for forms that the [preconditions](#preconditions-refuse-otherwise) refuse, such as a Python `@staticmethod` and a C# receiver passed by `ref` or `in`.
A static method on another type converts directly.
In Python, first use [Move Static Member](move-static-member.md) to move a function to the module of the class, or a `@staticmethod` out of its class.

## Input

- A cursor on the declaration of the method, or on any reference to it.
- `receiver`: the name of the parameter that becomes the receiver.

The parameter's type `T` must be a class, struct, record, or (Rust, Go) named type declared in the workspace.
In Python, `T` is the class that the tool [proves](#python-proving-the-receivers-class) every receiver argument is an instance of.

## Generated form

A call becomes `order.Total(3)` in C# and Go, and `order.total(3)` in the other languages.

### C #

#### Before

```csharp
public static class Pricing { public static decimal Total(Order order, int qty) => order.Price * qty; }
var t = Pricing.Total(order, 3);
```

#### After

```csharp
public partial class Order { public decimal Total(int qty) => Price * qty; }
var t = order.Total(3);
```

The method goes into `T`'s declaration (in a `partial` part only if `T` already is partial).
For a struct `T`, the method is `readonly`.

### Java

`public BigDecimal total(int qty)`, and `final` when `T` has subclasses.

### C++

A `const T&` parameter gives a `const` member function (`double total(int qty) const`), `T&` a non-`const` one.

### Python

#### Before

```python
def total(order, qty):
    return order.price * qty

class Order:
    def receipt(self):
        return total(self, 3)
```

#### After

```python
class Order:
    def receipt(self):
        return self.total(3)

    def total(order, qty):
        return order.price * qty
```

The function's text moves unchanged, re-indented, to the end of the class body, with the comment lines directly above it.
The receiver keeps the parameter's name.
A nested function in a method must first move to module level.

### TypeScript

`total(qty: number): number { return this.price * qty; }`

### Rust

A new inherent `impl` block goes next to the original function, in the same module, so access to module-private items is unchanged.

```rust
impl Order {
    fn total(&self, qty: u32) -> f64 { self.price * qty as f64 }
}
```

`x: T`, `x: &T`, `x: &mut T`, `x: Box<T>`, `x: Rc<T>`, `x: Arc<T>` and `x: Pin<&mut T>` become `self`, `&self`, `&mut self`, `self: Box<Self>`, and so on.

### Go

`func (o *Order) Total(qty int) float64`: the receiver keeps the parameter's name and type (`*Order` or `Order`).

## Algorithm (normative outline)

1. Resolve the method and the receiver parameter.
   Refuse if the method is not static.
1. Record the binding of every reference to the method, every name in its body, every reference to any member of `T`, its base types and its subtypes with the method's name, and every implicit binding that depends on `T`'s members (C# `foreach`, `await`, `using`, deconstruction and collection initializers; Python special methods; TypeScript and JavaScript protocol members; Go interface satisfaction).
1. Move the declaration into `T`, without the receiver parameter.
   Rewrite uses of the parameter to the receiver, and qualify names that resolved through the old container's scope (`Pricing.Rate`).
1. Rewrite every call site: `S.M(a, recv, b)` becomes `recv.M(a, b)`.
   Rewrite function references where the receiver is the first parameter and the language has an unbound form: Java `Pricing::total` becomes `Order::total`, Python `total` becomes `Order.total`, Go `Total` becomes `(*Order).Total`.
1. [Verify](../correctness-and-refusal-principles.md#verification-after-transformation) that no other call, override, or implicit binding changed.

## Python: proving the receiver's class

`recv.f(a)` must find the new method: `type(recv)` is `T` (not a subclass that overrides `f`), `recv` has no instance attribute `f`, and `T` has no attribute hook.
Refuse unless this is proven for every call site; type hints are not proof.
A sufficient proof:

- The receiver argument is the first parameter (`self`) of a method of `T`, never rebound or deleted, where that method is undecorated, is not `__new__`, `__init_subclass__` or `__class_getitem__` (which receive the class), and is not used as a value in the class body (as in `alias = staticmethod(method)`).
- `T` is closed: it is a module-level class bound once, with no bases (other than `object`), keywords, or decorators, no `__getattribute__`, and it is used only by calling it.
  An implementation may offer `allowOpenClass` to accept a class used in other ways, with a warning at each use.
- No code in the workspace can reach a class or a method's function from an instance, or change an instance's class or attributes by spelling: `type`, `__class__`, `__func__`, `__dict__`, `vars`, `eval`, `exec`, and `getattr` and its relatives with a name that is not a literal.

## Evaluation order

`recv.M(a, b)` evaluates `recv` first.
Refuse unless every argument evaluated before the receiver in the original call is [independent](../correctness-and-refusal-principles.md#evaluation-order) of the receiver expression, also when C# named or Python keyword arguments give that order.
C++: refuse unless the receiver expression is independent of every other argument.

## The null receiver

`S.M(null, f())` runs `f()` and the body, but the new call fails before one of them.
So, except in Go and Rust, every call site's receiver argument must be [provably non-null](make-method-static.md#evaluation-order-and-the-null-receiver).
(A Python receiver proven to be `self` of a method of `T` is never `None`.)

When a C# receiver may be null, the refusal suggests a C# extension method, which keeps the static call's null behavior.

## Dispatch and new members

- **Overriding or hiding.** Refuse if any type in `T`'s hierarchy declares a member with the method's name.
  Python: also for any assignment of that attribute on any object, and any string with the name, which `getattr` and `hasattr` could use.
- **Conventions.** Refuse a name that would give the method a [role](../correctness-and-refusal-principles.md#members-with-a-role).
- **Go method sets.** Adding a method can make `T` satisfy an interface.
  Refuse if any interface type in the program (workspace and dependencies, including the standard library and anonymous interfaces) has a method with the same name, or if `T` has a field or promoted member with that name.
- **Rust method resolution.** An inherent method takes priority over a trait method of the same name at the same auto-reference step; the re-binding check catches calls that would change.

## Preconditions (refuse otherwise)

- `T` is not an interface, a trait, a type parameter, a C# enum, or a type alias.
  Rust: `T` is defined in the same crate.
  Go: the function is in `T`'s package (use [Move Static Member](move-static-member.md) first), and `T` is not a pointer or interface type.
- The receiver parameter is not `ref`/`out`/`in` (C#), `params`/varargs/rest, optional or defaulted, keyword-only or `*args` (Python), or a pointer (C++, unless every call site's argument is provably non-null).
- No call site passes the receiver through argument unpacking (`*args`, spread).
- The body does not assign the receiver parameter, take its address, or pass it by reference.
- Struct receivers (C# struct, C++ class passed by value, Go value receiver of a type whose methods mutate it): the parameter was a copy, but `this` may alias the caller's variable.
  Refuse unless at every call site the argument is a temporary, or a local that nothing else can read or write during the call (not captured, not passed by reference, address not taken).
- C++: no by-value parameter whose copy constructor or destructor is not trivial, and no lambda in the body that captures the parameter by copy.
- The receiver argument's conversion to `T` is an identity or reference conversion (not user-defined, boxing, or numeric).
- The method's type parameters, if any, are used only as `T`'s type arguments in order (`static <E> E first(Box<E> b)` becomes `E first()` on `Box<E>`).
- Every call site can access the method on `T` with its current accessibility, and the body does not use anything the new location cannot access.
- No [reference that the tool cannot see statically](../correctness-and-refusal-principles.md#dynamic-access-by-name).
- Neither the old container nor `T` has [static initialization that can be observed](move-static-member.md#initialization).
- The method has no [lock](../correctness-and-refusal-principles.md#locks).
- Python:
  - The function is defined once, at module level, in the same module as `T`, and before `T`'s class statement, so no call can run before the function exists.
  - Every call passes the receiver as its first positional argument, with no `*` or `**` arguments, and binds to the parameters without a `TypeError`; an implementation may refuse a reference that is not a call.
  - Nothing in the definition behaves differently in a class body: decorators, annotations, type parameters and non-constant defaults, private names (`__x`), and zero-argument `super()` or `__class__`.
  - The new method's name is not bound in any class body, used as an attribute anywhere, or a string anywhere; it is not a dunder name.
- C#: no method groups or delegates over the method (`Func<Order, int, decimal> f = Pricing.Total;`).
- TypeScript: no references to the function as a value.

Warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Safety argument

*What changes:* the type that declares the method, and that each call passes one argument as the receiver.

- Every call reaches the new method: no other member in `T`'s hierarchy has its name, and in Python the [receiver's class](#python-proving-the-receivers-class) is proven.
- Only the receiver moves, to the front, past arguments that it is independent of, and it is never null where that would fail before the body.
- `this` is the object that the parameter referred to; where that was a copy, nothing else can read or write the caller's variable during the call.

*Assumptions:* the workspace is the whole program; [the container is visible](../limitations.md#moved-members-the-container-is-visible); [changed signatures](../limitations.md#changed-signatures-and-external-callers).

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- The receiver is the second parameter, with a side-effecting first argument.
- A null receiver with a side-effecting argument, in each language that checks for null; a body that never uses the parameter.
- Go: `String`, `Error`, and a name matching an interface used only in a type switch.
- JavaScript `then`, `toJSON`; Python `__len__`, `__eq__`.
- Python: `type(obj).method(other)`; a default that names a class attribute; a call with the wrong number of arguments.
- C# struct receiver where the body triggers a write to the caller's variable (through a closure or `ref`), with and without the struct being `readonly`.
- C++ by-value parameter with a copy constructor that logs.
- Rust: a trait method of the same name in scope; module-private items used in the body.
- Generic method over a generic `T`.
- Recursive calls in the body (`Total(order.Next, qty)` becomes `order.Next.Total(qty)`, under the same null rule).
