# Add Type Annotation

Write down the type of a parameter, a returned value, a variable or an attribute, in a language where the program runs the same without it (Python).

The caller gives the type.
The tool proves that adding it does not change what the program does.
**It makes no claim that the type is right**: that is the job of a type checker, such as mypy, which should run afterwards.

## Input

- A cursor on the name of a function in its `def`, on a parameter, or on the target of an assignment: a name, or an attribute such as `self.count`.
- `type` (optional): the type of what the cursor is on.
  On the name of a function, that is the type of the returned value.
- `types` (optional, instead of `type`): several types of one function, by the names of the parameters, with `return` for the returned value.
- `typeImports` (optional): import statements that the types need, such as `from shop import Order`.

Without a type, on the name of a function, the tool adds `-> None` when that is certain from the code: nothing is ever returned but `None`, the function is no generator, and its body does more than raise or `pass`.
It never guesses another type.

## Generated form

### Before

```python
class Order:
    def total(self, price, tax=0.25):
        lines = []
```

### After

With the cursor on `total` and the types `price: float`, `tax: float` and `return: float`, then with the cursor on `lines` and the type `list[Line]`.

```python
class Order:
    def total(self, price: float, tax: float = 0.25) -> float:
        lines: list[Line] = []
```

An import that is needed only for the type is written where it never runs:

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shop import Line
```

An existing block of that kind gets the import instead.
The tool never adds `from __future__ import annotations`: that changes every other annotation in the file.

## Safety argument

*What changes:* the program has an annotation that it did not have.
That can be seen in four ways, and each must be ruled out.

1. *The annotation is evaluated.*
   Python 3.13 and older evaluate those of a function when its `def` runs, and those of a variable in a module or class when the assignment runs, unless the file has `from __future__ import annotations`.
   Then the type must be known to evaluate on [the project's Python version](../correctness-and-refusal-principles.md#language-versions) without running code of the program: made of built-in and standard types, and classes that are certainly defined before.
   For the names in it, only what the module itself shows counts: one statement that always runs binds the name before, and nothing there, such as `del`, unbinds it (see the assumptions).
   Annotations of variables and attributes in the body of a function are never evaluated.
1. *The annotation is read.*
   `typing.get_type_hints`, `inspect.signature`, `singledispatch`, a decorator, or a framework may choose what to do by it.
   Either nothing in the workspace can read annotations, or the function is visibly only called, so that nobody has it to read them from.
   Code that gets the function by a name that it computes, by `eval`, or through a frame is not looked for (see the assumptions).
1. *The variable means something else.*
   An annotated variable in the body of a class is a field to `@dataclass`, `NamedTuple`, `Enum` helpers, attrs, pydantic and others.
   There is no list of such frameworks: only a class for which the plain `type` is certainly the only one to see the body is accepted.
1. *The names mean something else.*
   A type is made only of names of the module and built-ins, so no variable of a function around it becomes shared.
   An import that never runs binds nothing, so its names must be new in the file.

*Assumptions:* these are [limitations](../limitations.md#reflection-and-dynamic-access):

- Code outside the workspace that reads annotations, such as a documentation generator or a web framework that is given the module.
- Code that finds the function by a name that it computes, by `eval`, or through a frame, and reads its annotations, such as `inspect.signature(getattr(order, name))`.
  Both kinds of code can be in one workspace without meeting, and refusing for that refused all of 30 places in the source of riktig-py.
- Code that deletes or replaces the name of a type dynamically or from another module, such as `drop.__globals__.pop("Any")` above a `def` that gets the type `Any`.
  The `def` then fails with a `NameError`, but only where Python evaluates annotations.
- Code that replaces a decorator that is known not to read annotations, such as a mark of pytest, by one that reads them.
- Code that lists the names of a module, and so sees the `__annotations__` that its first annotated variable adds.

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (what the names mean), [H-15](../behavior-change-hazards.md#h-15-failure) (evaluating the type fails) and [H-18](../behavior-change-hazards.md#h-18-attributes-and-markers-tied-to-a-declaration) (who reads it).

## Preconditions (refuse otherwise)

- The cursor is on something that can have an annotation: not a parameter of a lambda, a variable of a loop, `with`, `except` or comprehension, one of several targets, a target of `+=` or `:=`, or a variable that is `global` or `nonlocal` there.
- It has none yet.
- The type is one expression of names, attributes, subscripts, `|`, literals and quoted types, and each name in it is known in the module.
- What the [safety argument](#safety-argument) needs is certain.

The refusal says which of these fails, and suggests to quote the type where only its evaluation is the problem.

## Inverse

Remove Type Annotation, which is not specified yet.

## Edge cases that must be handled (tests required)

- `int | None` and `list[int]` evaluated on a Python that is too old for them, a class that is defined further down, and an import that comes later (refused, and accepted when quoted or with the future import).
- A function given to `singledispatch`'s `register`, to an unknown decorator or as an argument, with something in the workspace that reads annotations (refused).
- A variable in the body of a dataclass, a `NamedTuple`, an `Enum`, a `Protocol`, a class with an unknown base or metaclass, and a plain class whose subclass is a dataclass (refused, but for the plain class alone).
- A local, a `global` name, and `a = b = 1`.
- `return` without a value, `return None`, a generator, a nested function that returns something, a function that only raises, and `async def`, with the type left out.
- Default values with and without spaces, `*args`, `**kwargs`, positional-only and keyword-only parameters, trailing commas, a comment before the parenthesis, and a one-line `def`.
- A type that names a local class or variable, a type parameter, or a name that nobody binds (refused).
- A type import whose name the file already uses, and `typing.TYPE_CHECKING` set by the program (refused).
