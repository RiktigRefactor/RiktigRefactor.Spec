# Extract Variable

(Fowler: *Extract Variable*, also called *Introduce Explaining Variable*.)

Assign a selected expression to a new local variable, declared in a statement inserted immediately before the statement that contains the expression, and replace the selected occurrence with the variable.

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
- `newName`: the name of the new variable, chosen by the caller.
- `allowFewerEvaluations` (optional, default `false`): replace additional occurrences even where one evaluation may not give what an evaluation at each occurrence would, such as a call or an operator.
  The result can behave differently, and the tool warns. Still refuse where the tool sees that a variable the expression reads is assigned from the statement on.

- `allowAttributeReads` (optional, default `false`): the user vouches for [attribute reads](#attribute-reads-that-the-user-vouches-for) such as `item.name`, with the warning `attribute-reads-assumed`.

- `allowRepeatedTruthTests` (optional, default `false`; Python only): name a condition although [an operand is then tested for truth twice](#naming-a-condition-in-python), with the warning `truth-tested-again`.

- `additionalOccurrences` (optional): a list of locations, each covering exactly one expression, to replace with the variable too, as in [Extract Constant](extract-constant.md#input).

- `allOccurrences` (optional, default `false`): replace every match in the function, or refuse (see [All occurrences](#all-occurrences)).

Without `allOccurrences`, the tool does not look for occurrences itself; only the selection and the given occurrences are replaced.
Each additional occurrence must be written the same as the selection, be where the new variable is certainly assigned and means the same (the selection's statement or a later one in its block, and not in a nested function), and see the same value and object as evaluating it there would give.
Unless `allowFewerEvaluations`, refuse unless the tool can prove this: for example, the expression is a literal of an immutable type, or a read of a variable that nothing assigns from the statement on until the last occurrence.
A function that captures nothing, or only variables that it shares with every other evaluation, and that is called at once at each occurrence, is such an expression too: creating it has no effect, and no code gets hold of the function.

## All occurrences

With [`allOccurrences`](../request-and-result-protocol.md#all-occurrences), the scope is the body of the function that holds the selection, or of the module where a language accepts a selection there.
The result is that of selecting the first match and giving every other one in `additionalOccurrences`, under the same rules, so the variable is assigned before the first match, wherever the selection is.
In a statement with several matches, the first is one that the rules of [Evaluation order and count](#evaluation-order-and-count) accept.

The tool refuses when a match can't be replaced, and names each:

- one that the variable may not reach: outside the block of the first match, such as in the other branch of an `if`;
- one in a nested function, lambda, comprehension or class, which can run at another time, unless the tool proves that the variable gives the same there;
- one where a variable can't stand, such as in a pattern or as the target of `total += 1`, or where the source text can be observed.

It also refuses when the value may change in the middle, and names each place.
A change is in the middle when it can run after the variable is assigned and before the last match: it is written between the two, in a loop that holds a match, or in a function that may run there.
What runs only after the last match, such as a call around it, is not.

- An assignment, deletion or other binding of a variable that the expression reads.
- For an expression that reads objects, any code that is not known to leave alone what it reads.
  Looking for the ways to change an object finds only some of them, so the tool goes the other way.
  Known to be harmless are only assignments to local variables, operations and a few built-in functions on values of immutable built-in types, and changes of an object that the function made itself and that nothing else has got.
  A call of anything else counts as a change, also of a function that seems to only read: `print` can run code of the program to get the text of an object, and a logger can have a handler.
- Nothing can change an expression that reads only variables with values of immutable built-in types.

With `allowFewerEvaluations`, the expression itself may be a call or another expression that the tool can't prove to give the same each time; what may change it in the middle is still refused.
With `additionalOccurrences`, where the caller chose the places, the option also accepts a change of an object, but not of a variable.

### Attribute reads that the user vouches for

`item.name` can be a property, and almost any code in the middle might assign it, so few matches of it can be proven.
With `allowAttributeReads`, the user vouches that reading the attributes gives the same value throughout and has no side effects.

- It is only for an expression made of attribute (field or property) reads of a variable, such as `item.name` or `self.order.total`.
  For an expression with anything else in it, such as a call, an index or an operator, the option changes nothing.
- It never makes the tool skip a match.
- What the function visibly does in the middle is still refused: assigning or deleting such an attribute of the same object, also through another name that a plain assignment gives the object, and binding the variable again.
- The variable must be one of the function, or certainly not assigned again elsewhere.

The refusal without the option names it, where it would succeed.

### When the value changes in the middle

A variable is evaluated once, so it can't stand for `a + b` on both sides of `a = a * 2`.
A function can, because each call evaluates the expression with the values of that moment: [Extract IIFE with `allOccurrences`](extract-iife.md#all-occurrences) gives every match a call of one function, which leaves one place to change the expression.
The refusal recommends it, with the command, when it would succeed.
It doesn't help for a match that the function's name can't reach either.

## Evaluation order and count

The new statement evaluates the expression before everything else in its statement, so the refactoring is a reordering (see [Evaluation order](../correctness-and-refusal-principles.md#evaluation-order)).
It must keep the order and the number of times every expression is evaluated:

- **Count**: the expression is evaluated exactly once each time its statement runs.
  Refuse when it might be evaluated zero or several times: after the first operand of a short-circuit operator (`&&`, `||`, `and`, `or`, `??`), in a branch of a conditional expression, later in a chained comparison, inside a lambda, local function, or comprehension, in a loop condition (`while`, the condition and update of a C-style `for`), in an `else if` / `elif` condition (no statement can go before it), or in a `switch` / `match` arm.
- **Order**: everything the statement evaluates before the expression, in the language's evaluation order, must be independent of it.
  This includes implicit steps: the callee and receiver of a call (a method looked up on an object, a virtual dispatch target), the target of a compound assignment (read before the right side), earlier arguments, earlier elements of a collection literal, and unpacking or spreading of earlier arguments.
  Where an expression is written before the selection but evaluated after it (an assignment target in Python, arguments that a language evaluates out of textual order), refuse unless the tool models that order.

A simple sound rule, enough for most uses: accept when nothing is evaluated before the expression in its statement, or when everything evaluated before it is **stable**, or when the expression itself is stable.
A stable expression has no observable effect, cannot throw, and gives the same value whatever else runs: a literal, or a read of a local or parameter that is definitely assigned and that nothing else can write during the statement (no closure, reference, or pointer that writes it, no assignment in the statement).
A language may add reads that it can prove unchanging, such as a `const`, a `readonly` field of a value that cannot be mutated, or a module function that nothing rebinds.

## Name

- The name follows the rules of [New names](../correctness-and-refusal-principles.md#new-names).
  Refuse when it is already declared, or used, in the scope where it is declared or in any scope that can see it (nested functions, lambdas, local classes), including names that would now be shadowed (a field, a global, a builtin, a type) and names that a nested scope would now capture.
- Refuse when code can observe the set of local variables by spelling (Python `locals()`, `eval`; JavaScript `eval` and `with`).

## Type and value

- The variable's declared type, where the language needs one, must give the expression the same type, conversion, and overload resolution as before (see Extract Non-capturing Lambda / IIFE's list of target-typing hazards: `null`, `default`, lambdas, `new()`, collection expressions, implicit conversions, untyped constants).
  Where the type cannot be written (an anonymous type), use inference (`var`, `auto`, `let`, `:=`) only when it infers the same type.
- Taking the value into a variable must not change what the expression's context does with it: copying a value type that the statement mutated in place, ending the lifetime of a temporary at a different point (C++ temporaries, Rust drops), turning an rvalue into an lvalue (C++ overload resolution and moves), or moving out of a value (Rust) are changes; refuse unless the tool can prove them harmless.
- The variable's lifetime is longer than the temporary's: the value lives until the end of the scope.
  Refuse where the language destroys it at a fixed place (C++ destructors, Rust `Drop`), unless that has no observable effect.
  That the runtime frees an object later is a [limitation](../limitations.md#when-the-runtime-frees-an-object), also with Python's reference counting.

## Placement

- The new statement goes immediately before the statement that contains the expression, in the same block, with the same indentation.
  Refuse when there is no such place: a statement that shares its line with an earlier one, the one-line body of a compound statement, a field initializer, a constructor's base call arguments, a default parameter value, an attribute or decorator argument, a constant expression.
- The new statement is inside the same `try`, `using`, `with`, `lock`, and loop as before, so an exception from the expression reaches the same handlers.
- Comments and whitespace inside the selection move with it.
  An expression that spans lines must still parse at its new place (Python: wrap it in parentheses).

## Preconditions (refuse otherwise)

- The selection is one complete expression that is a value: not an assignment target, an `out` / `ref` argument, a statement expression whose value is discarded where the language forbids declaring it, a pattern, a type, or a partial expression (`a + b` out of `a + b + c` is not a node).
- Evaluation order and count are kept, as above.
- The name changes no binding, as above.
- The expression is not in a context that observes its source text: Python f-string `=`, C/C++ macros that stringize their argument.
- C#: not in an expression tree (`Expression<...>` lambdas), a query expression, or a `ref` / `stackalloc` / `fixed` context; definite assignment is preserved; a `ref` local is not introduced implicitly.
- C++: value category, lifetime extension of temporaries bound to references, copy elision, and `decltype` of the expression are unchanged; not in a constant expression unless the new variable is `constexpr` with the same value.
- Java: a lambda that later captures the variable needs it effectively final (it is, being assigned once); boxing does not change.
- TypeScript: the variable gets the same type as the expression in context (contextual typing of lambdas and object literals, literal types), using `const`.
- Rust: the borrow checker accepts the result, and the temporary's drop does not move to the end of the block in an observable way.
- Go: an untyped constant keeps its type in context; `:=` does not shadow a name the statement uses.
- Python: see below.

### Python

- The statement is in a function; module-level and class-level variables are attributes that other code can see by name.
- Python evaluates left to right, except that an assignment's value is evaluated before its targets, and a call evaluates starred arguments before keyword arguments written earlier.
- `and`, `or`, conditional expressions, chained comparisons after the first, comprehensions, lambdas, `while` conditions, and `elif` conditions are refused for the count.
- Name lookups of globals and builtins can be affected by code the expression runs (a `global` statement, a module attribute assignment); treat them as stable only when nothing rebinds them.
- A local is stable only when it is definitely assigned (or the read would raise `UnboundLocalError` at a different point) and no nested function assigns it with `nonlocal`.
- An assignment expression (`:=`) in the statement before the selection, or in the selection, can change what the other reads.
- The new name must not be mangled (`__x` in a class), and the function must not use `locals()`, `vars()`, `dir()`, `eval`, `exec`, or frames.
- The selection must not be inside an f-string (the `=` specifier prints the source text) or a template string, and must not be a docstring.
- The new variable keeps the value alive until the function returns or the variable is assigned again; a finalizer can run later than before, which is a [limitation](../limitations.md#when-the-runtime-frees-an-object).

### Naming a condition in Python

In `if a and b:`, CPython tests the truth of `a` once, by jumping.
After `both = a and b`, `if both:` tests the operand that decided once more, which its `__bool__` or `__len__` can notice.
The same holds for a function that returns `a and b`, so [Extract Method](extract-method.md) and [Extract IIFE](extract-iife.md) have the same rule, and [Inline Function](inline-function.md) in the other direction.

So a selection with `and`, `or` or a chained comparison, in a place where only its truth is used, is accepted when every operand that is tested again certainly gives a value of an immutable built-in type:

- `is`, `is not`, `in`, `not in` and `not` give a `bool` for any operands;
- so do the built-ins `isinstance`, `issubclass`, `callable`, `hasattr`, `bool`, `any` and `all`, when the name certainly means the built-in;
- literals, local variables that are only ever assigned such values, and operations and comparisons on them.

The last operand of an `and` or `or` is tested once in both forms, so it can be anything; its own operands follow the same rule.

A comparison such as `first < 4` of a parameter is not proven, since `__lt__` can return any object.
`allowRepeatedTruthTests` accepts it, in Extract Variable and Extract Method, and the refusal names the option and the operand.
It says nothing else: the order and count of evaluations stay as they are.

The other languages do not need the option: the operands are of a boolean type, or testing them runs no code; where it does (C# `operator true`, C++ conversions), the selection is refused.

## Safety argument

*What changes:* the expression is evaluated at the start of its statement instead of in the middle of it, and its value is held in a variable until the end of the scope.

1. *Same count.*
   The expression was evaluated exactly once each time its statement ran, and the new statement runs exactly then.
1. *Same order.*
   It moves only past what the statement evaluates before it, which is independent of it.
   So those evaluations have the same results and effects, and an exception from either is raised at the same point in the sequence of effects.
1. *Same value.*
   The variable is assigned once, and is read where the expression was.
   It has the type that the expression had there, with the same conversions and overloads, and copying the value into it changes nothing that the preconditions have not refused.
   An additional occurrence sees the same value and object as evaluating it there would give.
1. *Same handlers.*
   The new statement is in the same `try`, `using`, `with`, `lock` and loop.
1. *No other name changes.*
   Nothing in the scope used or declared the new name.

This does not hold with `allowFewerEvaluations`, which lets the result behave differently.

*Assumptions:* no other thread writes what the expression reads (see [Threads](../limitations.md#threads)); [when the runtime frees an object](../limitations.md#when-the-runtime-frees-an-object) is not behavior.

## Edge cases that must be handled (tests required)

- Python: a condition whose operands give a `bool` (accepted), one with a comparison whose result counts its truth tests (refused), and one that needs `allowRepeatedTruthTests`; `isinstance` that the module defines itself (refused).
- An operand evaluated before the selection that has an effect (a trace of two calls in order).
- A method looked up before its argument, where the argument replaces the method.
- A global or field read before the selection that the selection changes.
- A local read before the selection that a closure called by the selection assigns.
- A local read before the selection that may be unassigned (the read throws, so the selection did not run).
- A compound assignment whose target is read before the selection, and the selection changes it.
- The right operand of a short-circuit operator, a branch of a conditional expression, and a later operand of a chained comparison.
- Inside a lambda or comprehension, a loop condition, and an `else if` condition.
- A name that shadows a global used in the function, and a name that a nested function would capture.
- A self-documenting f-string, and `[CallerArgumentExpression]` with and without `allowCallerInfoChanges`.
- An expression that spans lines and has a comment inside it.
- All occurrences: none but the selection; the selection is not the first; a match in parentheses or formatted differently; the same names bound to something else in a nested function; equal text in a string and a comment.
- All occurrences, refused: a reassignment between two matches, in a loop that holds a match, and in a nested function; a member or element assigned, and a method called, between two matches, also through an alias; a match in the other branch, in a lambda, in a comprehension, and after a short-circuit operator as the first one.
- All occurrences: a reassignment before the first match and one after the last (accepted).
