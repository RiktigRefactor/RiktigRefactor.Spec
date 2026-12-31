# Introduce Parameter

(Fowler's *Parameterize Function* in part; also called *Extract Parameter*.)

Turn an expression in a function's body into a parameter, and pass the expression at every call, across the whole workspace.

## Input

- A range selection covering exactly one expression in the body of a function.
  The parameter belongs to the innermost function around it.
- `newName`: the name of the parameter.
- `useDefaultValue` (optional, default `false`): give the parameter the expression as its [default value](#a-default-value), and leave every call as it is.

One occurrence is replaced; the others stay.

## Generated form

### Before

```python
def total(price, count):
    return price * count * 1.25

def bill(price):
    return total(price, 2)
```

### After

With `1.25` selected and the name `tax`.

```python
def total(price, count, tax):
    return price * count * tax

def bill(price):
    return total(price, 2, 1.25)
```

- The parameter and its argument come last.
- The argument is positional, or named (`tax=1.25`) in a call that has named arguments.
- Python: when the function has parameters with default values or keyword-only ones, the new one is keyword-only, and every call passes it by name: `def total(price, count=1, *, tax)`.
- C#: when the function has optional parameters or `params`, the new one comes before the first of them, and its argument after those for the parameters that every call passes: `Total(price, 2, isNew)` becomes `Total(price, 2, 1.25, isNew)`.
  Only a stable expression is accepted in such a call, where its argument is not the last one evaluated.
- An expression that reads the function's own parameters is written with the call's arguments in their place: with `price * count` selected, `total(cost, 2)` becomes `total(cost, 2, cost * 2)`.
- When the selection is the whole value of an assignment to `newName` that is the first statement of the body, as [Replace Parameter with Value](replace-parameter-with-value.md) leaves it (`tax = 1.25`), the assignment goes away, and the parameter takes the place of the local.
- With declared types, the parameter gets the type of the expression after conversion to what its place needs, written as [Extract Variable](extract-variable.md) does.

### A default value

With `useDefaultValue`, the parameter is `tax=1.25`, and no call changes, so not every call has to be known.
It suits a function with callers outside the workspace, a method, and a function used as a value.

- Only an immutable literal is accepted, since a default is evaluated once at the definition, or at each call (C#, C++, TypeScript).
- C#: it comes after the other optional parameters, and is refused for a function with `params`.
- Java, Go and Rust have no default values, so the option is a mistake in the request there.

## The expression

Two kinds are accepted.

**Stable** expressions give the same value whenever they are evaluated, and cannot fail or have an effect: an immutable literal, or a name of a global that is bound once for good, such as a constant, a function or an import.
One can stand anywhere in the function: in a branch, a loop, or a nested function.

**Any other** expression must be evaluated exactly once in each call, before everything else that the body does:

- It is in a statement directly in the body, not in a branch, a loop, a `with` or a `try`.
- Before that statement there are only a docstring, `pass`, and assignments of stable expressions to locals.
- Inside the statement, only stable expressions are evaluated before it, and it is not evaluated conditionally, as in `a and (b)`.
- The function is not a generator and not `async`, whose bodies run later than the call.
- It is made of names, literals, attributes, subscripts, calls, operators and displays.
  Refused are `yield`, `await`, an assignment expression, a lambda, a comprehension, `super()`, and anything that sees the frame it runs in, such as `locals()`.

### The names in it

- A **parameter of the function**: the call's argument for it takes its place, and is evaluated twice.
  So it must be a literal, or a local or parameter of the caller that is certainly assigned and that no other argument of the call changes.
  A parameter that the call leaves out stands for its default value, if that is an immutable literal.
  Otherwise the call is refused, with the suggestion to [extract the argument to a variable](extract-variable.md) first.
- A **global, an import or a built-in**: refused unless the name means the same thing at every call, in that scope and that file.
  No import is added.
- A **local variable** of the function, or a variable of a function around it: refused.
- A name that a class would change (Python `__private`): refused.
- C#: a **member of the function's object**: the call must be on `this`, too.
  A parameter of a struct type, and the object of a function of a struct, are refused, since the caller would use another copy.

## Safety argument

*What changes:* the expression is evaluated by the caller, as the last argument, and the body reads a parameter instead.

- *Value:* each name means the same at the call, or stands for an argument that gives the same value again.
- *Order and count:* it is stable, or is evaluated once per call with only the start of the call in between; an exception comes at the same point, and no `try` is skipped.
- *Calls:* each passes the value or gets the default, and binds its other arguments as before.

*Assumptions:* [changed signatures](../limitations.md#changed-signatures-and-external-callers) (also a call that depends on failing with one argument too many), [identity of equal literals](../limitations.md#object-identity-of-equal-literals), [stack traces](../limitations.md#not-part-of-behavior).

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (names at the calls, and the new name), [H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) (overloads), [H-7](../behavior-change-hazards.md#h-7-order-and-count) (order and count), and [H-12](../behavior-change-hazards.md#h-12-identity-of-objects-and-functions) (a new object for each call).

## Preconditions (refuse otherwise)

- The selection is one expression that is evaluated for its value: not an assignment target, a pattern, an annotation, a default value, a decorator, or a docstring, and not anywhere inside an interpolated string.
- The expression is [accepted](#the-expression), and so are [the names in it](#the-names-in-it).
- Taking its value first does not [test its truth again](extract-variable.md#naming-a-condition-in-python).
- `newName` is a [new name](../correctness-and-refusal-principles.md#new-names) in the function and in what is nested in it.
- C#: the expression is not in a lambda, which would capture the parameter and so be a new delegate for each call.
- C#: for an expression that is not a constant, the function's type has no static constructor that the call may start, the object of the call cannot be null if the expression runs code, and neither place is in `checked` or `unchecked`.
- The function takes no `*args` or `**kwargs`, and is not decorated.
  Python: with `useDefaultValue`, `@staticmethod` and `@classmethod` are fine.
- C#, Java, C++: the new signature does not collide with an overload, and every call still chooses the function; with a default value, no call that chose another overload now finds this one.
- Without `useDefaultValue` (the refusal suggests it when the expression is a literal):
  - the function has no [role](../correctness-and-refusal-principles.md#members-with-a-role);
  - [every call is found](../correctness-and-refusal-principles.md#every-call-is-found): all of its rules hold, and the function is neither a lambda nor a method called through an object;
  - no text may call the function, such as a doctest;
  - the [source text of the call is not observed](../correctness-and-refusal-principles.md#observed-source-text).
- With `useDefaultValue`: the expression is an immutable literal, and no call in the workspace passes more arguments than there are parameters, or one with the new name.
  A member with a role, a constructor, and a method that overrides or is overridden can have it; the others do not change.

Without `useDefaultValue`, warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Inverse

[Replace Parameter with Value](replace-parameter-with-value.md), where the expression is a literal.
A parameter with a default value has no inverse yet.

## Edge cases that must be handled (tests required)

- Each refusal above, and what `useDefaultValue` accepts instead.
- A literal in a loop, in a branch, and in a nested function.
- A call that reads a counter: first in the body (accepted), in a branch, in a loop, after another effect, and after another call in the same statement (refused).
- An expression that raises, with a call inside a `try`, and with the expression inside a `try` of the function (refused).
- An expression that reads a parameter, where a call passes a literal, a local, a negative number that needs parentheses, a call (refused), nothing for a parameter with a default, and a local that `:=` in another argument changes (refused).
- A parameter that is assigned before the expression (refused).
- A function that calls itself, a call inside another call's arguments, a call that has the selection in it, and a function that nobody calls.
- Parameters with defaults, keyword-only and positional-only ones, trailing commas, and a list over several lines with comments.
- Replace Parameter with Value and then this one, which gives back the original.
