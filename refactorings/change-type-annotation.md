# Change Type Annotation

Give a parameter, a returned value, a variable or an attribute another type than the one it has, in a language where the program runs the same with either (Python).
Usually the old type is too wide, such as `Any`, or incomplete, such as `dict`.

[Add Type Annotation](add-type-annotation.md) refuses what has a type already, so without this refactoring the old type must be removed by hand first, and a type checker rejects the program until the new one is there.

The caller gives the type.
The tool proves that changing it does not change what the program does.
**It makes no claim that the type is right**: that is the job of a type checker, such as mypy, which should run afterwards.

## Input

The same as for [Add Type Annotation](add-type-annotation.md#input), except that:

- What gets a type must have one.
- `type` or `types` is needed: the tool never derives the new type from the old one, or from the code.

## Generated form

### Before

```python
class Order:
    def total(self, price: Any, tax: float = 0.25) -> Any:
        lines: list = []
```

### After

With the cursor on `total` and the types `price: float` and `return: float`, then with the cursor on `lines` and the type `list[Line]`.

```python
class Order:
    def total(self, price: float, tax: float = 0.25) -> float:
        lines: list[Line] = []
```

Only the text of the type changes.
An import that the old type needed stays, also when nothing uses it any more: Remove Unused Import can remove it.

## Safety argument

*What changes:* the program has another annotation in the same place.
The [four points of Add Type Annotation](add-type-annotation.md#safety-argument) hold for the new type.
For the old one:

1. *It is no longer evaluated.*
   Where Python evaluates it, it must be a type that Add Type Annotation would accept there, so that evaluating it certainly had no effect and did not fail.
   Otherwise the program could lose an effect, or go on where it stopped before.
1. *It is no longer read.*
   What could read the new type could read the old one, so the same check covers both.
1. *Its names are no longer used.*
   A name in it that belongs to a function around it can decide which variables are shared with the function, so only names of the module and built-ins are accepted, also where the type is not evaluated.
   The same holds for `:=`, `yield` and `await`, which can make a variable or change what the function is.

*Assumptions:* those of [Add Type Annotation](add-type-annotation.md#safety-argument).

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads), [H-7](../behavior-change-hazards.md#h-7-order-and-count) (the old type is not evaluated any more), [H-15](../behavior-change-hazards.md#h-15-failure) and [H-18](../behavior-change-hazards.md#h-18-attributes-and-markers-tied-to-a-declaration).

## Preconditions (refuse otherwise)

- The cursor is on something that has an annotation.
  Where there is none, the refusal suggests Add Type Annotation.
- The new type is another one than the old.
- There is no comment inside the old type, since it would be lost.
- The [preconditions of Add Type Annotation](add-type-annotation.md#preconditions-refuse-otherwise) for the new type.
- What the [safety argument](#safety-argument) needs of the old type is certain.

## Inverse

Itself, with the old type.
It can be refused, since an old type may be one that the tool does not write, such as one on several lines.

## Edge cases that must be handled (tests required)

- An old type that calls something, that fails, or that uses `:=`, evaluated by the program's Python version (refused).
- An old type that names a variable of a function around it (refused).
- A quoted old type, and one with `from __future__ import annotations`, that names something that does not exist (accepted).
- An old type on several lines, with and without a comment in it, in parentheses, and right before `=` or `:`.
- `x: int = 0`, `self.x: int = 0` and `x: int` without a value in a function, the last of which still makes `x` a local variable.
- A variable in the body of a dataclass and of a plain class (refused, but for the plain class).
- A method given to `singledispatchmethod`, and a function whose annotations the workspace reads (refused).
- Several types of one function, where one parameter has no type yet (refused).
