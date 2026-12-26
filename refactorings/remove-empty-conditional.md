# Remove Empty Conditional

Delete an `if` whose branches are all empty, or the empty clauses at the end of one.

It is the inverse of [Introduce Empty Conditional](introduce-empty-conditional.md), and cleans up after [Replace Condition with Known Value](replace-condition-with-known-value.md) and [Simplify Constant Condition](simplify-constant-condition.md), which can leave a case with nothing to do.

## Input

- A cursor on the `if` keyword, on the `else if` / `elif` of a clause, or on the `else` keyword.
  The clause at the cursor and all clauses after it go away, so on the `if` it is the whole statement.
- `allowCustomEquality` and `allowUnprovenBoolean` (optional, default `false`; Python only): as in [Introduce Empty Conditional](introduce-empty-conditional.md#input).
- `allowFewerEvaluations` (optional, default `false`): remove a condition that is not an [accepted](introduce-empty-conditional.md#accepted-conditions) one, whatever evaluating it does; the result has the warning `fewer-evaluations` at the condition.

## Generated form

### Before

```python
def cost(age, kind):
    price = 35
    if kind is None:
        pass
    elif kind == "night":
        pass
    else:
        pass
    return price
```

### After, with the cursor on `if`

```python
def cost(age, kind):
    price = 35
    return price
```

With the cursor on `else`, only `else: pass` goes away.
With the cursor on an `elif`, that clause and those after it do; the clauses before it stay.

A block that would be left without a statement gets the language's empty statement (Python `pass`).
A comment in what goes away is dropped, with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)).

## Safety argument

*What changes:* the conditions of the removed clauses are no longer evaluated.

1. *Nothing else ran.*
   Every branch that goes away is empty, so whichever ran did nothing, and the statement after the `if` ran next, as now.
   When a clause before them runs, the removed ones did nothing before either.
1. *No effect and no exception is lost.*
   The conditions are accepted ones, which run no code of the program and cannot throw, by the [argument for evaluating one more](introduce-empty-conditional.md#safety-argument).
   An `else` has no condition, so removing it alone needs no proof.
1. *Same meaning of the code that stays.*
   As in [Simplify Constant Condition](simplify-constant-condition.md#safety-argument): what goes away declares nothing that the rest uses, and no string becomes a docstring.

*Assumptions:* those of [Introduce Empty Conditional](introduce-empty-conditional.md#safety-argument).
With `allowFewerEvaluations`, that nobody needs what the conditions do, such as raise for a missing attribute.

The hazards that need a check are those of Introduce Empty Conditional, and [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) for a variable that a condition declares.

## Preconditions (refuse otherwise)

- Every branch from the clause at the cursor on holds only empty statements (Python `pass`; elsewhere an empty block or `;`).
  A docstring or `...` in a branch is a statement.
- Every condition that goes away is accepted, and each of its variables is certainly assigned there; or `allowFewerEvaluations` is given.
- Also with `allowFewerEvaluations`, dropping the conditions changes nothing about how the function compiles, as for the dropped code of [Simplify Constant Condition](simplify-constant-condition.md#python): no only binding of a local (`:=`, C# `out var`), only `yield`, or only `super()`.
- No string would become a docstring (Python).
- The statement starts its line; C, C++: it has no label, and no label is in it.
- C#, C++: in every configuration, the statement and the code around it are the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).

## Inverse

[Introduce Empty Conditional](introduce-empty-conditional.md), for a whole `if` with an `else`.

## Edge cases that must be handled (tests required)

- The whole `if`, an `elif` in the middle with only empty clauses after it, and only the `else`.
- A clause with a statement after the cursor's one (refused).
- An `if` that is the only statement of its block, and one before a string in a function (refused).
- A condition that raises, one with an effect in `__eq__` or `__bool__`, and a variable that may be unassigned (refused).
- An attribute compared with a number (refused, and removed with `allowFewerEvaluations`).
- Python: a condition with the only `:=` of a local, or the only `yield` (refused, also with the option).
- Introduce Empty Conditional and then this one, which gives back the original.
