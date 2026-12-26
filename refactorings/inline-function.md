# Inline Function

(Fowler: *Inline Function*, also called *Inline Method*.)

Replace a call of a function with the function's body.
It is the counterpart of [Extract Non-capturing Lambda / IIFE](extract-iife.md): the arguments are assigned to new locals named after the parameters, the body's statements run where the call's statement was, and the returned expression takes the call's place.

## Input

- A cursor on the name of a call of the function.
- `inlineAll` (optional, default `false`): inline every call of the function in the workspace and delete its definition.
  The cursor may then be on the definition's name instead.
- `newLocalNames` (optional): a map from a parameter or local of the function to the name it gets in the caller, for when its own name is taken there.

By default only the call at the cursor is inlined, and the definition stays.
With `inlineAll`, the tool refuses if any reference to the function is not a call it can inline, because the definition is deleted.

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
   A parameter that the call leaves to its default gets the default, after the arguments.
1. The body's statements before its `return` follow, re-indented.
1. The returned expression replaces the call, in parentheses where precedence needs them.

With `inlineAll`, deleting the definition also drops its doc comment or docstring, the comment right above it (which would then seem to describe the next declaration), and any comment in it that is not copied to the calls, with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)).

The result is meant to compose with other refactorings: Inline Variable removes the parameter assignments the reader does not want, and Rename renames the new locals.
Inlining is one level only: a recursive call in the body stays a call.

An argument that is already a variable of the caller with the parameter's name, and that nothing can change while the body runs, may be used as it is instead of assigning it to itself.

## Preconditions (refuse otherwise)

### The function

- It is a free function (or a static method, where the language has them) defined once in the workspace, and every call of it reaches that definition: it is never rebound, deleted, overridden, or replaced at run time, and no code the tool cannot see may call it by name.
- Its body is **simple**: a single `return` of a value, or statements followed by one `return` of a value at the end.
  No early `return`, no `yield` or `await`, and no non-local control flow out of the body.
- The body creates no closure (lambda, nested function, local class, or lazily evaluated generator) that would capture the caller's variables instead of the function's own.
- The body contains nothing that is [separate at each place](../correctness-and-refusal-principles.md#separate-at-each-place).
  A C++ `static` local or a Rust `static` item keeps one value for all calls, and the copy would have a value of its own, which the calls that are not inlined do not share.
- The body does not observe which function it runs in: frame or stack inspection, the function's own name, `this`, or `super`.
- Every local of the body that is not a parameter is assigned before each use on every path.
  A call inlined in a loop, or twice in one caller, would otherwise see the value from earlier where the function would raise or see nothing.
- Leaving the function runs no code of its own, since in the caller it would run later, when the caller's block ends.
  Refuse when a local of the body or a parameter is a `using` declaration (C#, TypeScript), or has a non-trivial destructor (C++) or drop glue (Rust), and when the body has a Go `defer`.
- Where the language converts a returned value to the function's return type, the returned expression has exactly that type already.
  Otherwise the call's place would get a value of another type, which can choose another overload, operator or conversion.
- The body means the same outside the function: it uses no type parameter of the function or its container, everything it uses can be accessed from the call, and arithmetic is checked, or not, as in the caller (C# `checked`).
- The function's declaration adds nothing to a call: no lock (`synchronized`), and no C++ `noexcept` unless nothing in the body can throw, since an exception that ended the program would reach the caller's handlers.
- When the call is in another type or module than the function, the call does not start any static initialization of the function's container that can be observed (see [Move Static Member](move-static-member.md#initialization)).
- With `inlineAll`, deleting the definition has no effect of its own: nothing it evaluates when it is defined (decorators, defaults, annotations) can be observed, and nothing else refers to it.

### The call

- It calls the function by its name (not through a value, `*`, or `**`), with arguments that match its parameters.
- Nothing in the call's statement is evaluated before the call, and the call is always evaluated, so running the body just before the statement keeps the order and count of every evaluation.
  A call that is the whole value of a `return`, an expression statement, or an assignment qualifies, as does the first operand of an operator, the condition of an `if` (but not `else if`), or the iterable of a `for`.
  The condition of a `while` does not: it is evaluated again on each iteration.
- The call is inside a function body, where the new locals are invisible to other code.
  At module or class level they would become globals or members.
- A default value used in place of a missing argument can be copied: it gives the same value wherever it is written, and is not an object that can change.

### Names

- Every new local (a parameter or a local of the body, under its name in `newLocalNames` if given) follows the rules of [New names](../correctness-and-refusal-principles.md#new-names), in the caller and in functions nested in it.
  Otherwise it may [share the caller's variable](#a-name-that-the-caller-has-already), or refuse, and suggest `newLocalNames`.
- Every name the body looks up outside itself (a global, a builtin, an import) finds the same thing at the call: no enclosing scope of the call binds it, and, when the call is in another module, that module's globals give the same thing.
- Every name the arguments use keeps its meaning after it moves into an assignment.
- No code that lists or reads the caller's locals by spelling (`eval`, `locals()`, reflection) could see the new locals.

### A name that the caller has already

(Python only, so far.)

In `word = name_of(count, word)`, the function's parameter `word` and the caller's variable `word` have the same name, and need not clash.
A local of the function may use a variable of the caller, itself and not in a nested function, when nothing can see that the inlined code assigns it:

- *The call's statement assigns it.*
  The statement is an assignment to the variable, or to a tuple with it, and nothing else in the statement reads the variable.
  The inlined code can throw halfway, so inside a `try` or `with` no code outside the block of the innermost one reads the variable either.
- *Or nothing needs its value any more.*
  No code after the call reads it, and none in a loop around the call.
  It only ever holds values of immutable built-in types, since another object could do something when it is [freed earlier](../limitations.md#when-the-runtime-frees-an-object), such as a `TemporaryDirectory`.

In both cases no closure uses the variable, no argument assigns it, and no argument that is evaluated after the one for that parameter reads it: `pair(second, first)` for the parameters `first, second` would read the new `first`.

A parameter that gets the variable of its own name needs no assignment, when the variable certainly has a value.
When the call's statement would become `word = word`, it goes away.
A variable of a nested function or comprehension with the same name is another variable, and no clash.

### Evaluation order

Arguments are evaluated once each, in their original order (see [correctness-and-refusal-principles.md](../correctness-and-refusal-principles.md#evaluation-order)).
Where a language binds parameters only after evaluating every argument, an argument evaluated later must not be able to see the new local of an earlier one; new locals that are unused in the caller guarantee that.
Where the language leaves the order of the arguments unspecified (C++, and Go operands that are not calls), the assignments to the new locals fix one, so refuse unless the arguments are [independent](../correctness-and-refusal-principles.md#evaluation-order) of each other.

## Verification

After the edits, besides the usual [verification](../correctness-and-refusal-principles.md#verification-after-transformation):

- the new statements and the edited statement have the syntax tree of the function's statements and of the call's statement with the returned expression in place of the call (with the new local names);
- every name in the inlined code binds to the caller's new local where it bound to the function's local, and to the same symbol otherwise.

## Python

- Only a module-level `def` (not `async`), without decorators, type parameters, `*args`, or `**kwargs`, whose name is bound by nothing else, is never deleted, and whose `__code__`, `__defaults__`, and `__kwdefaults__` are never assigned.
  A docstring is dropped; comment lines above the first statement and between statements are copied.
- The call's name must be bound whenever the call can run.
  If code that runs before the `def` (or before the `from module import name` that binds it in another module) could run the caller, the original call would raise `NameError`, and the inlined one would not; so the tool requires that, after the module's first `def` or `class`, every statement before the binding is inert (an import of a module outside the workspace, an assignment of a constant, a plain `def`).
- A call in another module is accepted only through `from module import name` at module level, and only when the body uses no globals of its module: builtins only, and the caller's module must not shadow them.
- No `lambda`, nested `def`, `class`, or generator expression in the body; list, set, and dict comprehensions are evaluated at once and are allowed.
- No `global` or `nonlocal`, and no `locals`, `vars`, `dir`, `eval`, `exec`, `globals`, `super`, `__class__`, or frame access in the body.
- Inside a class, private names (`__x`) in the body would be mangled, so they are refused.
- A local first bound by an assignment or import (used only later in the same block, or anywhere later for one directly in the body), a `for` target, a `with` target, or an `except` name (used only in its body) counts as assigned before use; anything else is refused.
- An argument is used as it is when it is the caller's own parameter of the same name, which is never deleted, never bound by `except`, and never assigned by a nested function, by another argument (`:=`), or by the body.
- Only defaults that are `None`, `...` or a literal of an immutable type are copied; that a copy can be another object is a [limitation](../limitations.md#object-identity-of-equal-literals).
  A mutable default is one object shared by every call, so a copy would be a new one.
- A string that would become the caller's first statement would become its docstring; refuse.
- Comment lines above and between the statements before the `return`, and comments inside the returned expression, are copied; a comment on the `return` line or the `def` line is not, so with `inlineAll` it is dropped, with `comment-lost`.
- With `inlineAll`, defaults must be literals and annotations must not be evaluated when the `def` runs (Python 3.14 and later, or `from __future__ import annotations`); a module with `__all__` is refused.

With `inlineAll`, when code outside the workspace could be calling the deleted function, the tool reports the warning [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Safety argument

*What changes:* the function's statements run in the caller, on new locals, just before the statement that held the call.

1. *Same order and count.*
   The call was evaluated exactly once, and before everything else in its statement, so its arguments and body run at the same point.
   The arguments are evaluated once each, in the same order, before the body.
1. *Same values.*
   The new locals hold what the parameters held, with the same types.
   Each is new to the caller, and is assigned before it is read, also in a loop, so nothing is left in it from an earlier run.
   An argument that is used as it is cannot change while the body runs.
1. *Same names.*
   Every name of the body and of the arguments means what it meant before; the re-binding check confirms it.
1. *Same result.*
   The body's one `return` is its last statement, so the returned expression is evaluated last, and the call's place gets its value with the same type.
1. *Nothing else happens at a call.*
   The preconditions refuse what a call or a function adds: closures, locks, `static` locals, cleanup when it is left, observable static initialization, and code that sees which function it runs in.
1. *The definition.*
   It stays, or with `inlineAll` nothing refers to it any more and removing it has no effect.

*Assumptions:* the missing stack frame is not behavior, and nothing reads the function's code (see [limitations.md](../limitations.md)).

## Edge cases that must be handled (tests required)

- A returned expression that needs parentheses where the call was (`f(x) * 2` where the body returns `a + b`).
- A new local whose name the caller already uses, with and without `newLocalNames`.
- Python: a name that the caller has: the argument and the result (inlined without extra assignments), read after the call, read by the next iteration, read after the function threw, read by a closure, arguments that change places, and a `TemporaryDirectory` in the variable (all refused).
- A global of the function's module that another module, or an enclosing function of the call, binds differently.
- A call evaluated after other code in its statement, and a call in a `while` condition or an `else if`.
- A local assigned on only some paths, inlined into a loop.
- A closure in the body that captures a parameter, inlined into a loop.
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
