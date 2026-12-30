# Add Override Marker

Put the language's marker on a method that certainly overrides one of a base class: Python `@override`, Java `@Override`, and `override` in TypeScript and C++.

From then on, the compiler or the type checker reports an error when the base method is renamed or removed, and some can ask for the marker on every override, such as mypy with `explicit-override`.

C# has no such refactoring: there, `override` decides which method a call reaches, so adding it changes behavior.

The tool proves two things: that the program runs the same, and that the marker is true.
A method that overrides nothing never gets one.

## Input

- A cursor on the name of a method where it is defined, or on the name of a class where it is defined.
  With a class, every method that is directly in it and overrides something gets the marker, or the tool refuses.
- `overrideImport` (optional, Python): the import statement that gives the file the marker, where it has none, such as `from shop._override import override`.

## Generated form

### Before

```python
class Rounded(Price):
    @property
    def total(self):
        return round(self.amount)
```

### After

```python
from shop._override import override


class Rounded(Price):
    @property
    @override
    def total(self):
        return round(self.amount)
```

- Python: on a line of its own directly above `def`, below every other decorator.
  There the marker gets a plain function, whatever the other decorators make of it.
  mypy, pyright, pyrefly and ty all accept it there; pyright rejects it above `@property`.
- Java: `@Override` on a line of its own above the method, after its other annotations.
- TypeScript: after `public`, `protected`, `static` and `abstract`, and before `readonly` and `async`, as the compiler requires.
- C++: after the declarator in the class, where `final` may follow, and never on a definition outside the class.

## What counts as overriding

A base class, direct or not, has a member of that name.
In Java and C++ the signature decides too, and in C++ the base function must be `virtual`.

**In Python the source decides, and not what the program could do to it.**
`class Rounded(Price)` with `from shop import Price` means the class that `shop` defines, although a test could replace `shop.Price` while the program runs.
The marker says to a reader and a type checker what the source says, and a replaced base class does not change what the marker does.
Asking for proof that nothing replaces the base would refuse most places, and protect nothing.

The base member is found in:

- The workspace: a `def`, a class or an assignment in the body of the base class, such as `indent = invalid_input`.
- The standard library: what the class has in the project's Python version.
  `object` counts, so `__repr__` and `__eq__` get the marker, as type checkers ask for it.
- `visit_Name` and the like, in a subclass of `ast.NodeVisitor` or `ast.NodeTransformer`, where `ast` has a node class of that name.
  At run time the base class has no such method, but it documents the name and calls it, and type checkers declare it and ask for the marker.
  So the marker tells a reader the truth: the base class decides this name.
  `visit_Nmae` is refused.

Everything else is refused, also what only the declarations of a type checker know, such as `read` of `io.IOBase`.
A base class of a third party is refused, because the tool does not read installed packages.
There is no option to vouch for one: such places are few, and by hand they need only one line, which a type checker then verifies.

## Where Python's marker comes from

`typing.override` is new in Python 3.12, and importing it fails on older versions.
A decorator runs, so it can't be imported under `if TYPE_CHECKING:` as [an import for a type](add-type-annotation.md#imports-that-the-types-need) can.
In this order:

1. The file has a marker already: a name that is certainly bound above the class, and [certainly a marker](#what-is-a-marker).
   The tool uses it, also as `typing.override` after `import typing`.
1. `overrideImport` is given: the tool adds that import after the ones at the top of the file.
   It is one import statement on one line, not `import *`, that binds one name, which is new in the file.
   As for `typeImports`, no other file may use that name on the module or get it from a star import and use it.
   But code that gets the module as a value is no reason to refuse, since it [could only list one more name](../limitations.md#reflection-and-dynamic-access).
   The module must be one of the workspace, and running it must have no effect.
1. Every Python version that the project accepts, such as by `requires-python`, is 3.12 or later: the tool adds `from typing import override`.
1. Otherwise it refuses, and suggests the module below and `overrideImport`.

The tool never creates the module: it is needed once in a project, and where it goes is a choice of the project.

### What is a marker

`override` of `typing` or `typing_extensions`, or a name of a module of the workspace that each branch binds to one of these or to a function that only returns its argument.
At least one branch has the real one, since type checkers recognize no other.

This module works on every version of Python, without a dependency:

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import override as override
else:

    def override(method):
        return method
```

Type checkers bring the declarations of `typing_extensions` along, so it need not be installed.
With `from typing import override` in the first branch, they recognize the marker only when they check for Python 3.12 or later.

`try: from typing import override` with `except ImportError:`, and `if sys.version_info >= (3, 12):`, are recognized too.
The tool adds an import of a module with `typing_extensions` in a branch that runs only where the file has already loaded that module, because the package may be missing.

## Safety argument

### Python

*What changes:* one more decorator runs when the class is made, and perhaps one more import when the module is loaded.

1. *The decorator gives the same function back.*
   `typing.override` tries to set `__override__ = True` on its argument and returns it; a fallback only returns it.
   Directly above `def` the argument is a new plain function, for which setting an attribute runs no code and cannot fail.
   Above another decorator it could be any object, whose `__setattr__` could do something or raise.
1. *The name means the marker.*
   It is certainly bound before the class, nothing in the class or a function around it binds the name, and no metaclass that the source shows has a `__prepare__` that could answer it.
1. *The import does nothing else*, by the [rules above](#where-pythons-marker-comes-from), and its name is new in the file.
1. *Nobody reads the attribute.*
   Refused where the workspace spells `__override__`.

*Assumptions:* these are [limitations](../limitations.md#reflection-and-dynamic-access):

- Code outside the workspace that reads `__override__`, or code that copies or lists all attributes of a function.
- Code that replaces the marker, a base class or a metaclass while the program runs.
- Code that lists the names of the module, and so sees the import.

### Java

`@Override` has the retention `SOURCE`: the compiler checks it and leaves it out, so the class file is the same.
It is a compile error on a method that overrides nothing, on a static method and on a constructor.
Implementing a method of an interface counts, and so does the accessor of a record component.

### TypeScript

The compiler checks `override` and leaves it out, so the JavaScript is the same.
It is a compile error in a class without `extends`, also for a method of an interface that the class implements, and where the base class is of type `any`.

### C++

`override` changes neither which function overrides which nor the generated code.
It is a compile error on a function that is not virtual, or that overrides nothing.
It must be right in every translation unit and every instantiation, so a class with a base that depends on a template parameter is refused.

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (what `override` or `Override` means there), [H-3](../behavior-change-hazards.md#h-3-relationships-that-no-reference-names) (that it overrides), [H-14](../behavior-change-hazards.md#h-14-initialization-of-the-types-or-modules-involved) and [H-15](../behavior-change-hazards.md#h-15-failure) (the import, in Python), [H-18](../behavior-change-hazards.md#h-18-attributes-and-markers-tied-to-a-declaration) (who reads the marker) and [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (C++ and its preprocessor).

## Preconditions (refuse otherwise)

| Refusal | When |
| --- | --- |
| `not-a-method` | The cursor is not on the name of a method or a class where it is defined. |
| `already-marked` | The method has the marker, or no method of the class lacks it. |
| `overrides-nothing` | All base classes are known, and none has the member; with a class, no method overrides anything. |
| `base-not-known` | A base class is of a third party or not certain, and the known ones don't have the member. With a class, for any of its methods. |
| `override-not-supported` | A constructor (Python `__init__` and `__new__`), a private name (Python `__name`, TypeScript `#name`), a Python property with a setter or deleter, or a declaration with `@overload`. |
| `marker-not-available` | The file has no marker, and the tool can't add an import of one. |
| `marker-not-certain` | The name of the marker may mean something else there, or `overrideImport` is not one that the tool can prove harmless. |
| `marker-may-be-read` | The workspace spells `__override__` (Python). |

- For `@overload`, the implementation gets the marker, and not the declarations: type checkers reject it there.
- A Python property with a setter is refused because no place satisfies every type checker: mypy 2.5 reports a missing marker wherever it is.
- With a class, methods that certainly override nothing, constructors and private names stay as they are, and any other refusal stops the whole change.

The tool does not run a type checker, and an implementation in Python does not need one.

## Inverse

Remove Override Marker, which is not specified yet.

## Edge cases that must be handled (tests required)

- Python: a method below `@property`, `@classmethod`, `@staticmethod`, `@abstractmethod`, a decorator of the project, and one that returns an object whose `__setattr__` raises.
- Python: a class that binds the name `override`, a function around the class that does, and a metaclass with `__prepare__` (refused).
- Python: each form of [marker](#what-is-a-marker), a fallback that does something else (refused), and a name that is a marker in one branch only (refused).
- Python: `requires-python` of 3.11 and of 3.12, without an import (the first refused).
- Python: a marker module that prints, or that imports the file itself (refused).
- Python: a base member that is an assignment, one that only a class further up has, and one that a base class only annotates, such as `total: int` (refused).
- Python: `visit_Name`, `visit_Nmae`, and `visit_Name` in a class that is no visitor.
- Python: a class with a base of a third party and one of the workspace that has the member (accepted, unless the metaclass is not known).
- Java: a method of an interface, a record accessor, a static method with the same signature, an overload with other parameter types, and a class in the package that is called `Override`.
- TypeScript: `implements` without `extends`, a base of type `any`, a computed name, and the order of the modifiers.
- C++: a base function that is not virtual or differs in `const`, a destructor, a definition outside the class, a trailing return type, a macro called `override`, and a base that depends on a template parameter.

## Trial before building

The [10 real places](../hardening.md#before-building-10-real-places) were tried on 2026-12-30, in Python, by hand.
They were chosen at random among the 1427 overrides without a marker that mypy finds in ten projects; two of these, humanize and ApprovalTests.Python, have none.
The pull request has the places and how to repeat it.

- mypy accepted all 10 markers, and reported nothing new.
- The tool would do 6 of the 10 in the projects as they are, once each has a marker module.
  The other 4 are in docutils, whose repository also holds Python 2 files, so that the tool can't load it; given only the directory of the package, it would do them too.
- A prototype of the preconditions accepts 1317 of the 1427, again given a marker module and directories that load.

What the page rests on:

- **The import is the hard part, and not the marker.**
  None of the ten projects can import `override` from `typing` on the oldest Python that it accepts.
  The one that already uses the marker everywhere, ApprovalTests.Python, depends on `typing_extensions` for it.
  The overrides are in 295 files, which all need the import, so the tool adds it.
- **A module that is used as a value must not stop the import.**
  In sqlfluff, scrapy and toolz the prototype finds that for every file, so refusing for it, as `typeImports` does for `TYPE_CHECKING`, would leave none of the 6 places.
- **What the source says is enough for the base.**
  When the tool had to prove that nothing replaces a base or a metaclass at run time, the prototype accepted 427 of the 1427, and none of the 54 in riktig-py.
- **Visitors are worth a rule.**
  39 of the 54 in riktig-py are `visit_…` methods that `ast.NodeVisitor` doesn't have at run time.
  Only 4 other places have a base method that nothing but the type checker's declarations know.
- **Third parties are not worth an option.**
  In 61 places a base class is of a third party or not certain.
- **A class at a time, and not a file.**
  405 of the 622 classes have one such method, but 53 classes have five or more, and 584 of the 1427 between them.
  The prototype accepts all of them in 565 classes, none in 54, and only some in 3, so all or nothing costs little.
- **Other decorators are rare**: 102 of the 1427 methods have one.
- 31 of the 1427 are in a stub file, which the tool does not change.
