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

`allowAnnotationReaders` is the [same option](add-type-annotation.md#readers-that-the-caller-vouches-for): the caller vouches that nothing changes what it does because of the new type, or for lack of the old one.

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
   With `allowAnnotationReaders`, so does what the caller vouches for.
1. *Its names are no longer used.*
   A name in it that belongs to a function around it can decide which variables are shared with the function, so only names of the module and built-ins are accepted, also where the type is not evaluated.
   The same holds for `:=`, `yield` and `await`, which can make a variable or change what the function is.

*Assumptions:* those of [Add Type Annotation](add-type-annotation.md#safety-argument), for the old type too: where the program deletes its name dynamically, a `def` that failed can now succeed.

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
- With `allowAnnotationReaders`: an unknown decorator, and a variable of a class with an unknown base class (accepted, with the warning); no reader (accepted, without a warning); a method given to `singledispatchmethod`, a field of a dataclass, a `NamedTuple` or a `TypedDict`, and `get_type_hints` of the function (still refused).
- With `allowAnnotationReaders`: an old type that is not certain to evaluate without effect (still refused).

## Trial before building

The [10 real places](../hardening.md#before-building-10-real-places) were tried on 2026-12-28, by removing the old type and giving Add Type Annotation of riktig-py the new and the old one.
The tool would have done the job in 2 of the 10, and the owner decided to build it anyway.

- *Sampling*: one annotation with `Any` or a bare generic type, chosen at random with a fixed seed, in the own source of each of 10 projects that were chosen beforehand.
- *Rule*: a place counts when the tool accepts both types in the project as it stands.
  One that first needs an import or a class written by hand does not count, nor does a project that the tool cannot load.
- *Threshold*: 3 of 10.
  The session that did the trial chose the threshold and the rule; hardening.md has neither.
  It wrote down the rule only after the first run, and left it unchanged for the second.

The second run was after riktig-py learned which names are certainly bound above a `def`, that the type in `typing.cast` is no name to set, and that the marks of pytest itself read no annotations.
It also learned to refuse where code may change the globals of any module.

| Project | Old and new type | First run | Second run |
| --- | --- | --- | --- |
| ApprovalTests.Python | `Iterable[Sequence[Any]]`, `Iterable[Sequence[object]]` | old type refused: `annotation-may-fail` | both refused: `annotation-may-fail` |
| humanize | `Any`, `dt.datetime \| dt.timedelta \| float \| None` | yes | yes |
| mypy | `type`, `type[FakeInfo]` | `annotations-may-be-read` | the same |
| pendulum | `t.Any`, `t.Unpack[...]` of a new `TypedDict` | no: needs the class first | the same |
| asciinema | `Generator[List[Any], None, None]`, `"Generator[List[float \| str], None, None]"` | yes | yes |
| pip | `Any`, `Criterion[Requirement, Candidate]` | not loaded: `unsupported-encoding` | the same |
| rich | `Any`, `object` | `annotations-may-be-read` | the same |
| black | `Any`, `dict[int, object]` | not loaded: `file-not-parseable` | the same |
| sqlfluff | `Any`, `object` | `annotations-may-be-read` | the same |
| scrapy | `Any`, which is right; `object` was tried | `annotations-may-be-read` | the same |

- The caller made every decision about the types; the answers were in the body, the callers, or a base class.
- Without the new refusal for changed globals, ApprovalTests.Python would be accepted too, which makes 3 of 10.
  What it found there, `lambda o: o.__dict__` given to `json.dumps`, changes nothing.
  It was not made more precise for this place after the result was known.
- In wider samples, giving the same type back was accepted in 18 and then 19 of 56 random places of eight of these projects, and in 24 of 38 lines of RiktigRefactor.Python2 in both runs.

### With the finished tool

Measured with Change Type Annotation of riktig-py itself, after the owner decided that code that deletes the name of a type or replaces a mark of pytest dynamically is a [limitation](add-type-annotation.md#safety-argument):

- It does the job in 3 of the 10 places: humanize, asciinema, and now ApprovalTests.Python.
  In pendulum it accepts `object`, which does not count, as the right type needs a class first.
- It accepts 25 of the 56 places, with the new type `object`, and refuses 26 with `annotations-may-be-read` and 5 with `old-type-not-certain`.
- In RiktigRefactor.Python2 it gave 33 of the 38 lines their type arguments, and refused 2 with `annotations-may-be-read` and 3 with `old-type-not-certain`, because `pytest.CaptureFixture` is not from the standard library.

Before that decision, it accepted 2 of the 10, 20 of the 56, and 24 of the 38.

With `allowAnnotationReaders`, given for every place without looking whether the caller could vouch for it:

- It accepts 8 of the 10 places, and still cannot load pip and black.
  It does the job in 6: in pendulum and scrapy, the type that was tried is not the right one.
- It accepts 44 of the 56 places, and refuses 11 with `old-type-not-certain` and 1 with `annotations-may-be-read`, for a script that calls `get_type_hints` with an `__init__`.
  Of the 19 places that need the option, 10 have one warning, and the others 2 to 26.
- In RiktigRefactor.Python2 it accepts 35 of the 38 lines, and refuses 3 with `old-type-not-certain`.
