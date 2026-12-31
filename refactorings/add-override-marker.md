# Add Override Marker

Put the language's marker on a method that certainly overrides one of a base class: Python `@override`, Java `@Override`, and `override` in TypeScript and C++.
The tool proves that the program runs the same, and that the marker is true.

Not for C#: there, `override` decides which method a call reaches, so adding it changes behavior.

## Input

- A cursor on the name of a method or a class, where it is defined.
  With a class, every method that is directly in it and overrides something gets the marker, or the tool refuses.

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
from typing import override


class Rounded(Price):
    @property
    @override
    def total(self):
        return round(self.amount)
```

- Python: on a line of its own directly above `def`, below every other decorator (pyright rejects it above `@property`).
- Java: `@Override` on a line of its own above the method, after its other annotations.
- TypeScript: after `public`, `protected`, `static` and `abstract`, and before `readonly` and `async`.
- C++: after the declarator in the class, where `final` may follow; never on a definition outside the class.

## What counts as overriding

A base class, direct or not, has a member of that name.
In Java and C++ the signature decides too, and in C++ the base function must be `virtual`.

In Python the source decides, not what the program could do to it: that a test could replace `shop.Price` is no reason to refuse.
The base member is found in:

- The workspace: a `def`, a class or an assignment in the body of the base class, such as `indent = invalid_input`.
- The standard library: what the class has in the project's Python version.
  `object` counts, so `__repr__` and `__eq__` get the marker.
- `visit_Name` and the like, in a subclass of `ast.NodeVisitor` or `ast.NodeTransformer`, where `ast` has a node class of that name in the project's Python version, and nodes of just that class.
  The base class has no such method at run time, but it documents and calls the name.
  `visit_Nmae` is refused, and so is `visit_expr`, since every node is of a more specific class.

Not certain, so refused:

- A base class with a decorator, unless it is one of the standard library that keeps the members, such as `@dataclass`.
- A base class with a subscript, such as `Price[int]`, unless the workspace gives it no `__class_getitem__`, and its metaclass no `__getitem__`.
- A member that the base class binds only under a condition, or deletes again.
- What only the declarations of a type checker know, such as `read` of `io.IOBase`.
- A base class of a third party: the tool does not read installed packages.
  There is no option to vouch for one.

## Where Python's marker comes from

`typing.override` is new in Python 3.12.
A decorator runs, so it can't be imported under `if TYPE_CHECKING:` as [an import for a type](add-type-annotation.md#imports-that-the-types-need) can.
In this order:

1. The file has a marker already: a name that is certainly bound above the class, and [certainly a marker](#what-is-a-marker).
   Also as `typing.override` after `import typing`, where the rule for `typing` holds.
1. The other files of the project that import a marker all import [the same one](#the-same-import-as-in-the-other-files), and that import certainly works in this file too: the tool adds it.
1. Every Python version that the project declares to accept, such as by `requires-python`, is 3.12 or later: the tool adds `from typing import override`.
   - For a project that declares none, the version that is checked counts, unless another file shows that older versions matter: it imports a marker from anywhere but `typing` (also as `typing_extensions.override`), imports the marker in a branch or a function, or has a fallback that it uses.
   - Versions that the build computes, as with `dynamic = ["requires-python"]`, are declared but not known, so this rule does not apply.
1. The project declares that it always needs `typing_extensions`, with 4.4 or later as the lowest version: the tool adds `from typing_extensions import override`.
   - Being installed is not enough.
   - A dependency with a condition, such as `python_version < "3.13"`, counts only when it holds on every version that the project accepts.
     One for tests or another extra never counts.
   - One that is computed, or in a form that the tool does not read, does not count.
1. Otherwise it refuses, says why not each of these, and shows the [module](#what-is-a-marker) and the import to add to the file by hand.
   In a package, one file is enough: then the second rule finds it.
   The tool never creates the module, since its place is the project's choice.

The import goes after the ones at the top of the file, and `override` must be a new name there.
As for `typeImports`, no other file may use that name on the module or get it from a star import and use it, and no code may spell it where it looks for a name, as in `getattr(prices, "override", None)`.
Code that gets the module as a value is [no reason to refuse](../limitations.md#listing-members).

### The same import as in the other files

The other files show only what the project prefers; the tool proves apart from them that the import works in this one.
So any file can show the preference, also a test or a script.

- *The same* means the same module, the same name in it, and the same name in the file.
  `from ._override import override` and `from shop._override import override` are the same when they mean the same module.
  With `import override as overrides` everywhere, the tool writes that too.
- Only imports directly in a module count, not one under a condition such as `if TYPE_CHECKING:`, in a `try` or in a function.
- A module that gives its marker to other files is not counted itself.
- When the files do not agree, this rule says nothing, and the next ones decide; there is no majority.
- From `typing` or `typing_extensions`, the tool adds the import only where the rule for that one holds.

From a module of the workspace, all of these must hold:

1. *The module only defines the marker*, on every version that the project accepts.
   It has nothing but imports of `sys`, `typing` and `typing_extensions`, functions that only return their argument, type variables, `__all__`, and branches for `TYPE_CHECKING`, `sys.version_info` or `except ImportError`.
   Where it needs `typing_extensions`, the project declares it for those versions.
1. *Whoever has the file has the module.*
   The package that holds the module also holds the file, or the file imports something from it at its top.
   So `shop` never gets the marker of `shop.tests`, but what the package's `__init__` does doesn't matter.
   - A module in no package only serves files next to it that run together with others there, and only where the project has no file that says what is installed, such as `pyproject.toml`.
1. *The import finds it, however the file is run.*
   - The imports at the top of the file already need the same package or as many dots, or some file imports this one, and all do so by its full name or a relative one.
   - A file that may run as a script needs the first of these: one with a main guard or `#!`, or whose name a string of the workspace has, as in `subprocess.run([sys.executable, "shop/report.py"])`.
   - Refused where code names `__path__`.
1. *Nobody sees that the module is loaded*, which sets it as an attribute of its package.
   Refused where code may read that attribute, where the package binds the name itself or a star import would take it, and where code looks for the module in `sys.modules`.

The import is relative when every file of that package that has it writes it so, and otherwise has the full name.
Where that form is not certain to work in this file, the tool writes the other; where neither is, this rule does not apply.

### What is a marker

`override` of `typing` or `typing_extensions`, or a name of a module of the workspace that each branch binds to one of these or to a function that only returns its argument.
At least one branch has the real one, since type checkers recognize no other.
`try: from typing import override` with `except ImportError:`, and `if sys.version_info >= (3, 12):`, are recognized too.

This module works on every version of Python, without a dependency, since type checkers bring the declarations of `typing_extensions` along:

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import override as override
else:

    def override(method):
        return method
```

With `from typing import override` in the first branch, type checkers recognize the marker only when they check for Python 3.12 or later.
mypy accepts this module since version 1.5.

## Safety argument

### Python

*What changes:* one more decorator runs when the class is made, and perhaps one more import when the module is loaded.

1. *The decorator gives the same function back.*
   Its argument is a new plain function, so setting `__override__` cannot fail.
1. *The name means the marker.*
   It is certainly bound before the class, nothing in the class or a function around it binds the name, and no metaclass that the source shows has a `__prepare__` that could answer it.
1. *The import does nothing else*, and works, by the [rules above](#where-pythons-marker-comes-from).
   Refused where loading the modules could be seen:
   - a file of the workspace has the name of the module, or of one that it loads in turn, and is first on the import path, such as a `reprlib.py` next to the program;
   - code looks in `sys.modules` for a module of the standard library, also under another name of that dictionary;
   - code uses a submodule such as `collections.abc` that nothing else certainly loads.
1. *Nobody reads the attribute.*
   Refused where the workspace spells `__override__`.

*Assumptions:* these are [limitations](../limitations.md#reflection-and-dynamic-access):

- Code outside the workspace that reads `__override__`, or code that copies or lists all attributes of a function.
- Code that replaces the marker, a base class or a metaclass while the program runs, and a metaclass that leaves out a member or a base class.
- Code that lists the names of the module, or of the package that holds the marker's module.
- A build that leaves a single module out of its package, and code that runs a file of a package by its path, which nothing in the workspace shows.

### Java

The compiler checks `@Override` and leaves it out of the class file.
It is a compile error on a method that overrides nothing, on a static method and on a constructor.
Implementing a method of an interface counts, and so does the accessor of a record component.

### TypeScript

The compiler checks `override` and leaves it out.
It is a compile error in a class without `extends`, also for a method of an interface that the class implements, and where the base class is of type `any`.

### C++

`override` changes neither which function overrides which nor the generated code.
It is a compile error on a function that is not virtual, or that overrides nothing.
It must be right in [every translation unit](../correctness-and-refusal-principles.md#code-that-is-compiled-more-than-once) and every instantiation, so a class with a base that depends on a template parameter is refused.

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (what the marker's name means), [H-3](../behavior-change-hazards.md#h-3-relationships-that-no-reference-names) (that it overrides), [H-14](../behavior-change-hazards.md#h-14-initialization-of-the-types-or-modules-involved) and [H-15](../behavior-change-hazards.md#h-15-failure) (the import, in Python), [H-18](../behavior-change-hazards.md#h-18-attributes-and-markers-tied-to-a-declaration) (who reads the marker) and [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (C++).

## Preconditions (refuse otherwise)

| Refusal | When |
| --- | --- |
| `not-a-method` | The cursor is not on the name of a method or a class where it is defined. |
| `already-marked` | The method has the marker, or no method of the class lacks it. |
| `overrides-nothing` | All base classes are known, and none has the member; with a class, no method overrides anything. |
| `base-not-known` | A base class is of a third party or not certain, and the known ones don't have the member. With a class, for any of its methods. |
| `override-not-supported` | A constructor (Python `__init__` and `__new__`), a private name (Python `__name`, TypeScript `#name`), a Python property with a setter or deleter (no place satisfies every type checker), a declaration with `@overload`, or a Python method that the body of its class deletes again. |
| `marker-not-available` | The file has no marker, and neither the other files nor what the project declares give an import of one that certainly works. |
| `marker-not-certain` | The name of the marker may mean something else there, or the import of it may do something else or bind a name that is not new. |
| `marker-may-be-read` | The workspace spells `__override__` (Python). |

- For `@overload`, the implementation gets the marker, not the declarations.
- With a class, methods that certainly override nothing, constructors, private names and declarations with `@overload` stay as they are, and any other refusal stops the whole change.

The tool does not run a type checker.

## Inverse

Remove Override Marker, which is not specified yet.

## Edge cases that must be handled (tests required)

Python:

- A method below `@property`, `@classmethod`, `@staticmethod`, `@abstractmethod`, a decorator of the project, and one that returns an object whose `__setattr__` raises.
- Refused for the name: the class or a function around it binds `override`, or a metaclass has `__prepare__`, also one that it gets by an assignment.
- Each form of [marker](#what-is-a-marker); a fallback that does something else, and a name that is a marker in one branch only (refused).
- Without a marker in the file:
  - `requires-python` of 3.11 (refused, also when the version that is checked is newer), 3.12, none, and `dynamic` (refused);
  - no declared version, and another file with a fallback for `ImportError` that it uses, or with `typing_extensions.override` (refused);
  - `typing_extensions` with a lowest version of 4.4 (accepted), and of 4.3, without one, with a condition, and as an extra (refused).
- Other files that import a marker of the workspace: by the full name, by a relative one from another package, by another name, only under `if TYPE_CHECKING:`, and before `typing` on 3.12 (accepted).
- Other files that import different markers, and only tests that import `typing_extensions` (refused before 3.12, and where the project declares no version).
- Refused markers of the workspace:
  - for a script of its package, a module that a script imports by its short name, a file that another one imports and that code also runs by its path, and a file outside that package that imports nothing from it;
  - one of `shop.tests` for `shop`, and one in no package where a project file says what is installed;
  - one whose module does something else, imports the file, or fails on a version that the project accepts;
  - one whose package binds the name of the module or changes its `__path__` (accepted when its `__init__` only does something else), or where code asks whether the module is loaded.
- Code that asks whether `typing` is in `sys.modules`, also under another name of the dictionary, code for `exec` that names the import, and a file next to the program with the name of a module that `typing` loads (refused).
- A base member that is an assignment, one that only a class further up has, and one that a base class only annotates, such as `total: int` (refused).
- `visit_Name`, `visit_Nmae`, and `visit_Name` in a class that is no visitor.
- A class with a base of a third party and one of the workspace that has the member (accepted; refused with `metaclass=` something that is not known).

Other languages:

- Java: a method of an interface, a record accessor, a static method with the same signature, an overload with other parameter types, and a class in the package that is called `Override`.
- TypeScript: `implements` without `extends`, a base of type `any`, a computed name, and the order of the modifiers.
- C++: a base function that is not virtual or differs in `const`, a destructor, a definition outside the class, a trailing return type, a macro called `override`, and a base that depends on a template parameter.

## Trial

Tried in Python on 2026-12-30, on the 1427 overrides without a marker that mypy finds in ten projects, 10 of them by hand.

- As the projects are, the tool does none: they accept a Python before 3.12, and don't always need `typing_extensions`.
- Once one file of each project imports a marker from a module of the project, it does 1173.
- Proof that nothing replaces a base at run time would leave only 427.
- `visit_…` methods are 39 of the 54 places in riktig-py.
- Only 58 places have a base class of a third party or one that is not certain, so there is no option for them.
- The tool does not change stub files.
