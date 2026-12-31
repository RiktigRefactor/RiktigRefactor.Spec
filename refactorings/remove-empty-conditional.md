# Remove Empty Conditional

Delete an `if` whose branches are all empty, or the empty clauses at the end of one.

It is the inverse of [Introduce Empty Conditional](introduce-empty-conditional.md), for a whole `if` with an `else`.

## Input

- A cursor on the `if` keyword, on the `else if` / `elif` of a clause, or on the `else` keyword.
  The clause at the cursor and all clauses after it go away; on the `if`, the whole statement.
- `allowCustomEquality` and `allowUnprovenBoolean` (optional, default `false`; Python only): as in [Introduce Empty Conditional](introduce-empty-conditional.md#input).
- `allowFewerEvaluations` (optional, default `false`): remove a condition that is not an [accepted](introduce-empty-conditional.md#accepted-conditions) one, whatever evaluating it does; the result has the warning `fewer-evaluations` at the condition.

## Generated form

### Before

```python
price = 35
if kind is None:
    pass
else:
    pass
return price
```

### After, with the cursor on `if`

```python
price = 35
return price
```

A block that would be left without a statement gets the language's empty statement (Python `pass`).
A comment in what goes away is dropped, with [`comment-lost`](../correctness-and-refusal-principles.md#trivia).

## Safety argument

*What changes:* the conditions of the removed clauses are no longer evaluated.

1. *Nothing else ran:* every branch that goes away is empty.
1. *No effect and no exception is lost:* accepted conditions [do nothing](introduce-empty-conditional.md#safety-argument), and an `else` has none.
1. *Same meaning of the code that stays:* as in [Simplify Constant Condition](simplify-constant-condition.md#safety-argument).

*Assumptions:* those of [Introduce Empty Conditional](introduce-empty-conditional.md#safety-argument).
With `allowFewerEvaluations`, that nobody needs what the conditions do, such as raise for a missing attribute.

Hazards that need a check: those of Introduce Empty Conditional, and [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) for a variable that a condition declares.

## Preconditions (refuse otherwise)

- Every branch from the clause at the cursor on holds only empty statements (Python `pass`; elsewhere an empty block or `;`).
  A docstring or `...` in a branch is a statement.
- Every condition that goes away is accepted, and each of its variables is certainly assigned there; or `allowFewerEvaluations` is given.
- Also with `allowFewerEvaluations`, dropping the conditions changes nothing about how the function compiles, as for the dropped code of [Simplify Constant Condition](simplify-constant-condition.md#python): no only binding of a local (`:=`, C# `out var`), only `yield`, or only `super()`.
- No string becomes a [docstring](../correctness-and-refusal-principles.md#docstrings).
- The statement starts its line; C, C++: it has no label, and no label is in it.
- C#, C++: the statement is [the same in every configuration](../correctness-and-refusal-principles.md#conditional-code-around-a-statement).

## Edge cases that must be handled (tests required)

Each form, rule and refusal above, and:

- An `elif` in the middle with only empty clauses after it.
- An `if` that is the only statement of its block, and one before a string in a function (refused).
- An attribute compared with a number (refused, and removed with `allowFewerEvaluations`).
- Introduce Empty Conditional and then this one, which gives back the original.
