# Change Type Annotation

Give a parameter, a returned value, a variable or an attribute another type than the one it has, in a language where the program runs the same with either (Python).
Usually the old type is too wide, such as `Any`, or incomplete, such as `dict`.

As for [Add Type Annotation](add-type-annotation.md), the caller gives the type, and the tool proves only that the program does the same, **not that the type is right**.

## Input

The same as for [Add Type Annotation](add-type-annotation.md#input), except that:

- What gets a type must have one.
- `type` or `types` is needed: the tool never derives the new type from the old one, or from the code.
- With [`allowAnnotationReaders`](add-type-annotation.md#readers-that-the-caller-vouches-for), the caller also vouches that nothing changes what it does for lack of the old type.

## Generated form

### Before

```python
class Order:
    def total(self, price: Any, tax: float = 0.25) -> Any:
        lines: list = []
```

### After

With `price: float` and `return: float` on `total`, then `list[Line]` on `lines`:

```python
class Order:
    def total(self, price: float, tax: float = 0.25) -> float:
        lines: list[Line] = []
```

Only the text of the type changes.
An import that the old type needed stays, also when nothing uses it any more.

## Safety argument

*What changes:* the program has another annotation in the same place.
The [four points of Add Type Annotation](add-type-annotation.md#safety-argument) hold for the new type.
For the old one:

1. *It is no longer evaluated.*
   Where Python evaluates it, it must be a type that Add Type Annotation would accept there, so that no effect or failure is lost.
1. *It is no longer read.*
   The check for the new type, or what the caller vouches for, covers both.
1. *Its names are no longer used.*
   Only names of the module and built-ins are accepted, also where the type is not evaluated, since a name of a function around it can decide which variables are shared.
   For the same reason it has no `:=`, `yield` or `await`.

*Assumptions:* those of [Add Type Annotation](add-type-annotation.md#safety-argument), for the old type too: where the program deletes its name dynamically, a `def` that failed can now succeed.

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads), [H-7](../behavior-change-hazards.md#h-7-order-and-count) (the old type is not evaluated any more), [H-15](../behavior-change-hazards.md#h-15-failure) and [H-18](../behavior-change-hazards.md#h-18-attributes-and-markers-tied-to-a-declaration).

## Preconditions (refuse otherwise)

- The cursor is on something that has an annotation; where there is none, the refusal suggests Add Type Annotation.
- The new type is another one than the old.
- There is no comment inside the old type, since it would be lost.
- The [preconditions of Add Type Annotation](add-type-annotation.md#preconditions-refuse-otherwise) for the new type.
- What the [safety argument](#safety-argument) needs of the old type is certain (`old-type-not-certain`).

## Inverse

Itself, with the old type.
It can be refused, since an old type may be one that the tool does not write, such as one on several lines.

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- An old type that calls something, that fails, or that uses `:=`, evaluated by the program's Python version (refused, also with `allowAnnotationReaders`).
- A quoted old type, and one with `from __future__ import annotations`, that names something that does not exist (accepted).
- An old type on several lines, with and without a comment in it, in parentheses, and right before `=` or `:`.
- `x: int = 0`, `self.x: int = 0` and `x: int` without a value in a function, the last of which still makes `x` a local variable.
- A variable in the body of a dataclass and of a plain class (refused, but for the plain class).
- A method given to `singledispatchmethod`, and a function whose annotations the workspace reads (refused).
- Several types of one function, where one parameter has no type yet (refused).
- With `allowAnnotationReaders`: an unknown decorator, and a variable of a class with an unknown base class (accepted, with the warning); no reader (no warning); a method given to `singledispatchmethod`, a field of a dataclass, a `NamedTuple` or a `TypedDict`, and `get_type_hints` of the function (still refused).

## Trial

Tried with riktig-py on 2026-12-28, on [10 real places](../hardening.md#before-building-10-real-places), 56 more in eight of the same projects, and 38 lines of RiktigRefactor.Python2.

| | Job done of the 10 | Accepted of the 56 | Accepted of the 38 |
| --- | --- | --- | --- |
| Without the option | 3 | 25 | 33 |
| With `allowAnnotationReaders` everywhere | 6 | 44 | 35 |

Most refusals are `annotations-may-be-read`, which the option lifts; most of the rest are `old-type-not-certain`.
The caller made every decision about the types.
