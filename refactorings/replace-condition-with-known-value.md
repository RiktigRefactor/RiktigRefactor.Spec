# Replace Condition with Known Value

In a branch where an enclosing `if` already decided a condition, replace a repeat of the condition with `true` or `false`.

[Simplify Constant Condition](simplify-constant-condition.md), which looks only at literals, can then remove the code that never runs.

## Input

- A range selection covering exactly one expression: the repeated condition, or a larger condition that contains it.
  Only the selection is replaced.
- `allowCustomEquality` (optional, default `false`; Python only): as in [Chain Exclusive Ifs](chain-exclusive-ifs.md#custom-equality).
- `allowUnprovenBoolean` (optional, default `false`; Python only): as in [Introduce Empty Conditional](introduce-empty-conditional.md#plain-booleans).

## Generated form

### Before

```python
if kind == "night":
    if kind != "night" and age < 6:
        price = 0
```

### After, with `kind != "night" and age < 6` selected

```python
if kind == "night":
    if False:
        price = 0
```

The selection becomes the language's literal for true or false, and nothing else changes.

## What is known

- In the body of an `if` or `else if` clause, its condition was true, and in all clauses after it, false.
- When `a and b` was true, both operands were; when `a or b` was false, both were false; a logical not turns true and false around.
  That `a and b` was false says nothing about either operand.
- `!=` is the opposite of `==`, where both are the built-in operators of a type in [the table of Chain Exclusive Ifs](chain-exclusive-ifs.md#types-of-the-variable).
- When `v == 1` was true, `v == 2` is false, if the constants are unequal once converted to the type that compares them.
  When `v == 1` was false, nothing is known about `v == 2`.

The value of the selection follows:

- An `and` is false when one operand is known to be false, and the operands before it are [accepted conditions](introduce-empty-conditional.md#accepted-conditions), known or not.
  The operands after it never run, so they can be any expression that the [preconditions](#preconditions-refuse-otherwise) let go away.
  It is true when all operands are known to be true.
- An `or` is the mirror image.

## Safety argument

*What changes:* the selected condition is no longer evaluated, and its place has the value that it always had.

1. *Same value:* nothing assigns the variable between the outer test and the repeat, and the built-in operators give the same answer each time.
1. *Nothing else is lost:* what is no longer evaluated has no effect and cannot throw.
1. *Same use:* the selection gives a boolean, or only its truth matters.

*Assumptions:* as for [Introduce Empty Conditional](introduce-empty-conditional.md#safety-argument).

Hazards that need a check:
[H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) and [H-5](../behavior-change-hazards.md#h-5-binding-at-run-time) (which `==`),
[H-7](../behavior-change-hazards.md#h-7-order-and-count) (evaluations that go away),
[H-9](../behavior-change-hazards.md#h-9-constants) (converted constants),
[H-11](../behavior-change-hazards.md#h-11-copies-of-values) (writes through an alias or closure),
[H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives).

## Preconditions (refuse otherwise)

- The value of the selection is known, as above, from `if` statements that have the selection in a branch.
  They are in the same function: the repeat is not in a lambda, nested function or comprehension.
- Every operand that the original evaluates is an [accepted condition](introduce-empty-conditional.md#accepted-conditions), and an operand that is not known, and goes away with the selection, reads only variables that are certainly assigned there.
- The variable is one that [Chain Exclusive Ifs](chain-exclusive-ifs.md#the-variable) accepts, apart from the assignments that this page allows.
- Between the outer test and the repeat, nothing binds, assigns or deletes the variable.
  What may run in between:
  - the rest of the outer condition, and the code of the branch that is written before the repeat;
  - all code of a loop around the repeat inside the branch;
  - all code of the statement that holds the repeat, whatever its place in the text: in Python `found[x is None] = (x := 5)`, the assignment comes first.

  Code in other branches, and a loop around the outer `if`, do not count.
- With `allowUnprovenBoolean`, for an attribute `name.flag`: nothing in between, as above, assigns or deletes an attribute named `flag` of any object, or the variable `name`.
  Where the code in between may run other code (it has anything but local variables, literals, `is`, `not`, `and`, `or` and `pass`; a sign before a variable and the truth of a variable count too):
  - no code of the workspace assigns an attribute `flag`, except `self.flag = ...` in an `__init__` that cannot run in between: the selection is not in an `__init__`, and nothing in the workspace calls `__init__` by name but `super().__init__(...)` in another one;
  - no code declares `global flag`, since the object may be a module.

  The option assumes away assignments by spelling (`setattr`, `__dict__`) and by code outside the workspace.
- The selection gives a boolean, or only its truth is used: it is the condition of an `if`, a loop, an assertion or a conditional expression, or an operand of a logical operator whose own truth is all that is used.
  In Python, `if count: return count` is refused.
- The operands that go away without ever running have no assignment expression, pattern variable, lambda or comprehension, `yield` or `await`, Python `super` or `__class__`, or variable of an enclosing function, and nothing else that declares something or changes how the code compiles.
- The [source text of the selection is not observed](../correctness-and-refusal-principles.md#observed-source-text).
- The result still compiles: a constant can change definite assignment and reachability, such as Java `while (false)`, or a statement after `while (true)`.
- C#, C++: the outer `if`, the repeat and the code between them are [the same in every configuration](../correctness-and-refusal-principles.md#conditional-code-around-a-statement).

## Inverse

None is planned.
To undo a lifted condition, give the branches the same code again, and then [Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md).

## Edge cases that must be handled (tests required)

Each form, rule and refusal above, and:

- The repeat in the body, in the `else`, and in a later `else if`.
- Constants that are equal though written differently, such as Python `1` and `True`.
- A selection whose last operand never runs and would throw.
- An assignment in a generator expression in between (refused); one in another branch, after the repeat, or in a loop around the outer `if` (accepted).
- Python, with `allowUnprovenBoolean`: a flag that a method called in between sets (refused), and one that only `__init__` sets (replaced, with the warning).
- A variable whose `==` counts its calls, one with `==` and `!=` that are both true, and a list whose truth a call changes (refused).
