# Introduce Empty Conditional

Put an `if` with an `else`, both empty, before a statement.

It is the first step of [lifting a condition](recipes.md#the-same-condition-is-tested-again-and-again-in-nested-code) out of nested code.
[Move Statement into Branches](move-statement-into-branches.md) then moves the statements after it into both branches, one at a time, and each branch can be simplified for its case.

## Input

- A cursor on the statement; the innermost statement at the cursor gets the `if` before it.
- `condition`: the source text of the condition.
- `allowCustomEquality` (optional, default `false`; Python only): as in [Chain Exclusive Ifs](chain-exclusive-ifs.md#custom-equality), assume that a variable that the condition compares with a literal has the built-in equality.
- `allowUnprovenBoolean` (optional, default `false`; Python only): assume that a flag is a [plain boolean](#plain-booleans).

## Generated form

### Before

With the condition `kind is None` and the cursor on `if age < 6`.

```python
def cost(age, kind):
    price = 35
    if age < 6:
        price = 0
    return price
```

### After

```python
def cost(age, kind):
    price = 35
    if kind is None:
        pass
    else:
        pass
    if age < 6:
        price = 0
    return price
```

The `if` goes on lines of its own, indented as the statement, right above the statement's first line; comment lines above the statement stay above the `if`.
In languages with braces, both branches are empty blocks in braces.
The condition is written as given.

## Accepted conditions

Evaluating the condition once more must do nothing: no effect, no exception, and no code of the program that runs.
So it is made only of these tests, combined with logical not, and, and or:

- a local variable or by-value parameter compared for equality or inequality with a constant, where the variable, the constant and the operator are those that [Chain Exclusive Ifs](chain-exclusive-ifs.md#the-conditions) accepts;
- a test of such a variable for the null value that runs no code: Python `is None` and `is not None` (also with `True`, `False` and `...`), C# `is null` and `is not null`, `==` with `null` for a type with a built-in one, JavaScript `=== null`;
- such a variable alone, where its type is `bool`.
  In JavaScript and TypeScript, any type.
  In Python, only where every binding of the variable is a literal or a `not`, `is` or `in` expression, since `__bool__` and `__len__` can run code, and the truth of a list can change.
  `allowCustomEquality` does not lift that, but `allowUnprovenBoolean` does.

Everything else is refused: a field, an attribute, a property, a global, a call, an ordering, an arithmetic operator.
Where the condition is about one of those, [Extract Variable](extract-variable.md) first gives it a local.

### Plain booleans

`if verbose:` for a parameter `verbose`, and `if self.verbose:`, are the usual ways to write a flag, and Python cannot prove either: `verbose` could be a list, whose truth can change, and `self.verbose` a property that runs code.

With `allowUnprovenBoolean`, the tool assumes that a variable or an attribute *that is a whole test by itself*, as `verbose` is in `not verbose and kind is None`, holds `True` or `False`.
For an attribute, it assumes too that it exists, and that reading it runs no code.
The attribute is of the form `name.attribute`, where `name` is a variable that this page accepts, and `attribute` has no two leading underscores.

- The refactoring changes behavior if the assumption is wrong, so the result has the warning `boolean-assumed` for each such variable and attribute, and the commit has the prefix `! r`.
  Where the truth is proven anyway, there is no warning.
- A refusal that the option would lift names it.
- It says nothing about `verbose == True`, which is a comparison, or about `self.order.verbose`, `flags[0]` and calls.
- It lifts no other precondition: the variable has to be certainly assigned, and what may change the flag is checked where that matters (see [Replace Condition with Known Value](replace-condition-with-known-value.md#preconditions-refuse-otherwise)).

The other languages do not have the option: the type of a variable is declared, and a field needs [Extract Variable](extract-variable.md) first.

## Safety argument

*What changes:* the condition is evaluated once more, before the statement, and then nothing happens.

1. *No effect.*
   The tests read local variables and compare them with built-in operators, which runs no code of the program.
1. *No exception.*
   Every variable is certainly assigned there, and the operators cannot throw.
1. *Nothing else changes meaning.*
   The statement stays in its block, the new code declares nothing, and it reads only variables that the function already has.

*Assumptions:* those of [Chain Exclusive Ifs](chain-exclusive-ifs.md#safety-argument) on threads and on code outside the workspace.
With `allowCustomEquality`, the variable has the built-in equality.
With `allowUnprovenBoolean`, the flag is a [plain boolean](#plain-booleans).

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (what the names of the condition mean at that place), [H-2](../behavior-change-hazards.md#h-2-choices-made-without-a-name) and [H-5](../behavior-change-hazards.md#h-5-binding-at-run-time) (which `==` it uses), [H-7](../behavior-change-hazards.md#h-7-order-and-count) (one more evaluation), and [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives).

## Preconditions (refuse otherwise)

- The cursor is on a statement in a function, which starts its line, and is not an `else if` / `elif` clause.
  A statement that is the whole body of an `if` or a loop without braces is refused, since the new `if` would take its place.
- `condition` is one complete expression on one line, without a comment, and is [accepted](#accepted-conditions).
- Every variable of the condition is certainly assigned before the statement, and no nested function assigns it.
- Python: the statement is not the docstring of its function, which has to stay first, and nothing in the workspace can reach locals by spelling, as for [Chain Exclusive Ifs](chain-exclusive-ifs.md#python).
- C, C++: the statement has no label; C#, C++: in every configuration, the statement and the code around it are the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).

The implementation then analyzes the result again, and checks that the condition's names bind to those variables.

## Inverse

[Remove Empty Conditional](remove-empty-conditional.md) deletes an `if` whose branches are all empty, when evaluating its conditions does nothing, by the same rules.

## Edge cases that must be handled (tests required)

- A statement in a loop, a decorated function, a statement with comments above it, and a file indented with tabs.
- A variable whose `==` has an effect, and one whose truth runs code (refused).
- A variable that is assigned in only one branch, or unbound at the end of an `except ... as` clause (refused).
- A parameter alone and an attribute alone (refused, and accepted with `allowUnprovenBoolean`, with the warning).
- An attribute whose getter raises, a global, and an assignment expression (refused).
- Text that is not one expression, such as `x: pass #` (refused).
- The docstring of a function, an `elif` clause, and a statement after a colon (refused).
- Code that assigns a local through a frame (refused).
