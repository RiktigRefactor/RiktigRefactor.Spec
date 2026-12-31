# Add Override Marker

Put the language's marker on a method that certainly overrides one of a base class: Python `@override`, Java `@Override`, and `override` in TypeScript and C++.

From then on, the compiler or the type checker reports an error when the base method is renamed or removed, and some can ask for the marker on every override, such as mypy with `explicit-override`.

C# has no such refactoring: there, `override` decides which method a call reaches, so adding it changes behavior.

The tool proves two things: that the program runs the same, and that the marker is true.
A method that overrides nothing never gets one.

## Input

- A cursor on the name of a method where it is defined, or on the name of a class where it is defined.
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
- `visit_Name` and the like, in a subclass of `ast.NodeVisitor` or `ast.NodeTransformer`, where `ast` has a node class of that name in the project's Python version, and nodes of just that class.
  At run time the base class has no such method, but it documents the name and calls it, and type checkers declare it and ask for the marker.
  So the marker tells a reader the truth: the base class decides this name.
  `visit_Nmae` is refused, and so is `visit_expr`, since every node is of a more specific class.

A base class with a decorator counts only when that is one of the standard library that keeps the members, such as `@dataclass`, since another may replace the class.
So does one with a subscript, such as `Price[int]`, only when the workspace gives it no `__class_getitem__`, and its metaclass no `__getitem__`.
A member that the base class binds only under a condition, or deletes again, is not certain.

Everything else is refused, also what only the declarations of a type checker know, such as `read` of `io.IOBase`.
A base class of a third party is refused, because the tool does not read installed packages.
There is no option to vouch for one: such places are few, and by hand they need only one line, which a type checker then verifies.

## Where Python's marker comes from

`typing.override` is new in Python 3.12, and importing it fails on older versions.
A decorator runs, so it can't be imported under `if TYPE_CHECKING:` as [an import for a type](add-type-annotation.md#imports-that-the-types-need) can.
In this order:

1. The file has a marker already: a name that is certainly bound above the class, and [certainly a marker](#what-is-a-marker).
   The tool uses it, also as `typing.override` after `import typing`, where the rule for `typing` holds.
1. The other files of the project that import a marker all import [the same one](#the-same-import-as-in-the-other-files), and that import certainly works in this file too: the tool adds it.
   This comes before `typing`, because what a project does everywhere is what its readers expect.
1. Every Python version that the project declares to accept, such as by `requires-python`, is 3.12 or later: the tool adds `from typing import override`.
   For a project that declares none, the version that is checked counts, unless another file imports a marker from anywhere but `typing`: that is only of use for older versions.
   An import of the marker in a branch or a function, a fallback that the file uses, and `typing_extensions.override` say the same.
   Versions that the build computes, as with `dynamic = ["requires-python"]`, are declared but not known, so this rule does not apply.
1. The project declares that it always needs `typing_extensions`, with 4.4 or later as the lowest version, which is the first with `override`: the tool adds `from typing_extensions import override`.
   - Being installed is not enough, since mypy brings it to the machines of developers.
   - A dependency with a condition, such as `python_version < "3.13"`, counts only when it holds on every version that the project accepts.
     One for tests or another extra never counts.
   - It must be plain in the project's files; a dependency that is computed, or in a form that the tool does not read, does not count.
1. Otherwise it refuses, says why not each of these, and shows the module below and the import to add to the file by hand.
   In a package, that is needed in one file only: from then on, the second rule finds it.

The import goes after the ones at the top of the file, and `override` must be a new name there.
As for `typeImports`, no other file may use that name on the module or get it from a star import and use it, and no code may spell it where it looks for a name, as in `getattr(prices, "override", None)`.
But code that gets the module as a value is no reason to refuse, since it [could only list one more name](../limitations.md#reflection-and-dynamic-access).

The tool never creates the module: it is needed once in a project, and where it goes is a choice of the project.

### The same import as in the other files

What the other files do shows what the project prefers, and never that the import works.
A test may import `typing_extensions`, which users of the package don't get, and another file may run only on newer versions of Python.
So any file can show the preference, also a test or a script, and the tool proves apart from them that the import works in this one.

**What counts as the same:** the same module, the same name in it, and the same name in the file.
`from ._override import override` and `from shop._override import override` are the same when they mean the same module.
With `import override as overrides` everywhere, the tool writes that too.

- Only imports directly in a module count.
  One under `if TYPE_CHECKING:` never runs, and one in a `try`, under another condition or in a function is a way out for that file alone.
- A module that gives its marker to other files is not counted itself, since it has to get it from elsewhere.

**When the files do not agree**, this rule says nothing, and the next ones decide.
The tool takes no majority: a reader could not predict it, and one more file could change it.

**From `typing` or `typing_extensions`**, the tool adds the import only where the rule for that one holds.
There is no other proof: that another file has the import does not make the package installed.

**From a module of the workspace**, all of these must hold:

1. *The module only defines the marker*, on every version that the project accepts.
   It has nothing but imports of `sys`, `typing` and `typing_extensions`, functions that only return their argument, type variables, `__all__`, and branches for `TYPE_CHECKING`, `sys.version_info` or `except ImportError`.
   Where it needs `typing_extensions`, the project declares it for those versions.
   So it can neither fail nor do anything else, and since it imports no other file, no import cycle can come of it.
1. *Whoever has the file has the module.*
   The package that holds the module also holds the file, or the file imports something from it at its top.
   So `shop` never gets the marker of `shop.tests`, which may not be installed with it.
   It also means that the package is loaded already, so what its `__init__` does doesn't matter.
   - A module in no package only serves files next to it that run together with others there, and only where the project has no file that says what is installed, such as `pyproject.toml`.
1. *The import finds it, however the file is run.*
   A script finds what is next to it, and neither its own package nor a relative import.
   A file whose name a string of the workspace has, as in `subprocess.run([sys.executable, "shop/report.py"])`, may run as one.
   Refused where code names `__path__`, which lets a package find its modules elsewhere.
   So the imports at the top of the file already need the same package or as many dots, or some file imports this one, and all do so by its full name or a relative one.
   A file with a main guard or `#!` needs the first.
1. *Nobody sees that the module is loaded.*
   Python sets a loaded module as an attribute of its package.
   Refused where code may read that attribute, where the package binds the name itself or a star import would take it, and where code looks for the module in `sys.modules`.

The import has the form that the project prefers: relative when every file of that package that has it writes it so, and otherwise the full name.
Where that form is not certain to work in this file, the tool writes the other, and where neither is, this rule does not apply.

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

mypy asks for markers since version 1.5, with `explicit-override`, which is off by default and which `--strict` does not turn on.
Checked on Python 3.9: mypy 1.5.0, 1.5.1, 1.11.2 and 1.19.1, the newest that installs there, accept this module and the place of the marker.
mypy 1.4.1 only reports markers on methods that override nothing, and 1.3.0 and earlier do neither.

`try: from typing import override` with `except ImportError:`, and `if sys.version_info >= (3, 12):`, are recognized too.

## Safety argument

### Python

*What changes:* one more decorator runs when the class is made, and perhaps one more import when the module is loaded.

1. *The decorator gives the same function back.*
   `typing.override` tries to set `__override__ = True` on its argument and returns it; a fallback only returns it.
   Directly above `def` the argument is a new plain function, for which setting an attribute runs no code and cannot fail.
   Above another decorator it could be any object, whose `__setattr__` could do something or raise.
1. *The name means the marker.*
   It is certainly bound before the class, nothing in the class or a function around it binds the name, and no metaclass that the source shows has a `__prepare__` that could answer it.
1. *The import does nothing else.*
   `typing`, `typing_extensions` and [a module that only defines the marker](#the-same-import-as-in-the-other-files) do nothing else, by the [rules above](#where-pythons-marker-comes-from) they are there, and the name is new in the file.
   Refused where loading them could be seen: where a file of the workspace has the name of the module, or of one that it loads in turn and is first on the import path, such as a `reprlib.py` next to the program; where code looks in `sys.modules` for a module of the standard library, also under another name of that dictionary; or where it uses a submodule such as `collections.abc` that nothing else certainly loads.
1. *Nobody reads the attribute.*
   Refused where the workspace spells `__override__`.

*Assumptions:* these are [limitations](../limitations.md#reflection-and-dynamic-access):

- Code outside the workspace that reads `__override__`, or code that copies or lists all attributes of a function.
- Code that replaces the marker, a base class or a metaclass while the program runs, and a metaclass that leaves out a member or a base class.
- Code that lists the names of the module, and so sees the import, or those of the package that holds the marker's module.
- A build that leaves a single module out of its package, and code that runs a file of a package by its path, which nothing in the workspace shows.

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
| `override-not-supported` | A constructor (Python `__init__` and `__new__`), a private name (Python `__name`, TypeScript `#name`), a Python property with a setter or deleter, a declaration with `@overload`, or a Python method that the body of its class deletes again. |
| `marker-not-available` | The file has no marker, and neither the other files nor what the project declares give an import of one that certainly works. |
| `marker-not-certain` | The name of the marker may mean something else there, or the import of it may do something else or bind a name that is not new. |
| `marker-may-be-read` | The workspace spells `__override__` (Python). |

- For `@overload`, the implementation gets the marker, and not the declarations: type checkers reject it there.
- A Python property with a setter is refused because no place satisfies every type checker: mypy 2.5 reports a missing marker wherever it is.
- With a class, methods that certainly override nothing, constructors, private names and declarations with `@overload` stay as they are, and any other refusal stops the whole change.

The tool does not run a type checker, and an implementation in Python does not need one.

## Inverse

Remove Override Marker, which is not specified yet.

## Edge cases that must be handled (tests required)

- Python: a method below `@property`, `@classmethod`, `@staticmethod`, `@abstractmethod`, a decorator of the project, and one that returns an object whose `__setattr__` raises.
- Python: a class that binds the name `override`, a function around the class that does, and a metaclass with `__prepare__`, also one that it gets by an assignment (refused).
- Python: each form of [marker](#what-is-a-marker), a fallback that does something else (refused), and a name that is a marker in one branch only (refused).
- Python: `requires-python` of 3.11 and of 3.12, and none, without a marker in the file (the first refused, also when the version that is checked is newer).
- Python: `typing_extensions` as a dependency with a lowest version of 4.4 and of 4.3, without one, with a condition, and as an extra (only the first accepted).
- Python: other files that import a marker of the workspace: by the full name, by a relative one from another package, by another name, only under `if TYPE_CHECKING:`, and before `typing` on 3.12 (accepted).
- Python: other files that import different markers, and only tests that import `typing_extensions` (refused before 3.12, and where the project declares no version).
- Python: a marker of the workspace for a script of its package, for a module that a script imports by its short name, and for a file outside that package that imports nothing from it (refused).
- Python: a marker of `shop.tests` for `shop`, one in no package where a project file says what is installed, and one whose module does something else, imports the file, or fails on a version that the project accepts (refused).
- Python: a package whose `__init__` does something (accepted), one that binds the name of the marker's module, and code that asks whether that module is loaded (refused).
- Python: code that asks whether `typing` is in `sys.modules`, also under another name of the dictionary, and code for `exec` that names the import (refused).
- Python: a file of the workspace with the name of a module that `typing` loads, next to the program (refused).
- Python: no declared version, and another file with a fallback for `ImportError` that it uses, or with `typing_extensions.override` (refused); `dynamic = ["requires-python"]` (refused).
- Python: a package that changes its `__path__`, and a file that another one imports and that code also runs by its path (refused).
- Python: a base member that is an assignment, one that only a class further up has, and one that a base class only annotates, such as `total: int` (refused).
- Python: `visit_Name`, `visit_Nmae`, and `visit_Name` in a class that is no visitor.
- Python: a class with a base of a third party and one of the workspace that has the member (accepted; refused with `metaclass=` something that is not known).
- Java: a method of an interface, a record accessor, a static method with the same signature, an overload with other parameter types, and a class in the package that is called `Override`.
- TypeScript: `implements` without `extends`, a base of type `any`, a computed name, and the order of the modifiers.
- C++: a base function that is not virtual or differs in `const`, a destructor, a definition outside the class, a trailing return type, a macro called `override`, and a base that depends on a template parameter.

## Trial

The [10 real places](../hardening.md#before-building-10-real-places) were tried on 2026-12-30, in Python, by hand, and then with the finished tool.
They were chosen at random among the 1427 overrides without a marker that mypy finds in ten projects; two of these, humanize and ApprovalTests.Python, have none.
The pull request has the places and how to repeat it.

- mypy accepted all 10 markers, and reported nothing new.
- **As the projects are, the tool does none of the 10**, and none of the 1427: every project with a place accepts a Python before 3.12, and none of them always needs `typing_extensions`.
  scrapy needs it only before Python 3.13.
- Once each file imports a marker, by hand, the tool does 6 of the 10, and 1332 of the 1427.
  The other 4 places are in docutils, whose repository also holds Python 2 files, so that the tool can't load it; given only the directory of the package, it does them too, and the 1332 count it so.

- Once **one file of each project** imports a marker from a module of the project, by hand, the tool does the same 6 of the 10, and 4 more with docutils opened so, and 1173 of the 1427.
  The other files get the import from the rule for [the same import](#the-same-import-as-in-the-other-files).
  Of the 159 that this leaves out, 70 are in docutils files that may run as scripts and 52 in boltons, mostly because a benchmark imports its modules by their short names, where the new import would fail.
- ApprovalTests.Python imports the marker from `typing_extensions` in 58 files, and names that package in a file of requirements and in scripts in `setup`, which the tool does not read for this.
  So for a new file the tool refuses, and does not take `typing.override` either: the project accepts Python 3.11, in a place where the tool does not find it.

What the page rests on:

- **The import is the hard part, and not the marker.**
  The one project that already uses the marker everywhere, ApprovalTests.Python, depends on `typing_extensions` for it.
  The overrides are in 295 files, which all need the import, and in these projects a person adds the first one.
- **What the source says is enough for the base.**
  When the tool had to prove that nothing replaces a base or a metaclass at run time, a prototype accepted 427 of the 1427, and none of the 54 in riktig-py.
- **Visitors are worth a rule.**
  39 of the 54 in riktig-py are `visit_…` methods that `ast.NodeVisitor` doesn't have at run time.
  Only 4 other places have a base method that nothing but the type checker's declarations know.
- **Third parties are not worth an option.**
  In 58 places a base class is of a third party or not certain.
- **A class at a time, and not a file.**
  405 of the 622 classes have one such method, but 53 classes have five or more, and 584 of the 1427 between them.
- **Other decorators are rare**: 102 of the 1427 methods have one.
- 31 of the 1427 are in a stub file, which the tool does not change.
