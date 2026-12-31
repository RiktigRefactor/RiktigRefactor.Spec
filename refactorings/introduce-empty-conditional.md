# Introduce Empty Conditional

Put an `if` with an `else`, both empty, before a statement.

It is the first step of [lifting a condition](recipes.md#the-same-condition-is-tested-again-and-again-in-nested-code) out of nested code; [Move Statement into Branches](move-statement-into-branches.md) is the next.

## Input

- A cursor on the statement; the innermost statement at the cursor gets the `if` before it.
- `condition`: the source text of the condition.
- `allowCustomEquality` (optional, default `false`; Python only): as in [Chain Exclusive Ifs](chain-exclusive-ifs.md#custom-equality).
- `allowUnprovenBoolean` (optional, default `false`; Python only): assume that a flag is a [plain boolean](#plain-booleans).

## Generated form

### Before

With the condition `kind is None` and the cursor on `if age < 6`.

```python
price = 35
if age < 6:
    price = 0
```

### After

```python
price = 35
if kind is None:
    pass
else:
    pass
if age < 6:
    price = 0
```

The `if` goes on lines of its own, indented as the statement, right above the statement's first line; comment lines above the statement stay above the `if`.
In languages with braces, both branches are empty blocks in braces.
The condition is written as given.

## Accepted conditions

Evaluating the condition once more must do nothing, so it is made only of these tests, combined with logical not, and, and or:

- a local variable or by-value parameter compared for equality or inequality with a constant, where the variable, the constant and the operator are those that [Chain Exclusive Ifs](chain-exclusive-ifs.md#the-conditions) accepts;
- a test of such a variable for the null value that runs no code: Python `is None` and `is not None` (also with `True`, `False` and `...`), C# `is null` and `is not null`, `==` with `null` for a type with a built-in one, JavaScript `=== null`;
- such a variable alone, where its type is `bool`.
  In JavaScript and TypeScript, any type.
  In Python, only where every binding of the variable is a literal or a `not`, `is` or `in` expression; `allowUnprovenBoolean` lifts that, `allowCustomEquality` does not.

Everything else is refused: a field, an attribute, a property, a global, a call, an ordering, an arithmetic operator.
For those, [Extract Variable](extract-variable.md) first.

### Plain booleans

With `allowUnprovenBoolean`, the tool assumes that a variable or an attribute *that is a whole test by itself*, as `verbose` is in `not verbose and kind is None`, holds `True` or `False`.
For an attribute, it assumes too that it exists, and that reading it runs no code.
The attribute is of the form `name.attribute`, where `name` is a variable that this page accepts, and `attribute` has no two leading underscores.

- The result has the warning `boolean-assumed` for each such variable and attribute whose truth is not proven anyway ([shared rules](../correctness-and-refusal-principles.md#options-that-lift-a-refusal)).
- A refusal that the option would lift names it.
- It does not cover `verbose == True` (a comparison), `self.order.verbose`, `flags[0]` or calls.
- The variable still has to be certainly assigned, and what may change the flag is checked where that matters (see [Replace Condition with Known Value](replace-condition-with-known-value.md#preconditions-refuse-otherwise)).

## Safety argument

*What changes:* the condition is evaluated once more, before the statement, and then nothing happens.

1. *No effect and no exception:* the tests read certainly assigned local variables and use built-in operators that cannot throw.
1. *Nothing else changes meaning:* the statement stays in its block, and the new code declares nothing.

*Assumptions:* those of [Chain Exclusive Ifs](chain-exclusive-ifs.md#safety-argument) on threads and on code outside the workspace, and those of the options given.

Hazards that need a check:
[H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (names in the condition),
[H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) and [H-5](../behavior-change-hazards.md#h-5-binding-at-run-time) (which `==`),
[H-7](../behavior-change-hazards.md#h-7-order-and-count) (one more evaluation),
[H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives).

## Preconditions (refuse otherwise)

- The cursor is on a statement in a function, which starts its line, and is not an `else if` / `elif` clause, nor the whole body of an `if` or a loop without braces.
- `condition` is one complete expression on one line, without a comment, and is [accepted](#accepted-conditions).
- Every variable of the condition is certainly assigned before the statement, and no nested function assigns it.
- Python: the statement is not the docstring of its function, and nothing in the workspace can reach [locals by spelling](../correctness-and-refusal-principles.md#locals-by-spelling).
- C, C++: the statement has no label.
- C#, C++: the statement is [the same in every configuration](../correctness-and-refusal-principles.md#conditional-code-around-a-statement).
- In the [result](../correctness-and-refusal-principles.md#verification-after-transformation), the condition's names bind to those variables.

## Inverse

[Remove Empty Conditional](remove-empty-conditional.md).

## Edge cases that must be handled (tests required)

Each form, rule and refusal above, and:

- A statement in a loop, a decorated function, and a file indented with tabs.
- A variable that is assigned in only one branch, or unbound at the end of an `except ... as` clause (refused).
- A condition that is not one expression, such as `x: pass #` (refused).
- Code that assigns a local through a frame (refused).
