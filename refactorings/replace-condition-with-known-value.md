# Replace Condition with Known Value

In a branch where an enclosing `if` already decided a condition, replace a repeat of the condition with `true` or `false`.

[Simplify Constant Condition](simplify-constant-condition.md) can then remove the code that never runs.
Simplify Constant Condition itself looks only at literals and never at the code around the `if`; this refactoring is what brings that knowledge in.

## Input

- A range selection covering exactly one expression: the repeated condition, or a larger condition that contains it.
- `allowCustomEquality` (optional, default `false`; Python only): as in [Chain Exclusive Ifs](chain-exclusive-ifs.md#custom-equality).
- `allowUnprovenBoolean` (optional, default `false`; Python only): as in [Introduce Empty Conditional](introduce-empty-conditional.md#plain-booleans), assume that a variable or an attribute alone is a plain boolean.

One selection is replaced at a time; the others stay.

## Generated form

### Before

```python
if kind == "night":
    if kind != "night" and age < 6:
        price = 0
else:
    if kind != "night":
        price = 19
```

### After

With `kind != "night" and age < 6` selected, then the last `kind != "night"`.

```python
if kind == "night":
    if False:
        price = 0
else:
    if True:
        price = 19
```

The selection becomes the language's literal for true or false, and nothing else changes.

## What is known

- In the body of an `if` or `else if` clause, its condition was true, and in all clauses after it, false.
- When `a and b` was true, both operands were; when `a or b` was false, both were false; a logical not turns true and false around.
  That `a and b` was false says nothing about either operand.
- `!=` is the opposite of `==`, where both are the built-in operators of a type in [the table of Chain Exclusive Ifs](chain-exclusive-ifs.md#types-of-the-variable).
- When `v == 1` was true, `v == 2` is false, since the constants are unequal once converted to the type that compares them.
  When `v == 1` was false, nothing is known about `v == 2`.

The value of the selection follows from these:

- An `and` is false when one operand is known to be false, and the operands before it are [accepted conditions](introduce-empty-conditional.md#accepted-conditions), known or not.
  The operands after it never run, so they can be any expression whose presence means nothing (see [Preconditions](#preconditions-refuse-otherwise)).
  It is true when all operands are known to be true.
- An `or` is the mirror image.

That is how `kind != "night" and age < 6` above is false without knowing anything about `age`.

## Safety argument

*What changes:* the selected condition is no longer evaluated, and its place has the value that it always had.

1. *Same value of the variable.*
   Each test reads a local variable that nothing assigns between the outer test and the repeat, so it reads the same value, or the same object.
   Nothing else can assign it: calls, `await`, `yield` and other threads cannot, since no nested function, reference or pointer writes it.
1. *Same answer for the same value.*
   The operators are built-in ones, which give the same answer each time.
   Attributes, fields and calls are refused, because an assignment through another name, a property or another thread could change what they give; `allowUnprovenBoolean` accepts an attribute, under the [conditions below](#preconditions-refuse-otherwise).
1. *Nothing else is lost.*
   What is no longer evaluated has no effect and cannot throw.
1. *Same use of the value.*
   Either the selection gives a boolean, or only its truth matters where it is.

*Assumptions:* as for [Introduce Empty Conditional](introduce-empty-conditional.md#safety-argument).

The hazards that need a check are [H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) and [H-5](../behavior-change-hazards.md#h-5-binding-at-run-time) (which `==`), [H-7](../behavior-change-hazards.md#h-7-order-and-count) (evaluations that go away), [H-9](../behavior-change-hazards.md#h-9-constants) (constants after conversion), [H-11](../behavior-change-hazards.md#h-11-copies-of-values) (writes through an alias or a closure), and [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives).

## Preconditions (refuse otherwise)

- The value of the selection is known, as above, from `if` statements of the same function that have the selection in a branch.
- Every operand that the original evaluates is an [accepted condition](introduce-empty-conditional.md#accepted-conditions), and an operand that is not known, and goes away with the selection, reads only variables that are certainly assigned there.
- Between the outer test and the repeat, nothing binds, assigns or deletes the variable.
  What may run in between:
  - the rest of the outer condition, and the code of the branch that is written before the repeat;
  - all code of a loop around the repeat inside the branch, as an earlier pass may have run it;
  - all code of the statement that holds the repeat, since the order of evaluation is not the order of the text: in Python `found[x is None] = (x := 5)`, the assignment comes first.

  Code in other branches does not run in between, and neither does a loop around the outer `if`, which tests the variable again in each pass.
- With `allowUnprovenBoolean`, for an attribute `name.flag`: nothing between the outer test and the repeat, as above, assigns or deletes an attribute named `flag` of any object, or the variable `name`.
  Where the code in between may run other code (it has anything but local variables, literals, `is`, `not`, `and`, `or` and `pass`; a sign before a variable and the truth of a variable count too), no code of the workspace assigns an attribute `flag`, except `self.flag = ...` in an `__init__` that cannot run in between: the selection is not in an `__init__`, and nothing in the workspace calls `__init__` by name but `super().__init__(...)` in another one.
  No code may declare `global flag` then either, since the object may be a module.
  Assignments by spelling (`setattr`, `__dict__`) and by code outside the workspace are part of what the option assumes away.
- The variable is one that [Chain Exclusive Ifs](chain-exclusive-ifs.md#the-variable) accepts, apart from the assignments that this page allows.
- The selection gives a boolean, or only its truth is used: it is the condition of an `if`, a loop, an assertion or a conditional expression, or an operand of a logical operator whose own truth is all that is used.
  In Python, `if count: return count` is refused, since `count` may be `3`.
- The operands that go away without ever running declare nothing, and change nothing about how the code compiles: no assignment expression, pattern variable, lambda or comprehension, `yield` or `await`, Python `super` or `__class__`, or variable of an enclosing function.
- The repeat is in the same function as the outer `if`, not in a lambda, nested function or comprehension.
- The source text of the selection is not observed, such as in a Python f-string, or by [caller information](../correctness-and-refusal-principles.md#caller-information).
- The result still compiles.
  A constant can change definite assignment and reachability: Java `while (false)` is an error, and so is a statement after `while (true)`.
- C#, C++: in every configuration, the outer `if`, the repeat and the code between them are the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).

## Inverse

None is planned.
It would write a condition in place of `true` where the condition is known to hold, by the same proof, but a constant says the same with less.
The way back from a lifted condition is to give the branches the same code again, and then [Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md).

## Edge cases that must be handled (tests required)

- The same condition, its negation, and a comparison with another constant, in the body, in the `else`, and in a later `else if`.
- An outer condition with not, and, and or, also where it says nothing about one operand (refused).
- Constants that are equal though written differently, such as Python `1` and `True`.
- A selection whose last operand never runs and would throw.
- An assignment in between, later in a loop around the repeat, in the same statement, in a nested function, and in a generator expression (refused); one in another branch, and one after the repeat (accepted).
- A loop around the outer `if` that assigns the variable (accepted).
- An attribute that is changed through another name (refused).
- Python, with `allowUnprovenBoolean`: a flag that a method called in between sets (refused), and one that only `__init__` sets (replaced, with the warning).
- A variable whose `==` counts its calls, one with `==` and `!=` that are both true, and a list whose truth a call changes (refused).
- A selection whose value is used, and a variable alone in such a place (refused).
- A dropped operand with an assignment expression, and one with the only `yield` of a function (refused).
- An operand that would go away and whose variable may be unassigned (refused).
