# Recipes

How to combine refactorings, for problems that no single one solves.
Look for the problem that you see in the code; the [list of refactorings](README.md) and [when and why](when-and-why.md) are about single steps.

Each step is a separate, safe refactoring: check it, commit it, and stop anywhere.
Between two steps the code can look worse than before.

Every recipe was run with `riktig-py` on the example that it shows, or a few lines around it.
The other languages' recipes have not been run; **Missing** says which steps their tools do not have yet, so that the recipe stops there.
All steps but Rename and Extract Method are [experimental](../correctness-and-refusal-principles.md#experimental-refactorings) in Python.

| You see | Recipe |
| --- | --- |
| Nested code that tests the same condition again and again | [Lift Conditional](#the-same-condition-is-tested-again-and-again-in-nested-code) |
| A row of ifs that compare one field with different values | [Chain on a local](#a-row-of-ifs-compares-one-field-with-different-values) |
| Something should happen between two parts of a condition | [Split, then extract](#something-belongs-between-two-parts-of-a-condition) |
| Each branch computes a value and then does the same with it | [Separate the computation](#every-branch-computes-a-value-and-then-does-the-same-with-it) |
| A loop whose passes do different things | [Unroll and simplify](#a-loop-does-something-else-in-each-pass) |
| A flag that every call sets the same way | [Remove the flag](#every-call-passes-the-same-flag) |
| One caller needs its own version of a function | [Inline and specialize](#one-caller-needs-its-own-version-of-a-function) |
| The same expression in many places | [One place to change it](#the-same-expression-is-in-many-places) |
| A variable that means one thing, and later another | [Split, name, extract](#one-variable-means-different-things) |
| Code that cannot be tested because it reads a framework's global | [Give it a parameter](#code-reads-a-global-of-a-framework) |
| A method that computes something about its object in the middle of other work | [Extract a method of its own](#a-method-mixes-a-calculation-about-its-object-with-other-work) |

## The same condition is tested again and again in nested code

*Lift Conditional*, as Emily Bache uses it on the [Gilded Rose kata](https://github.com/emilybache/GildedRose-Refactoring-Kata).
The [Gilded Rose tutorial](https://github.com/RiktigRefactor/RiktigRefactor.Tutorial.GildedRose) walks through it step by step.
The condition moves to the top, and each case gets a simple branch of its own.

**When**: tests of one value, such as the kind of an item, are mixed at several depths with other tests, and you want to know what happens for one kind.

**Before**:

```python
def price(age, ticket):
    cost = 35
    if ticket == "night" and age < 6:
        cost = 0
    if ticket != "night":
        cost = cost - 5
    return cost
```

**After**:

```python
def price(age, ticket):
    cost = 35
    if ticket == "night":
        if age < 6:
            cost = 0
        return cost
    cost = cost - 5
    return cost
```

1. If the condition tests a field or an attribute, [Extract Variable](extract-variable.md) it to a local before the first test, with all the other reads: [`allOccurrences`](extract-variable.md#all-occurrences).
1. [Introduce Empty Conditional](introduce-empty-conditional.md) before the first statement that tests it, here with `ticket == "night"`.
1. [Move Statement into Branches](move-statement-into-branches.md) on the statement after the new `if`, until all code that tests the condition is inside.
1. [Replace Condition with Known Value](replace-condition-with-known-value.md) on each repeat in each branch.
1. [Simplify Constant Condition](simplify-constant-condition.md) on each `if` that now has a `True` or `False` in its condition: `True and b` becomes `b`, and `False and b` goes away with its branch.
1. [Remove Empty Conditional](remove-empty-conditional.md) on each `if` that is left with nothing to do in a case, such as `if item.quality > 0: pass`.
1. To lift the next condition, start again inside the `else` branch.
1. To flatten, [Collapse Else-If](collapse-else-if.md) on each `else` that holds only the next `if`, or Introduce Guard Clause, when a branch ends with `return` or another jump.

**May be refused**:

- Extract Variable of `item.name` with several occurrences needs `allowFewerEvaluations`: the tool cannot prove that nothing changes the attribute in between.
  With `allOccurrences` it still refuses a change that it sees.
- A comparison with a literal needs `allowCustomEquality` in Python for a parameter or a value from elsewhere, since its class could define `==`; `is None` never does.
- `if verbose:` for a parameter, and `if self.verbose:`, need `allowUnprovenBoolean` in Python, since `verbose` could be a list and `self.verbose` a property.
- Remove Empty Conditional needs `allowFewerEvaluations` for a condition such as `item.quality > 0`, which could raise or have an effect.
- Introduce Guard Clause refuses unless a branch leaves.

**Missing**: C#: Remove Empty Conditional and Collapse Else-If; C++, Java and TypeScript: also Introduce Empty Conditional, Move Statement into Branches, Replace Condition with Known Value and Simplify Constant Condition.

## A row of ifs compares one field with different values

**When**: at most one of the bodies can run, but the code does not show it.

**Before**:

```python
def name(self):
    result = "Forty"
    if self.points == 0:
        result = "Love"
    if self.points == 1:
        result = "Fifteen"
    return result
```

**After**:

```python
def name(self):
    result = "Forty"
    points = self.points
    if points == 0:
        result = "Love"
    elif points == 1:
        result = "Fifteen"
    return result
```

1. [Extract Variable](extract-variable.md) on `self.points`, with [`allOccurrences`](extract-variable.md#all-occurrences).
1. [Chain Exclusive Ifs](chain-exclusive-ifs.md) on the first `if`, once for each `if` after it.

**May be refused**: the first step needs `allowFewerEvaluations`, and the second `allowCustomEquality` in Python.
[Return from Each Branch](return-from-each-branch.md) refuses the result, because the chain has no `else`.

**Missing**: Chain Exclusive Ifs in C++, Java and TypeScript, and `allOccurrences` in every language but Python; until then, `additionalOccurrences`.

## Something belongs between two parts of a condition

**When**: the second part needs a name, a message or a breakpoint, but can only be evaluated when the first part is true.

**Before**:

```python
if "age" in args and int(args["age"]) < 6:
    return "free"
```

**After**:

```python
if "age" in args:
    age = int(args["age"])
    if age < 6:
        return "free"
```

1. [Split And-Condition](split-and-condition.md).
1. [Extract Variable](extract-variable.md) on the expression in the inner condition.

**May be refused**: Split And-Condition refuses an `if` that has an `else`.
Extract Variable alone refuses the original, since it would evaluate the second part always.

**Missing**: Split And-Condition in C++, Java and TypeScript.

## Every branch computes a value and then does the same with it

**When**: the decision is worth a test, and the output around it is in the way.

**Before**:

```python
def show_cost(response, kind):
    if kind == "night":
        cost = 19
        response["cost"] = cost
    else:
        cost = 35
        response["cost"] = cost
```

**After**:

```python
def cost_of(kind):
    if kind == "night":
        return 19
    else:
        return 35

def show_cost(response, kind):
    cost = cost_of(kind)
    response["cost"] = cost
```

1. [Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md), once for each statement that all branches end with.
1. [Extract Method](extract-method.md) on the `if`.
1. [Return from Each Branch](return-from-each-branch.md) in the new function.

**May be refused**: the branches must end with statements that are written the same.
Make them equal first with [Rename](rename.md) or [Extract Variable](extract-variable.md).

**Missing**: Consolidate Duplicate Conditional Fragments in C++, Java and TypeScript.

## A loop does something else in each pass

**When**: the body asks which pass this is, such as `if i == 1`.

**Before**:

```python
for i in range(1, 3):
    if i == 1:
        points = first
    else:
        result += "-"
        points = second
    result += NAMES[points]
```

**After**:

```python
result += NAMES[first]
result += "-"
result += NAMES[second]
```

1. [Unroll Loop](unroll-loop.md).
1. [Split Variable](split-variable.md) on `i = 2`, so that each copy has a loop variable of its own.
1. Inline Variable on each of them.
1. [Simplify Constant Condition](simplify-constant-condition.md) on `if 1 == 1` and `if 2 == 1`.
1. Split Variable and Inline Variable for `points` in the same way.

**May be refused**: a loop over something other than a few fixed values, or with `break` or `continue`.

**Missing**: Split Variable and Simplify Constant Condition in C#, C++, Java and TypeScript.

## Every call passes the same flag

**When**: a parameter offers a choice that nobody makes.

**Before**:

```python
def total(prices, with_tax):
    result = sum(prices)
    if with_tax:
        result = result * 5 // 4
    return result

def bill(prices):
    return total(prices, True)
```

**After**:

```python
def total(prices):
    result = sum(prices)
    result = result * 5 // 4
    return result

def bill(prices):
    return total(prices)
```

1. [Replace Parameter with Value](replace-parameter-with-value.md).
1. Inline Variable on the local that holds the value now.
1. [Simplify Constant Condition](simplify-constant-condition.md).

**May be refused**: when the tool cannot see every call.
A warning says when callers outside the workspace may pass something else.

**Missing**: Simplify Constant Condition in C#, C++, Java and TypeScript.

## One caller needs its own version of a function

**When**: a function has a flag for one caller, or a change is wanted for one caller only.

**Before**:

```python
def line(name, wide):
    text = name.title()
    if wide:
        text = text + "    "
    return text

def header():
    title = line("report", True)
    return title + "|"
```

**After** (`line` stays for the others):

```python
def header():
    name = "report"
    text = name.title()
    text = text + "    "
    title = text
    return title + "|"
```

1. [Inline Function](inline-function.md) on that call.
1. Inline Variable on the local that holds the flag.
1. [Simplify Constant Condition](simplify-constant-condition.md).
1. [Extract Method](extract-method.md) on the result, if it deserves a name.

**May be refused**: Inline Function refuses methods, and most bodies with a `return` in the middle.

**Missing**: Simplify Constant Condition in C#, C++, Java and TypeScript; C# and C++ inline only a function whose body is one returned expression.

## The same expression is in many places

**When**: you want one place to change it.

If its value stays the same between the places, one variable is enough:

**Before**:

```python
if width * height > 10:
    return "big: " + str(width * height)
return str(width * height)
```

**After**:

```python
size = width * height
if size > 10:
    return "big: " + str(size)
return str(size)
```

1. [Extract Variable](extract-variable.md) with [`allOccurrences`](extract-variable.md#all-occurrences), or with some of the other places as `additionalOccurrences`.

If the value changes in between, a function is needed, which each place calls with the values of that moment:

**Before**:

```python
first = width * height
width = width * 2
second = width * height
```

**After**:

```python
area = lambda width, height: width * height
first = area(width, height)
width = width * 2
second = area(width, height)
```

1. [Extract IIFE](extract-iife.md) with [`allOccurrences`](extract-iife.md#all-occurrences) and the name of the function.
   The refusal of Extract Variable suggests it when it works.

For a literal, use [Extract Constant](extract-constant.md).

**May be refused**: Extract Variable for several places of anything but a literal or a name that nothing rebinds needs `allowFewerEvaluations`, also for `width * height`, since an operator can run any code.
Extract IIFE does not need it.

**Missing**: `allOccurrences` in C#, C++, Java and TypeScript.
Until then: Extract Variable with `additionalOccurrences`, which TypeScript and C++ lack, and C# for Extract Variable.

## One variable means different things

**When**: a `temp` or `result` is assigned again for another purpose, and an extraction is refused or returns too much because of it.

**Before**:

```python
temp = sum(prices)
lines = [f"Total: {temp}"]
temp = max(prices)
lines.append(f"Highest: {temp}")
```

**After**:

```python
total = sum(prices)
lines = [f"Total: {total}"]
highest = max(prices)
lines.append(f"Highest: {highest}")
```

1. [Split Variable](split-variable.md) on the second assignment, with a name for what it means.
1. [Rename](rename.md) the first.
1. [Extract Method](extract-method.md) on one of the parts, which now share no variable.

**May be refused**: Split Variable refuses when the old value may still reach a later read, such as after an assignment in only one branch.

**Missing**: Split Variable in C#, C++, Java and TypeScript.

## Code reads a global of a framework

**When**: a test cannot set what the code reads, such as Flask's `request`, but could pass an object of its own.

**Before**:

```python
def handler():
    cost = 35
    if request.args["age"] < 6:
        cost = 0
    if request.args["kind"] == "night":
        cost = 19
    return {"cost": cost}
```

**After**:

```python
def cost_of(current, cost):
    if current.args["age"] < 6:
        cost = 0
    if current.args["kind"] == "night":
        cost = 19
    return cost

def handler():
    cost = 35
    current = request
    cost = cost_of(current, cost)
    return {"cost": cost}
```

1. [Extract Variable](extract-variable.md) on a read of the global, with [`allOccurrences`](extract-variable.md#all-occurrences).
1. [Extract Method](extract-method.md) on the statements after the new variable, which becomes a parameter.

**May be refused**: when something may set the global again.
Do each function separately.

**Missing**: `allOccurrences` in every language but Python, and `additionalOccurrences` for Extract Variable in C#, C++ and TypeScript.

## A method mixes a calculation about its object with other work

**When**: the calculation deserves a name and a test, and belongs to the object.

**Before**:

```python
class Order:
    def receipt(self, name):
        total = sum(self.prices) + 2
        return name + ": " + str(total)
```

**After**:

```python
class Order:
    def receipt(self, name):
        total = self.total_of()
        return name + ": " + str(total)

    def total_of(self):
        return sum(self.prices) + 2
```

1. [Extract Method](extract-method.md) on the calculation.
1. In Python, the new function is outside the class: [Convert to Instance Method](convert-to-instance-method.md) with `self` as the receiver.
1. If the calculation is about another object, [Make Method Static](make-method-static.md) where the tool wrote an instance method, and then Convert Static Method to Instance Method with that object as the receiver.

**May be refused**: in Python, only a call that passes `self` can be converted, so the last step does not work there, and a class that is also used as a value needs `allowOpenClass`.
