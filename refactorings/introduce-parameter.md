# Introduce Parameter

(Fowler's *Parameterize Function* in part; also called *Extract Parameter*.)

Turn an expression in a function's body into a parameter of the function, and pass the expression at every call, across the whole workspace.
It is the inverse of [Replace Parameter with Value](replace-parameter-with-value.md).

It makes a hidden choice visible to the callers: a rate, a clock, or a framework's global that a test wants to replace.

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

- The parameter comes last, and so does its argument, so it is evaluated after the others.
- The argument is positional, or named (`tax=1.25`) in a call that has named arguments.
- Python: when the function has parameters with default values or keyword-only ones, the new one is keyword-only, and every call passes it by name: `def total(price, count=1, *, tax)`.
- C#: when the function has optional parameters or `params`, the new one comes before the first of them, and its argument after those for the parameters that every call passes: `Total(price, 2, isNew)` becomes `Total(price, 2, 1.25, isNew)`.
  Its argument is then not the last one evaluated in such a call, so only a stable expression is accepted there.
  A [default value](#a-default-value) comes after the other optional parameters, and is refused for a function with `params`.
- An expression that reads the function's own parameters is written with the call's arguments in their place: with `price * count` selected, the call `total(cost, 2)` becomes `total(cost, 2, cost * 2)`.
- **The exact inverse.**
  When the selection is the whole value of an assignment to `newName` that is the first statement of the body, as Replace Parameter with Value leaves it (`tax = 1.25`), the assignment goes away, and the parameter takes the place of the local.

In languages with declared types, the parameter gets the type of the expression after conversion to what its place needs, written as in the place of the [Extract Variable](extract-variable.md) declaration.

### A default value

With `useDefaultValue`, the parameter is `tax=1.25`, and no call changes:

```python
def total(price, count, tax=1.25):
    return price * count * tax
```

A call that passes nothing gets the same value as before, whoever makes it, so not every call has to be known.
That is the way for a function with callers outside the workspace, for a method, and for a function that is used as a value.

Only an immutable literal is accepted: a default value is evaluated once, when the function is defined, or in some languages at each call (C#, C++, TypeScript), and only for a literal does that make no difference.
Java, Go and Rust have no default values, so the option is a mistake in the request there.

## The expression

The expression moves from the body to the call.
Between the two places are only the rest of the arguments, which are evaluated before it in both forms, and the code of the body before the selection.
The tool accepts two kinds.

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

- A **parameter of the function**: the call's argument for it takes its place.
  The argument is then evaluated twice, so it must be a literal, or a local or parameter of the caller that is certainly assigned and that no other argument of the call changes.
  A parameter that the call leaves out stands for its default value, if that is an immutable literal.
  Otherwise the call is refused, with the suggestion to [extract the argument to a variable](extract-variable.md) first.
- A **global, an import or a built-in**: the name must mean the same thing at every call, in that scope and in that file.
  When it would mean something else or nothing, as in a file that does not import it, or in a function with a local of that name, the refactoring is refused.
  No import is added.
- A **local variable** of the function, or a variable of a function around it: refused, since the callers do not have it.
- A name that a class would change (Python `__private`): refused.
- C#: a **member of the function's object**: the call must be on `this`, too.
  A parameter of a struct type, and the object of a function of a struct, are refused, since the caller would use another copy.

## Safety argument

*What changes:* the expression is evaluated by the caller, as the last argument, and the body reads a parameter instead.

1. *Same value.*
   Each name in the expression means the same variable at the call, or stands for an argument that gives the same value again.
   A stable expression gives the same value there; any other is evaluated with nothing in between but the start of the call.
1. *Same order and count.*
   It is evaluated once for each call before and after, or it is stable, and then neither can be seen.
   All other arguments ran before it already, and all of the body that can be seen runs after it.
1. *Same exceptions.*
   If it throws, it does so at the same point of the program's effects; the function adds no handler, since the expression is in no `try`.
   Only the stack trace has one frame less, which is [not behavior](../limitations.md#not-part-of-behavior).
1. *Every call passes it.*
   Every call is known, or the default value does it.
1. *Same calls.*
   Each call still binds every other argument to the same parameter, since the new one is last or named.
1. *The new name hides nothing.*
   It is new in the function and in what is nested in it.

*Assumptions:* no code depends on the call *failing* with one argument too many, or on the number of parameters (see [limitations.md](../limitations.md#changed-signatures-and-external-callers)).
Whether two equal immutable values are one object can change, which is a [limitation](../limitations.md#object-identity-of-equal-literals).

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (names at the calls, and the new name), [H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) (overloads), [H-7](../behavior-change-hazards.md#h-7-order-and-count) (order and count), and [H-12](../behavior-change-hazards.md#h-12-identity-of-objects-and-functions) (a new object for each call).

## Preconditions (refuse otherwise)

- The selection is one expression that is evaluated for its value: not an assignment target, a pattern, an annotation, a default value, a decorator, or a docstring, and not inside an interpolated string, whose text may be seen.
- The expression is [accepted](#the-expression), and so are [the names in it](#the-names-in-it).
- Taking its value first does not change how often its truth is tested, as for [Extract Variable](extract-variable.md) (Python: `if a and b:` with `a and b` selected).
- `newName` is a [new name](../correctness-and-refusal-principles.md#new-names) in the function and in what is nested in it.
- C#: the expression is not in a lambda, which would capture the parameter and so be a new delegate for each call.
- C#: for an expression that is not a constant, nothing that the call does before the body can matter: the function's type has no static constructor that the call may start, the object of the call cannot be null if the expression runs code, and neither place is in `checked` or `unchecked`.
- The function takes no `*args` or `**kwargs`, which would take the new argument, and is not decorated.
  Python: with `useDefaultValue`, `@staticmethod` and `@classmethod` are fine.
- Without `useDefaultValue`:
  - the function has no [role](../correctness-and-refusal-principles.md#members-with-a-role); with a default value, whoever calls it because of its name still can, so a constructor may get one;
  - every call can be found, as for [Replace Parameter with Value](replace-parameter-with-value.md#preconditions-refuse-otherwise): no method that is called through an object, and no function used as a value;
  - every call binds exactly: no unpacking, and no argument missing or too many;
  - no text that may call the function, such as a doctest;
  - the source text of the call is not observed.

  The refusal suggests `useDefaultValue` when the expression is a literal.
- With `useDefaultValue`: the expression is an immutable literal, and no call in the workspace passes more arguments than there are parameters, or one with the new name.
  A method can have it, also one that overrides or is overridden: the others do not change, and nobody passes the new parameter to them.
- C#, Java, C++: the new signature does not collide with an overload, and every call still chooses the function; with a default value, no call that chose another overload now finds this one.

Without `useDefaultValue`, when code outside the workspace could be calling the function, the tool reports the warning [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Inverse

[Replace Parameter with Value](replace-parameter-with-value.md), where the expression is a literal.
It leaves an assignment at the start of the body, which Inline Variable then puts back in its place.
A parameter with a default value has no inverse yet.

## Edge cases that must be handled (tests required)

- A literal in a loop, in a branch, and in a nested function.
- A call that reads a counter: first in the body (accepted), in a branch, in a loop, after another effect, and after another call in the same statement (refused).
- An expression that raises, with a call inside a `try`, and with the expression inside a `try` of the function (refused).
- An expression that reads a parameter, where a call passes a literal, a local, a negative number that needs parentheses, a call (refused), nothing for a parameter with a default, and a local that `:=` in another argument changes (refused).
- A parameter that is assigned before the expression (refused).
- A global that is hidden by a local of a caller, and one that a caller's file does not import or gives another meaning (refused).
- A function that calls itself, a call inside another call's arguments, a call that has the selection in it, and a function that nobody calls.
- Parameters with defaults, keyword-only and positional-only ones, trailing commas, and a list over several lines with comments.
- `f(*args)`, `f(**options)`, a function used as a value, a decorated one and a method (refused; the last two uses accepted with `useDefaultValue`, but not the decorated one).
- A mutable display as a default value (refused).
- A generator whose expression has an effect (refused).
- A name that the function, or a function nested in it, already uses (refused).
- Replace Parameter with Value and then this one, which gives back the original.
