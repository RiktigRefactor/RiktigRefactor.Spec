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
- `typeImports` (optional): a list of [import statements that the types need](#imports-that-the-types-need), such as `from shop import Order`.
- `allowAnnotationReaders` (optional, default `false`): the caller vouches that [nothing changes what it does because of the type](#readers-that-the-caller-vouches-for), with the warning `annotation-reader-assumed` at each reader.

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

An existing block of that kind, directly in the module, gets the import instead.
The tool never adds `from __future__ import annotations`: that changes every other annotation in the file.

## Imports that the types need

- The caller names every import; where a name in a type is bound by nothing in the file, the refusal suggests `typeImports`.
- Each is one import statement on one line that says which names it binds: not `import *`, and not `from __future__`.
  Each name that it binds is used by a type.
- An import that the module already has, of the same name from the same place, is left out.
- The tool does not check that the import finds something: that is the job of a type checker.
- `TYPE_CHECKING` must certainly be that of `typing`, and nothing in the workspace may set it, or the import could run.
- Where the file does not have it, `from typing import TYPE_CHECKING` is new code that runs: it loads `typing`, and gives the module a global.
  So the tool refuses where loading `typing` can be seen, and where something may see the global: a star import of the module, code that gets the module as a value, or code that spells the name.

A type that names such an import cannot be evaluated while the program runs:

- Where Python evaluates the type when it runs the statement, the tool refuses, and suggests to quote it.
- With `allowAnnotationReaders`, the warning at each reader says that evaluating the type there fails, since the caller may only have thought of readers that ignore it.
  The same holds for a name that the file already imports only under `if TYPE_CHECKING:`.
- Since Python 3.14, reading the annotations evaluates a type that is not quoted, unless the file has `from __future__ import annotations`.
  Then a reader fails even when it ignores the type, as `inspect.signature` does, so the caller cannot vouch for it: the tool refuses, and suggests to quote the type.

## Readers that the caller vouches for

Much code *could* read annotations and never does, or reads them only to show them: a decorator that logs, or a library that gets an object of the class.
The tool cannot tell, so it refuses with `annotations-may-be-read`.
With `allowAnnotationReaders`, the caller says: nothing here changes what it does because of this type.
The tool then goes on, with a warning at each reader that it would have refused for: the same place and the same description.

```text
warning [annotation-reader-assumed] (main.py:3:2): the decorator check may read the annotations of total, and do something else when it has them.
```

**The rule for what stays refused:** a reader that the workspace visibly gives this very function, class or module, and that exists to use its types.
Such a reader certainly does something with the type, so there is nothing to vouch for:

- `functools.singledispatch` and `singledispatchmethod`, and `register` where the workspace uses one of them.
- `typing.get_type_hints`, `get_annotations`, `__annotations__` and `__annotate__` of this function, class or module.
- What makes fields of the variables of a class, in the standard library: `@dataclass`, `NamedTuple` and `TypedDict`.

`inspect.signature` of this very function gives a warning, since most code uses it for the names and default values of the parameters.
So does `get_type_hints` that may get the function in a roundabout way, such as through a parameter, and a framework outside the standard library that makes fields, such as attrs or pydantic.

A method of the same name on an object that the tool does not know counts as this very one.

The option lifts no refusal that is not about readers, such as a type that may fail when it is evaluated.
That includes a type that is evaluated in a class whose metaclass may give its names another meaning, as that of any class from a library may.
Where it is not needed, it changes nothing: there is no warning.
A refusal suggests it only where the refactoring would be accepted with it.
Where the function is given away in one place and several things in the workspace could read annotations, the warning at that place names one of them.
The commit message follows the rules for [results that rely on an `allow…` option](../commit-message-generation.md#results-that-rely-on-an-allow-option).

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
   With `allowAnnotationReaders`, the caller vouches for the readers instead, except for those that [certainly use the types](#readers-that-the-caller-vouches-for).
1. *The variable means something else.*
   An annotated variable in the body of a class is a field to `@dataclass`, `NamedTuple`, `Enum` helpers, attrs, pydantic and others.
   There is no list of such frameworks: only a class for which the plain `type` is certainly the only one to see the body is accepted.
1. *The names mean something else.*
   A type is made only of names of the module and built-ins, so no variable of a function around it becomes shared.
   An import that never runs binds nothing, so its names must be new in the file, and no other file may use them on the module.

*Assumptions:* these are [limitations](../limitations.md#reflection-and-dynamic-access):

- Code outside the workspace that reads annotations, such as a documentation generator or a web framework that is given the module.
- Code that finds the function by a name that it computes, by `eval`, or through a frame, and reads its annotations, such as `inspect.signature(getattr(order, name))`.
  Both kinds of code can be in one workspace without meeting, and refusing for that refused all of 30 places in the source of riktig-py.
- Code that deletes or replaces the name of a type dynamically or from another module, such as `drop.__globals__.pop("Any")` above a `def` that gets the type `Any`.
  The `def` then fails with a `NameError`, but only where Python evaluates annotations.
- Code that replaces a decorator that is known not to read annotations, such as a mark of pytest, by one that reads them.
- Code that lists the names of a module, and so sees the `__annotations__` that its first annotated variable adds, or the `TYPE_CHECKING` that `typeImports` adds.
- With `allowAnnotationReaders`, that no reader with a warning does something else because of the type.

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (what the names mean), [H-15](../behavior-change-hazards.md#h-15-failure) (evaluating the type fails) and [H-18](../behavior-change-hazards.md#h-18-attributes-and-markers-tied-to-a-declaration) (who reads it).

## Preconditions (refuse otherwise)

- The cursor is on something that can have an annotation: not a parameter of a lambda, a variable of a loop, `with`, `except` or comprehension, one of several targets, a target of `+=` or `:=`, or a variable that is `global` or `nonlocal` there.
- It has none yet.
- The type is one expression of names, attributes, subscripts, `|`, literals and quoted types, and each name in it is known in the module.
- What the [safety argument](#safety-argument) needs is certain.
  `allowAnnotationReaders` lifts only that nothing may read the annotation.

The refusal says which of these fails, and suggests to quote the type where only its evaluation is the problem.

## Inverse

Remove Type Annotation, which is not specified yet.

## Edge cases that must be handled (tests required)

- `int | None` and `list[int]` evaluated on a Python that is too old for them, a class that is defined further down, and an import that comes later (refused, and accepted when quoted or with the future import).
- A function given to `singledispatch`'s `register`, to an unknown decorator or as an argument, with something in the workspace that reads annotations (refused).
- With `allowAnnotationReaders`: an unknown decorator, a library that gets the function, and `inspect.signature` of it (accepted, with the warning); several readers (a warning at each); no reader (accepted, without a warning).
- With `allowAnnotationReaders`: `singledispatch`, its `register`, and `get_type_hints` of the function (still refused); a method whose class has a metaclass that answers the names in the type (still refused where the type is evaluated).
- A variable in the body of a dataclass, a `NamedTuple`, an `Enum`, a `Protocol`, a class with an unknown base or metaclass, and a plain class whose subclass is a dataclass (refused, but for the plain class alone).
- A local, a `global` name, and `a = b = 1`.
- `return` without a value, `return None`, a generator, a nested function that returns something, a function that only raises, and `async def`, with the type left out.
- Default values with and without spaces, `*args`, `**kwargs`, positional-only and keyword-only parameters, trailing commas, a comment before the parenthesis, and a one-line `def`.
- A type that names a local class or variable, a type parameter, or a name that nobody binds (refused).
- A type import whose name the file already uses, and `typing.TYPE_CHECKING` set by the program (refused).
- A type import that no type uses, a star import, and several statements in one (refused); one that the file already has (left out).
- An existing `if TYPE_CHECKING:` with an `else`, on one line, or inside something else; `TYPE_CHECKING` imported by another name or through `typing`; and a file without it, with a docstring, a `__future__` import, or nothing at the top.
- A star import that takes the new `TYPE_CHECKING` from the module (refused).
- A type import in a type that Python evaluates, and, since Python 3.14, in one that a vouched-for reader evaluates (refused, and accepted when quoted).
