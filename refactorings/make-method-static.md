# Make Method Static

Turn an instance method into a static method on the same type, and update every call site across the whole workspace.
The receiver (`this`, `self`) becomes an explicit parameter, or the members that the method uses become parameters.

Follow it with [Move Static Member](move-static-member.md) to move the method to another type.
The inverse, [Convert Static Method to Instance Method](convert-to-instance-method.md), does not accept every form that this refactoring gives.

## Input

- A cursor on the declaration of the method, or on any reference to it.
- `pass` (optional): `"receiver"` (default) passes the receiver as the first parameter; `"members"` passes each instance member the method uses as [its own parameter](#passing-members).
- `receiverName` (optional): the name of the new receiver parameter.
  The default is the type's name in the language's local-variable style (`order` for `Order`, `line_item` for Python `LineItem`), except `self` in C++, `this` in Rust, and the existing receiver name in Go.

## Generated form

### C #

#### Before

```csharp
public decimal Total(int qty) => price * qty;
var t = order.Total(3);
```

#### After

```csharp
public static decimal Total(Order order, int qty) => order.price * qty;
var t = Order.Total(order, 3);
```

A struct receiver becomes `ref Order order` (call sites `Order.Total(ref o, 3)`), or `in Order order` when the method is `readonly` or the struct is a `readonly struct`.

### Other languages

| Language | Declaration | Call |
| --- | --- | --- |
| Java | `public static BigDecimal total(Order order, int qty)` | `Order.total(order, 3)` |
| C++ | `static double total(const Order& self, int qty)`, still a member | `Order::total(order, 3)`, and `Order::total(*p, 3)` for `p->total(3)` |
| Python | `@staticmethod` above `def total(order, qty):` | `Order.total(order, 3)` |
| TypeScript | `static total(order: Order, qty: number): number` | `Order.total(order, 3)` |
| Rust | `fn total(this: &Order, qty: u32) -> f64`, an associated function | `Order::total(&order, 3)` |
| Go | `func Total(o *Order, qty int) float64`, a package-level function | `Total(order, 3)` |

- C++: a `const` member function takes `const Order&`; a non-`const` one takes `Order&`.
- Rust: `self`, `&self`, `&mut self`, `self: Box<Self>` and similar become `this: Order`, `this: &Order`, `this: &mut Order`, `this: Box<Order>`.
  Call sites write the implicit auto-reference and auto-dereference explicitly, e.g. `Order::total(&*boxed, 3)`.
- Go: a method expression (`(*Order).Total`) becomes `Total`.

### Passing members

With `pass: "members"`, call sites read the members:

```csharp
public static decimal Total(decimal price, int qty) => price * qty;
var t = Order.Total(order.price, 3);
```

Refuse unless:

- no member that the body uses can change during the call: C# `readonly` fields, Java `final` fields, C++ `const` data members, TypeScript `readonly` properties assigned only in the constructor, Rust fields of a `&self` receiver without interior mutability.
  Python and Go have no such members, so they support only `pass: "receiver"`;
- the body uses the receiver for nothing else (no calls to other instance methods, no `this` as a value).

## Algorithm (normative outline)

1. Resolve the method.
   Refuse if it is not an instance method declared in the workspace.
1. Record the binding of every reference to the method (calls, method groups, method references, delegate creation, `super`/`base` calls), every name in its body, and every reference to any member with the method's name on the type, its base types, and its subtypes.
1. Rewrite the declaration, and every use of the receiver in the body, explicit (`this.x`, `this`) and implicit (`x`, `f()`), including inside nested lambdas and local functions.
1. Rewrite every call site: `recv.M(args)` becomes `Type.M(recv, args)`, and `M(args)` inside the type becomes `Type.M(this, args)`.
1. [Verify](../correctness-and-refusal-principles.md#verification-after-transformation) the bindings, and that no other call changes overload.

## Evaluation order and the null receiver

The receiver is evaluated before the arguments in both forms, except in C++, where the arguments of `Type::M(recv, a, b)` are indeterminately sequenced: refuse unless `recv` is [independent](../correctness-and-refusal-principles.md#evaluation-order) of every argument.

A null receiver fails at a different point:

- C# and Java check for `null` after evaluating the arguments and before the body.
- Python and TypeScript fail when they look up `M`, before evaluating any argument.
- C++: undefined behavior both before and after; `p->M()` becomes `Type::M(*p)`.
- Go: a pointer receiver may be `nil`, in both forms.
  A value-receiver method called through a pointer dereferences it at the call: refuse unless the pointer is provably non-nil.
- Rust references are never null.

So, in C#, Java, Python and TypeScript, every call site's receiver must be **provably non-null**: `this`/`self` (with the exceptions below), an object creation, a literal, a value of a non-nullable value type (struct), or a variable that flow analysis proves non-null at the call.
Nullable-reference annotations (C#), `@NonNull` (Java), type hints (Python) and `strictNullChecks` (TypeScript) are not proof, and [`trustTypeHints`](../correctness-and-refusal-principles.md#trusted-type-hints) is only for Rename.

`this` and `self` can be something else where a method is called without an instance:

- TypeScript (`const d = order.describe; d()`): `this` counts as proven only in a constructor or a field initializer, or in a method or accessor whose every reference in the workspace is a plain call or access on an object (`order.describe()`), not a value, `call`, `apply` or `bind`.
  An arrow function has the `this` of the code around it.
- Python (`Order.describe(None)`): `self` counts as proven only when the method is called through an instance everywhere, and the parameter is not assigned.

## Preconditions (refuse otherwise)

- The method has no [role](../correctness-and-refusal-principles.md#members-with-a-role) and no [lock](../correctness-and-refusal-principles.md#locks).
- No reference keeps the receiver bound: C# method groups and delegate creation (`Func<int> f = order.Total;`), Java `order::total`, Python and TypeScript methods used as values (`f = order.total`), Go method values (`order.Total`).
  Java unbound references (`Order::total`) and Go method expressions are rewritten.
- The body does not use `base`/`super`, Python zero-argument `super()` or `__class__`, or TypeScript `this` as a type (`this` return types).
- C#: the type is not a struct with a static constructor, which a static call runs, and a call on a `default` value may not have.
- C#: a struct receiver passed as `ref` is a mutable variable at every call site, not a `readonly` field, an `in` parameter, or a temporary, where the original call used a copy.
- Java: the body does not create inner-class instances that need the enclosing instance (`new Inner()`), and does not use `Outer.this` except for the receiver itself.
- C++: no pointer to the member function (`&Order::total`); no `volatile` or ref-qualified (`&&`) member function; no call site whose receiver is a prvalue when the method is non-`const`.
- Python: the method has no decorators, and every reference to the attribute name in the workspace is resolved as for [Rename](rename.md) (no access through receivers of unknown type, `getattr`, or string literals).
- TypeScript: no access to the method through `any`, bracket access with a computed key, `Order.prototype`, or an interface or object type the class is assigned to.
- Go: no interface type in the program (workspace and dependencies, including the standard library and anonymous interfaces in type assertions) has a method with the same name, since the type's method set changes.
- Go: a promoted call through an embedding struct has a unique path (`outer.Total()` becomes `Total(&outer.Order)`).
- The new signature does not clash with another overload, and Go's new function name is not already declared in the package.

Warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Safety argument

*What changes:* each call passes the receiver, or the members that the method uses, as arguments.

- The method took no part in dispatch, so each call already ran this one body.
- The receiver is still evaluated first, and is never null where that fails before the body.
- The parameter is the same reference or variable, or a copy where the method worked on a copy (a Go value receiver); passed members cannot change during the call.
- The receiver exists, so its class has already started its static initialization.

*Assumptions:* the workspace is the whole program; [changed signatures](../limitations.md#changed-signatures-and-external-callers); nothing inspects [whether the method is static](../limitations.md#reflection-and-dynamic-access).

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- `this` passed as an argument; receiver uses inside anonymous classes.
- A null receiver with an argument that has a side effect (C#, Java, Python, TypeScript); tests record the trace.
- C++ receiver and argument that both have side effects.
- Struct receivers: a mutating method on a local (C#); value and pointer receivers (Go).
- A new static overload that a call to a different overload would now select.
- Calls from subclasses, through `base.M()`, and through interfaces or supertypes (refused when dispatch is involved).
- Generic methods and methods of generic types (type arguments now inferred from the receiver argument).
- `pass: "members"` with a member assigned in the constructor before a call from the constructor.
- Go: a type that stops satisfying an interface used in a type switch.
- Python and TypeScript: a subclass defining the same name.
