# Extract Object from Arguments

(Also called *Introduce Parameter Object*.)

Group some of a method's parameters into a new immutable type, replace them with one parameter of that type, and construct it at every call site from the same argument expressions, in the same order.

## Input

- A cursor on the declaration of the method, or on any reference to it.
- `parameters`: the names of the parameters to group, at least one.
- `typeName`: the name of the new type.
- `parameterName` (optional): the name of the new parameter; defaults to `typeName` in the language's local-variable style.

## Generated form

- The new type is declared next to the method's containing type, in the same namespace, package, or module (Java: a nested `record` when the containing type is a class; Go and Rust: in the same package or module).
- Its members keep the parameters' names, in the language's member style where it has one (C# `Price` for `price`; Go `Price`, exported, when a caller is in another package).
- The new parameter takes the position of the first grouped parameter.
- Named and keyword arguments stay so, in their written order: C# `Quote("a", qty: Q(), price: P())` becomes `Quote("a", new QuoteLine(Qty: Q(), Price: P()))`, and Python the same.

### C #

#### Before

```csharp
decimal Quote(string sku, decimal price, int qty = 1) => price * qty;
var q = Quote(Sku(), Price(), Qty());
```

#### After

```csharp
public record QuoteLine(decimal Price, int Qty = 1);
decimal Quote(string sku, QuoteLine line) => line.Price * line.Qty;
var q = Quote(Sku(), new QuoteLine(Price(), Qty()));
```

### Java

```java
record QuoteLine(BigDecimal price, int qty) {}
BigDecimal quote(String sku, QuoteLine line) { return line.price().multiply(BigDecimal.valueOf(line.qty())); }
var q = quote(sku(), new QuoteLine(price(), qty()));
```

### C++

```cpp
struct QuoteLine { double price; int qty = 1; };
double quote(const std::string& sku, QuoteLine line) { return line.price * line.qty; }
auto q = quote(sku(), QuoteLine{.price = price(), .qty = qty()});
```

### Python

```python
@dataclass(frozen=True)
class QuoteLine:
    price: Decimal
    qty: int = 1

def quote(sku, line):
    return line.price * line.qty

q = quote(sku(), QuoteLine(price(), qty()))
```

### TypeScript

The new type is an interface, and the parameter destructures it.

```typescript
interface QuoteLine { readonly price: number; readonly qty?: number }
function quote(sku: string, { price, qty = 1 }: QuoteLine): number { return price * qty; }
const q = quote(sku(), { price: price(), qty: qty() });
```

### Rust

A pattern parameter destructures the struct.

```rust
struct QuoteLine { price: f64, qty: u32 }
fn quote(sku: &str, QuoteLine { price, qty }: QuoteLine) -> f64 { price * qty as f64 }
let q = quote(&sku(), QuoteLine { price: price(), qty: qty() });
```

`mut` parameters become `mut` bindings in the pattern.
Reference parameters give the struct lifetime parameters (`struct QuoteLine<'a> { sku: &'a str }`).

### Go

The fields are copied into locals with the parameters' names.

```go
type QuoteLine struct {
 Price float64
 Qty   int
}

func Quote(sku string, line QuoteLine) float64 {
 price, qty := line.Price, line.Qty
 return price * float64(qty)
}

q := Quote(sku(), QuoteLine{Price: price(), Qty: qty()})
```

### The body

In TypeScript, Rust and Go the body is unchanged.
In C#, Java, C++ and Python, references to a grouped parameter become member accesses on the new parameter (`price` becomes `line.Price`), except that a parameter is copied into a local with its name at the start of the body when:

- the body assigns it, takes its address, or passes it by reference;
- it is a C# struct that the body can change in place: the body assigns a field or property of it, or calls a member on it that is not `readonly` (`line.Counter.Bump()` would change a lost copy).

## Algorithm (normative outline)

1. Resolve the method, and every method it must change with: all overrides, the members it implements, and the interface or base declarations.
   Refuse if any of them is outside the workspace, or if the hierarchy cannot change together (an implementation may refuse any method in a hierarchy).
1. Check the preconditions for each grouped parameter and each call site.
1. Record the bindings of every reference to the method, every name in its body, every call to any overload of its name, and every reference to `typeName` and `parameterName` in the scopes where they are introduced.
1. Declare the new type, and rewrite the signature (and those of the hierarchy) and the body.
1. Rewrite every call site, putting the grouped arguments, in their written order, into one construction expression at the position of the first grouped argument.
   Omitted optional arguments are omitted from the construction too.
1. [Verify](../correctness-and-refusal-principles.md#verification-after-transformation): calls to the method bind to the new signature, and no call to another overload changes.
1. Check that every argument expression is evaluated the same number of times, in the same order, and converted to the same type as before.

## Evaluation order

- Where the grouped arguments are contiguous at the call site (in written order), nothing is reordered in C#, Java, Python, TypeScript and Rust.
- Otherwise the arguments written between them move after the construction.
  Refuse unless those are [independent](../correctness-and-refusal-principles.md#evaluation-order) of the grouped arguments they now follow.
- C++: a braced initializer evaluates left to right, unlike function arguments.
  Refuse unless the grouped arguments are independent of each other and of the other arguments.
- Go: the same rule as C++ for arguments that are not calls.

## Preconditions (refuse otherwise)

- Every grouped parameter is an ordinary value parameter: not `ref`/`out`/`in` (C#), not `params`/varargs/rest/`*args`/`**kwargs`, not a C# `ref struct` or `scoped` parameter, not a caller-information parameter (`[CallerMemberName]`, `[CallerArgumentExpression]` and similar).
  It does not also declare a member (a TypeScript parameter property, a parameter of a record or primary constructor).
- Every default value can move to the new type with the same meaning:
  - C# and C++: constant defaults;
  - Python: immutable literals;
  - TypeScript: defaults that do not refer to other parameters or have side effects.
- No call site passes grouped arguments through unpacking (`*args`, `**kwargs`, spread) or relies on `arguments` (TypeScript).
- The method is not [used as a value](../correctness-and-refusal-principles.md#every-call-is-found); code that only inspects the signature is no reason to refuse.
- Each argument converts to the member's type exactly as it converted to the parameter's type.
  - C#: target-typed arguments (`null`, `default`, `new()`, lambdas, collection expressions) are fine; grouped parameters whose types depend on a generic method's inferred type arguments are refused.
  - C++: a narrowing conversion, ill-formed in aggregate initialization, is refused by the type check.
- C++: refuse grouped parameters of types with non-trivial destructors.
- Rust: refuse grouped parameters of types whose `Drop` has an observable effect.
- `typeName`, in its namespace, and `parameterName`, in the function, are [new names](../correctness-and-refusal-principles.md#new-names).
  The member names are distinct.
- The new signature does not collide with another overload.
- Every call site can name the new type without a new import that could run code (Python, TypeScript side-effect imports) or change other bindings; see [Move Static Member](move-static-member.md#imports).
  There is no option `allowImportChanges` here, so the refusal does not suggest it.

Warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Safety argument

*What changes:* at each call, some arguments go through a new object, and the body reads them from it, or from locals copied from it at its start.

- Each argument is still evaluated once, and only independent ones change order.
- Creating the object runs no code of its own: the new type has only the members that hold the values, and no static initialization.
- The object is new at each call, immutable, and not visible to other code, and its members have the parameters' types.
- Every call reaches the same method, and a hierarchy changes together or is refused.

*Assumptions:* [changed signatures and external callers](../limitations.md#changed-signatures-and-external-callers).

## Edge cases that must be handled (tests required)

- Each refusal and each form above.
- Non-contiguous grouped parameters with side-effecting arguments in between; tests record the trace.
- Optional parameters omitted at some call sites and given at others; TypeScript `undefined` passed explicitly (the default applies, as before).
- A body that calls a mutating method on a grouped struct parameter and then reads it (C#).
- A body that assigns a grouped parameter; a lambda in the body that captures one.
- An existing overload that a rewritten call, or another call, would now select.
- Arguments that need conversions: numeric widening, `null`, lambdas, C++ braced lists, narrowing.
- Generic parameter types; Rust references needing lifetime parameters.
- Recursive calls inside the body.
