# Inline Function

(Fowler: *Inline Function*, also called *Inline Method*.)

Replace a call of a function with the function's body.
By default only the call at the cursor is inlined, and the definition stays.
The counterpart of [Extract Non-capturing Lambda / IIFE](extract-iife.md).

## Input

- A cursor on the name of a call of the function.
- `inlineAll` (optional, default `false`): inline every call of the function in the workspace and delete its definition, or refuse if any reference is not a call that can be inlined.
  The cursor may then be on the definition's name instead.
- `newLocalNames` (optional): a map from a parameter or local of the function to the name it gets in the caller, for when its own name is taken there.

## Generated form

### Before

```python
def area(width, height):
    return width * height

def room(w, h):
    return area(w, h) * 2
```

### After

```python
def area(width, height):
    return width * height

def room(w, h):
    width = w
    height = h
    return (width * height) * 2
```

1. Each argument is assigned to a new local named after its parameter, with the parameter's declared type where the language has one, in the order the call evaluates the arguments.
   A parameter left to its default gets the default, after the arguments.
1. The body's statements before its `return` follow, re-indented.
1. The returned expression replaces the call, in parentheses where precedence needs them.

- An argument that is already a variable of the caller with the parameter's name, and that nothing can change while the body runs, may be used as it is.
- A recursive call in the body stays a call.
- With `inlineAll`, deleting the definition also drops its doc comment or docstring, the comment right above it, and any comment in it that is not copied to the calls, with the warning [`comment-lost`](../correctness-and-refusal-principles.md#trivia).
- With `inlineAll`, warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Preconditions (refuse otherwise)

### The function

- It is a free function (or a static method) defined once in the workspace, and every call of it reaches that definition: it is never rebound, deleted, overridden, or replaced at run time, and no code the tool cannot see may call it by name.
- Its body is **simple**: a single `return` of a value, or statements followed by one `return` of a value at the end.
  No early `return`, no `yield` or `await`, and no non-local control flow out of the body.
- The body creates no closure (lambda, nested function, local class, or lazily evaluated generator) that would capture the caller's variables instead of the function's own.
- The body contains nothing that is [separate at each place](../correctness-and-refusal-principles.md#separate-at-each-place), such as a C++ `static` local or a Rust `static` item.
- The body does not observe which function it runs in: frame or stack inspection, the function's own name, `this`, or `super`.
- Every local of the body that is not a parameter is assigned before each use on every path: in a loop, it would keep its earlier value.
- Leaving the function runs no code of its own.
  Refuse when a local of the body or a parameter is a `using` declaration (C#, TypeScript), or has a non-trivial destructor (C++) or drop glue (Rust), and when the body has a Go `defer`.
- Where the language converts a returned value to the function's return type, the returned expression has exactly that type already.
- The body means the same outside the function: it uses no type parameter of the function or its container, everything it uses can be accessed from the call, and arithmetic is checked, or not, as in the caller (C# `checked`).
- The function's declaration adds nothing to a call: no lock (`synchronized`), and no C++ `noexcept` unless nothing in the body can throw.
- When the call is in another type or module than the function, the call does not start any static initialization of the function's container that can be observed (see [Move Static Member](move-static-member.md#initialization)).
- With `inlineAll`, nothing that the definition evaluates when it is defined (decorators, defaults, annotations) can be observed.

### The call

- It calls the function by its name (not through a value, `*`, or `**`), with arguments that match its parameters.
- Nothing in the call's statement is evaluated before the call, and the call is always evaluated, once.
  Accepted: the whole value of a `return`, an expression statement or an assignment, the first operand of an operator, the condition of an `if` (but not `else if` or `while`), or the iterable of a `for`.
- The call is inside a function body, not at module or class level.
- A default value used in place of a missing argument can be copied: it gives the same value wherever it is written, and is not an object that can change.

### Names

- Every new local (a parameter or a local of the body, under its name in `newLocalNames` if given) follows [New names](../correctness-and-refusal-principles.md#new-names), in the caller and in functions nested in it.
  Otherwise it [shares the caller's variable](#a-name-that-the-caller-has-already) where allowed, or the tool refuses and suggests `newLocalNames`.
- Every name the body looks up outside itself (a global, a builtin, an import) finds the same thing at the call: no enclosing scope of the call binds it, and, when the call is in another module, that module's globals give the same thing.
- Every name the arguments use keeps its meaning after it moves into an assignment.
- No code that lists or reads the caller's [locals by spelling](../correctness-and-refusal-principles.md#locals-by-spelling), also through reflection, could see the new locals.

### A name that the caller has already

(Python only, so far.)

In `word = name_of(count, word)`, the function's parameter `word` and the caller's variable `word` need not clash.
A local of the function may use a variable of the caller, itself and not in a nested function, when one of these holds:

- *The call's statement assigns it.*
  The statement is an assignment to the variable, or to a tuple with it, and nothing else in the statement reads the variable.
  Inside a `try` or `with`, no code outside the block of the innermost one reads the variable either.
- *Nothing needs its value any more.*
  No code after the call reads it, and none in a loop around the call.
  It only ever holds values of immutable built-in types, since another object, such as a `TemporaryDirectory`, could do something when it is [freed earlier](../limitations.md#when-the-runtime-frees-an-object).

In both cases no closure uses the variable, no argument assigns it, and no argument that is evaluated after the one for that parameter reads it, as in `pair(second, first)` for the parameters `first, second`.

- A parameter that gets the variable of its own name needs no assignment, when the variable certainly has a value.
- When the call's statement would become `word = word`, it goes away.
- A variable of a nested function or comprehension with the same name is no clash.

### Evaluation order

- Arguments are evaluated once each, in their original order.
- Where a language binds parameters only after evaluating every argument, a later argument must not see the new local of an earlier one; new locals that are unused in the caller guarantee that.
- Where the order is unspecified (C++, and Go operands that are not calls), refuse unless the arguments are [independent](../correctness-and-refusal-principles.md#evaluation-order).

## Verification

Besides the usual [verification](../correctness-and-refusal-principles.md#verification-after-transformation):

- the new statements and the edited statement have the syntax tree of the function's statements and of the call's statement with the returned expression in place of the call (with the new local names);
- every name in the inlined code binds to the caller's new local where it bound to the function's local, and to the same symbol otherwise.

## Python

- Only a module-level `def` (not `async`), without decorators, type parameters, `*args`, or `**kwargs`, whose name is bound by nothing else, is never deleted, and whose `__code__`, `__defaults__`, and `__kwdefaults__` are never assigned.
- The call's name must be bound whenever the call can run, since the original call could raise `NameError`.
  So after the module's first `def` or `class`, every statement before the binding (the `def`, or the `from module import name` in another module) is inert: an import of a module outside the workspace, an assignment of a constant, a plain `def`.
- A call in another module is accepted only through `from module import name` at module level, and only when the body uses no globals of its module: builtins only, which the caller's module must not shadow.
- No `lambda`, nested `def`, `class`, or generator expression in the body; list, set, and dict comprehensions are allowed.
- No `global` or `nonlocal`, `globals`, `super`, `__class__`, or anything that reaches [locals by spelling](../correctness-and-refusal-principles.md#locals-by-spelling) (`vars` and `dir` in any form) in the body.
- Inside a class, private names (`__x`) in the body are refused.
- Only these count as assigned before use:
  - a local first bound by an assignment or import, used only later in the same block, or anywhere later for one directly in the body;
  - a `for` target, a `with` target, or an `except` name, used only in its body.
- An argument is used as it is when it is the caller's own parameter of the same name, which is never deleted, never bound by `except`, and never assigned by a nested function, by another argument (`:=`), or by the body.
- Only defaults that are `None`, `...` or a literal of an immutable type are copied ([limitation](../limitations.md#object-identity-of-equal-literals)).
- No string becomes the caller's [docstring](../correctness-and-refusal-principles.md#docstrings).
- The function's docstring is dropped.
  Comment lines above and between the statements before the `return`, and comments inside the returned expression, are copied; a comment on the `return` line or the `def` line is not.
- With `inlineAll`, defaults must be literals and annotations must not be evaluated when the `def` runs (Python 3.14 and later, or `from __future__ import annotations`); a module with `__all__` is refused.

## Safety argument

*What changes:* the function's statements run in the caller, on new locals, just before the statement that held the call.

- The call was evaluated once and first in its statement, so order and count stay the same.
- The new locals hold what the parameters held, and are assigned before they are read, also in a loop.
- Every name means what it meant; the `return` is last and gives the same value and type.
- The preconditions refuse whatever else a call, or the definition, does.

*Assumptions:* [stack frames](../limitations.md#not-part-of-behavior), [reading the function's code](../limitations.md#reflection-and-dynamic-access).

## Edge cases that must be handled (tests required)

- A returned expression that needs parentheses where the call was (`f(x) * 2` where the body returns `a + b`).
- A new local whose name the caller already uses, with and without `newLocalNames`.
- Python: a name that the caller has: the argument and the result (inlined without extra assignments), read after the call, read by the next iteration, read after the function threw, read by a closure, arguments that change places, and a `TemporaryDirectory` in the variable (all refused).
- A global of the function's module that another module, or an enclosing function of the call, binds differently.
- A call evaluated after other code in its statement, and a call in a `while` condition or an `else if`.
- A local assigned on only some paths, and a closure that captures a parameter, inlined into a loop.
- A call that can run before the function is defined.
- A C++ `static` local in the body, with a call that is inlined and one that is not (refused).
- A C# `using` declaration, a C++ local with a destructor and a Go `defer` in the body, with an effect after the call (refused).
- A returned expression whose type differs from the return type, with an overloaded function around the call (refused).
- A function in a class whose static initializer has an effect, called from another class (refused).
- A C++ `noexcept` function whose body throws, with a handler around the call (refused).
- A mutable default, and a function whose defaults or code are replaced at run time.
- A call at module level, and in a class body.
- An argument that assigns a variable another argument uses (`:=`).
- C++ arguments that both have side effects (refused).
- Recursive functions: one level is inlined.
- With `inlineAll`: a use that is not a call (refused); a docstring, and a comment that would not be copied (inlined, with `comment-lost`).
