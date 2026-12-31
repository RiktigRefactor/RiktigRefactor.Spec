# Extract Variable

(Fowler: *Extract Variable*, also called *Introduce Explaining Variable*.)

Assign a selected expression to a new local variable, in a statement immediately before the one that contains it, and replace the selection with the variable.

## Before

```python
def total_cost(price, qty, shipping):
    return price * qty + shipping
```

## After

```python
def total_cost(price, qty, shipping):
    subtotal = price * qty
    return subtotal + shipping
```

## Input

- A range selection covering exactly one expression.
- `newName`: the name of the new variable.
- `additionalOccurrences` (optional): [locations](../request-and-result-protocol.md#several-locations), each covering exactly one expression, to replace too (see [Additional occurrences](#additional-occurrences)).
- `allOccurrences` (optional, default `false`): replace every match in the function, or refuse (see [All occurrences](#all-occurrences)).
- `allowFewerEvaluations` (optional, default `false`): replace more occurrences even where one evaluation may not give what an evaluation at each would, such as a call or an operator.
  The result can behave differently, and the tool warns.
- `allowAttributeReads` (optional, default `false`): the user vouches for [attribute reads](#attribute-reads-that-the-user-vouches-for), with the warning `attribute-reads-assumed`.
- `allowRepeatedTruthTests` (optional, default `false`; Python only): name a condition although [an operand is then tested for truth twice](#naming-a-condition-in-python), with the warning `truth-tested-again`.

### Additional occurrences

Without `allOccurrences`, only the selection and the given occurrences are replaced.
Each additional occurrence must:

- be written the same as the selection;
- be where the new variable is certainly assigned and means the same: in the selection's statement or a later one in its block, and not in a nested function;
- see the same value and object as evaluating it there would give.
  Unless `allowFewerEvaluations`, refuse unless the tool can prove this, as it can for:
  - a literal of an immutable type;
  - a read of a variable that nothing assigns from the statement on until the last occurrence;
  - a function that is called at once at each occurrence, and captures nothing, or only variables that it shares with every other evaluation.

With `allowFewerEvaluations`, a change of an object in between is accepted, but still refuse where the tool sees that a variable the expression reads is assigned from the statement on.

## All occurrences

The scope of [`allOccurrences`](../request-and-result-protocol.md#all-occurrences) is the body of the function that holds the selection, or of the module where a language accepts a selection there.
The result is that of selecting the first match and giving every other one in `additionalOccurrences`, under the same rules.
In a statement with several matches, the first is one that [Evaluation order and count](#evaluation-order-and-count) accepts.

Refuse, naming each match that can't be replaced:

- one outside the block of the first match, such as in the other branch of an `if`;
- one in a nested function, lambda, comprehension or class, unless the tool proves that the variable gives the same there;
- one where a variable can't stand, such as in a pattern or as the target of `total += 1`, or where the source text can be observed.

Refuse, naming each place, when the value may change in the middle: by code that can run after the variable is assigned and before the last match, since it is written between the two, in a loop that holds a match, or in a function that may run there.
What runs only after the last match, such as a call around it, is not in the middle.
A change is:

- an assignment, deletion or other binding of a variable that the expression reads;
- for an expression that reads objects, any code not known to leave alone what it reads.
  Known harmless are only:
  - assignments to local variables;
  - operations and a few built-in functions on values of immutable built-in types;
  - changes of an object that the function made itself and that nothing else has got.

  Any other call counts as a change, also of a function that seems to only read: `print` can run code of the program to get an object's text.

Nothing else can change an expression that reads only variables with values of immutable built-in types.

With `allowFewerEvaluations`, the expression itself may be a call or another expression not proven to give the same each time; what may change it in the middle is still refused.

### Attribute reads that the user vouches for

`item.name` can be a property, and almost any code might assign it, so few matches of it can be proven.
With `allowAttributeReads`, the user vouches that reading the attributes gives the same value throughout and has no side effects.

- It is only for an expression made of attribute (field or property) reads of a variable, such as `self.order.total`.
  With anything else in the expression, such as a call, an index or an operator, the option changes nothing.
- It never makes the tool skip a match.
- Still refused is what the function visibly does in the middle: assigning or deleting such an attribute of the same object, also through another name that a plain assignment gives the object, and binding the variable again.
- The variable must be one of the function, or certainly not assigned again elsewhere.

The refusal without the option names it, where it would succeed.

### When the value changes in the middle

The refusal recommends [Extract IIFE with `allOccurrences`](extract-iife.md#all-occurrences), with the command, when it would succeed: each call of a function evaluates the expression anew.
It doesn't help for a match that the function's name can't reach either.

## Evaluation order and count

The new statement evaluates the expression before everything else in its statement, and must keep the [order and count](../correctness-and-refusal-principles.md#evaluation-order) of every evaluation.

**Count**: the expression is evaluated exactly once each time its statement runs.
Refuse:

- after the first operand of a short-circuit operator (`&&`, `||`, `and`, `or`, `??`), and later in a chained comparison;
- in a branch of a conditional expression, or a `switch` / `match` arm;
- inside a lambda, local function, or comprehension;
- in a loop condition (`while`, the condition and update of a C-style `for`), or an `else if` / `elif` condition.

**Order**: everything the statement evaluates before the expression must be independent of it.

- This includes implicit steps: the callee and receiver of a call (a method lookup, a virtual dispatch target), the target of a compound assignment, earlier arguments and their unpacking or spreading, and earlier elements of a collection literal.
- Where an expression is written before the selection but evaluated after it (an assignment target in Python, arguments evaluated out of textual order), refuse unless the tool models that order.

A simple sound rule: accept when nothing is evaluated before the expression in its statement, when everything evaluated before it is **stable**, or when the expression itself is.
Stable means no observable effect, cannot throw, and the same value whatever else runs:

- a literal;
- a read of a local or parameter that is definitely assigned and that nothing else can write during the statement (no closure, reference, or pointer that writes it, no assignment in the statement);
- reads that a language can prove unchanging, such as a `const`, a `readonly` field of a value that cannot be mutated, or a module function that nothing rebinds.

## Type and value

- The declared type, where needed, gives the expression the same type, conversion, and overload resolution as before (hazards as in [Extract IIFE](extract-iife.md): `null`, `default`, lambdas, `new()`, collection expressions, implicit conversions, untyped constants).
  Where the type cannot be written (an anonymous type), use inference (`var`, `auto`, `let`, `:=`) only when it infers the same type.
- Refuse, unless proven harmless:
  - copying a value type that the statement mutated in place;
  - ending the lifetime of a temporary at a different point (C++ temporaries, Rust drops);
  - turning an rvalue into an lvalue (C++ overload resolution and moves);
  - moving out of a value (Rust).
- The value now lives until the end of the scope: refuse where the language destroys it at a fixed place (C++ destructors, Rust `Drop`), unless that has no observable effect.

## Placement

- The new statement goes in the same block, with the same indentation, and so in the same `try`, `using`, `with`, `lock`, and loop.
- Refuse when there is no such place: a statement that shares its line with an earlier one, the one-line body of a compound statement, a field initializer, a constructor's base call arguments, a default parameter value, an attribute or decorator argument, a constant expression.
- Comments and whitespace inside the selection move with it.
  An expression that spans lines must still parse there (Python: wrap it in parentheses).

## Preconditions (refuse otherwise)

- The selection is one complete expression that is a value: not an assignment target, an `out` / `ref` argument, a statement expression whose value is discarded where the language forbids declaring it, a pattern, a type, or a partial expression (`a + b` out of `a + b + c` is not a node).
- [Evaluation order and count](#evaluation-order-and-count), [type and value](#type-and-value) and [placement](#placement) are as above.
- `newName` is a [new name](../correctness-and-refusal-principles.md#new-names) in the scope where it is declared and in any scope that can see it (nested functions, lambdas, local classes): it shadows no field, global, builtin or type used there, and no nested scope captures it.
- The function uses nothing that reaches [locals by spelling](../correctness-and-refusal-principles.md#locals-by-spelling), including `dir()`.
- The expression's [source text is not observed](../correctness-and-refusal-principles.md#observed-source-text).
- C#: not in an expression tree (`Expression<...>` lambdas), a query expression, or a `ref` / `stackalloc` / `fixed` context; definite assignment is preserved; a `ref` local is not introduced implicitly.
- C++: value category, lifetime extension of temporaries bound to references, copy elision, and `decltype` of the expression are unchanged; not in a constant expression unless the new variable is `constexpr` with the same value.
- Java: boxing does not change; the variable is effectively final, so a later lambda can capture it.
- TypeScript: a `const`, with the type that the expression has in context (contextual typing of lambdas and object literals, literal types).
- Rust: the borrow checker accepts the result, and the temporary's drop does not move to the end of the block in an observable way.
- Go: an untyped constant keeps its type in context; `:=` does not shadow a name the statement uses.

### Python

- The statement is in a function; module-level and class-level variables are attributes that other code can see.
- An assignment's value is evaluated before its targets, and a call evaluates starred arguments before keyword arguments written earlier; the rest goes left to right.
- Globals and builtins are stable only when nothing rebinds them (a `global` statement, a module attribute assignment).
- A local is stable only when it is definitely assigned and no nested function assigns it with `nonlocal`.
- An assignment expression (`:=`) in the statement before the selection, or in the selection, can change what the other reads.
- The new name must not be mangled (`__x` in a class).
- The selection is not a docstring, nor anywhere inside an f-string or template string.

### Naming a condition in Python

In `if a and b:`, CPython tests the truth of `a` once.
After `both = a and b`, `if both:` tests the operand that decided once more, which its `__bool__` or `__len__` can notice.
The same holds for a function that returns `a and b`, so [Extract Method](extract-method.md) and [Extract IIFE](extract-iife.md) have the same rule, and [Inline Function](inline-function.md) in the other direction.

A selection with `and`, `or` or a chained comparison, in a place where only its truth is used, is accepted when every operand that is tested again certainly gives a value of an immutable built-in type:

- `is`, `is not`, `in`, `not in` and `not`, for any operands;
- the built-ins `isinstance`, `issubclass`, `callable`, `hasattr`, `bool`, `any` and `all`, when the name certainly means the built-in;
- literals, local variables that are only ever assigned such values, and operations and comparisons on them.

The last operand of an `and` or `or` is tested once in both forms, so it can be anything; its own operands follow the same rule.

A comparison such as `first < 4` of a parameter is not proven, since `__lt__` can return any object.
`allowRepeatedTruthTests` accepts it, in Extract Variable and Extract Method, and the refusal names the option and the operand.

The other languages have no such option: where testing an operand runs code (C# `operator true`, C++ conversions), the selection is refused.

## Safety argument

*What changes:* the expression is evaluated at the start of its statement instead of in the middle, and a variable holds its value until the end of the scope.

- *Order and count:* it still runs once, past only what is independent of it, under the same handlers.
- *Value:* the variable is assigned once, with the same type and conversions; an additional occurrence sees what evaluating it there would give.
- *Names:* nothing used or declared the new name.

This does not hold with `allowFewerEvaluations`.

*Assumptions:* [threads](../limitations.md#threads), [when the runtime frees an object](../limitations.md#when-the-runtime-frees-an-object).

## Edge cases that must be handled (tests required)

- Each refusal above.
- Python conditions: operands that give a `bool` (accepted), a comparison whose result counts its truth tests (refused), one that needs `allowRepeatedTruthTests`, and an `isinstance` that the module defines itself (refused).
- Evaluated before the selection:
  - an operand with an effect (a trace of two calls in order);
  - a method looked up before its argument, where the argument replaces the method;
  - a global or field that the selection changes, and a local that a closure called by the selection assigns;
  - a local that may be unassigned;
  - the target of a compound assignment, which the selection changes.
- A name that shadows a global used in the function, and one that a nested function would capture.
- A self-documenting f-string, and `[CallerArgumentExpression]` with and without `allowCallerInfoChanges`.
- An expression that spans lines and has a comment inside it.
- All occurrences:
  - none but the selection; the selection is not the first; a match in parentheses or formatted differently; the same names bound to something else in a nested function; equal text in a string and a comment;
  - refused: a reassignment between two matches, in a loop that holds a match, and in a nested function; a member or element assigned, and a method called, between two matches, also through an alias; a first match after a short-circuit operator;
  - a reassignment before the first match and one after the last (accepted).
