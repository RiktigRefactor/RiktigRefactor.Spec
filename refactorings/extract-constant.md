# Extract Constant

Move a selected literal to a new constant at the top level of its module, file, or type, and write the constant's name in its place.

## Input

- A range selection covering exactly one literal expression (see [Literals](#literals)).
- `newName`: the name of the new constant.
- `additionalOccurrences` (optional): [locations](../request-and-result-protocol.md#several-locations), each covering exactly one expression, to replace with the constant too.
  Each must be a literal written the same as the selection (same type and value: `1`, `1.0` and `true` differ), where the constant is visible.
- `allOccurrences` (optional, default `false`): replace every match in the file, or refuse (see [All occurrences](#all-occurrences)).

Without `allOccurrences`, the tool does not look for occurrences itself, since equal literals can mean different things.

## All occurrences

The scope of [`allOccurrences`](../request-and-result-protocol.md#all-occurrences) is the file, also for a constant that goes into a type; where some match is outside that type, refuse, unless the constant is accessible there and is written with the type's name.

- Each match must be one that `additionalOccurrences` accepts.
  The refusal names every other one: a match in a pattern, an annotation, a class body, or an interpolated string, a docstring with the same text, or a mutable literal that code could keep or change.
- The literal text of an interpolated string, such as the `total` in `f"total{x}"`, is not a match.
- A literal inside a larger literal is a match, such as the `1` in `(1, 2)` and in `-1`.

## Literals

Evaluating an accepted literal has no observable effect, cannot fail, reads no variable, and always gives an equal value.

- **Immutable literals**: numbers (with a sign), strings, characters, booleans, the null value, and tuples or immutable aggregates of these.
  One inside a larger expression made only of literals (`60 * 60`) is accepted too.
- **Mutable literals**: list, array, map, dictionary, and set literals whose elements are immutable literals, under the rules of [Sharing one object](#sharing-one-object).

Interpolated strings (f-strings, template literals, `$"..."`) are not literals: they read variables.

## Generated form

### Before

```python
def running_score(points):
    return {0: "Love", 1: "Fifteen", 2: "Thirty", 3: "Forty"}[points]
```

### After

```python
POINT_NAMES = {0: "Love", 1: "Fifteen", 2: "Thirty", 3: "Forty"}


def running_score(points):
    return POINT_NAMES[points]
```

| Language | Constant |
| --- | --- |
| Python | A module global, after the module docstring, `from __future__` imports, and the other imports at the top, before any other statement. |
| C# | A `const` field where the type allows it, otherwise `static readonly`, in the innermost type that contains every occurrence. |
| Java | A `static final` field in the innermost class that contains every occurrence. |
| C++ | A `constexpr` variable at namespace scope (in an unnamed namespace in a source file) or a `static constexpr` member. |
| TypeScript | A `const` at the top of the module, before any statement that can run code that reads it. |
| Rust | A `const` item in the module. |
| Go | A package-level `const`, or `var` for a composite literal. |

Comments inside the selection move into the constant.
Those inside an additional occurrence are dropped, with [`comment-lost`](../correctness-and-refusal-principles.md#trivia).

## Where the constant goes

The constant must be initialized before any occurrence can run, and its initialization must not be observable:

- Before every statement of its module, file, or type that can run code, except the declarations that the language requires first (Python docstrings and future statements, package and import declarations).
- All occurrences are in the same module or file as the constant, unless the language can reach it without an import that changes load order.

## Sharing one object

A constant gives every use the same object.
A mutable literal is accepted only when no replaced use can change the object or let code keep a reference to it.
Safe uses only read elements:

- an index or key lookup (`{...}[key]`, `[...][i]`), a lookup with a default (`{...}.get(key, default)`), or a membership test (`x in {...}`);
- a slice that makes a copy: a Python list slice (`[...][i:j]`), a C# range on an array (`new[] { ... }[i..j]`), or a TypeScript `.slice` call on an array literal (`[...].slice(i, j)`).

Anything else is refused: returning it, assigning it, passing it to a function, iterating it, calling another method on it, assigning to an element, or another slice, such as one that is a view (a Go slice expression, a borrowed Rust slice).

The tool must not switch to an immutable form (`frozenset`, `ImmutableDictionary`, `List.of`, `ReadonlyArray` with `as const`), which changes the type.

## Preconditions (refuse otherwise)

- The selection and every additional occurrence are as in [Input](#input) and [Literals](#literals).
- `newName` is a [new name](../correctness-and-refusal-principles.md#new-names), without mangling or special lookup (Python: no leading `__`).
  Nothing in the workspace uses it where the constant would be visible: no binding, parameter, import, field, or member in the module, file, or type, no builtin or global, and no attribute of that name used on the module.
- No code may use the name [by its spelling](../correctness-and-refusal-principles.md#dynamic-access-by-name): Python `globals()["NAME"]`, `getattr` with the name, `eval`, `exec`, `from m import *` of the module; a string equal to the name that reflection may look up in C# and Java.
  Code that only [lists the names](../limitations.md#listing-members) is no reason to refuse.
- Each occurrence is where a name means the same as the literal:
  - not a whole expression statement (a Python docstring, a JavaScript directive such as `"use strict"`);
  - not in a pattern (Python `case "quit":` would become a capture pattern; C# and Java `case` labels need a constant expression, so the constant must be `const`);
  - not in an annotation, attribute or decorator argument that is read as source text, a type alias, or a type parameter;
  - not in an interpolated string whose [source text is observable](../correctness-and-refusal-principles.md#observed-source-text);
  - not where the name would be looked up somewhere else first (Python class bodies, whose namespace a metaclass's `__prepare__` controls).
- The new constant is read exactly at the replaced positions and bound once, to the same literal.

## Safety argument

*What changes:* a literal is evaluated once, when its module or type is loaded, instead of at each use, and the uses read a name.

- *Evaluation:* it has no effect, reads nothing and cannot fail, so its time and number don't matter; the constant is initialized before any code that reads it can run.
- *Value:* the constant is bound once, and no use can change it or keep the object.
- *Meaning:* it is a [compile-time constant](../behavior-change-hazards.md#h-9-constants) where the literal had to be one, and is declared with the literal's type, so conversions and overloads stay.

*Assumptions:* [listing members](../limitations.md#listing-members), [identity of equal literals](../limitations.md#object-identity-of-equal-literals).

## Edge cases that must be handled (tests required)

- Each refusal above.
- Mutable literals: returned and then changed by the caller, `{...}[key] += 1`, and a Go slice expression `[]int{...}[1:]` (refused); a Python list slice `[...][1:]` that the caller changes (accepted).
- A name that a local, a parameter, or a builtin already has (refused).
- A module with a docstring and a future statement (the constant goes after them).
- A module-level occurrence that runs at load time (the constant is defined before it).
- A literal next to a keyword with no space, `return"x"` (the name gets a space).
- All occurrences: `1` with `True`, `1.0` and a string `"1"` in the file, which are not matches; the only one in the file.
