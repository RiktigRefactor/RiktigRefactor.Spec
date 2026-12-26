# Extract Constant

Move a selected literal to a new constant at the top level of its module, file, or type, with a name the caller gives, and write the constant's name in place of the literal.
The caller may also name other occurrences of the same literal to replace with the constant.

## Input

- A range selection covering exactly one literal expression (see [Literals](#literals)).
- `newName` (required): the name of the new constant.
- `additionalOccurrences` (optional): a list of locations, each covering exactly one expression, to replace with the constant too.
  See [Several locations](../request-and-result-protocol.md#several-locations) for how to give them.
  Each must be a literal written the same as the selection (same type and same value, so `1`, `1.0` and `true` are different), in a place where the constant is visible.
- `allOccurrences` (optional, default `false`): replace every match in the file, or refuse (see [All occurrences](#all-occurrences)).

Without `allOccurrences`, the tool does not look for occurrences itself: two equal literals can mean different things, and only the caller knows which ones are the same concept.

## All occurrences

With [`allOccurrences`](../request-and-result-protocol.md#all-occurrences), the caller says that the literal is the same concept everywhere in the file.
The scope is the file, also for a constant that goes into a type; where some match is outside that type, refuse, unless the constant is accessible there and is written with the type's name.

- Each match must be one that `additionalOccurrences` accepts.
  The refusal names every other one: a match in a pattern, an annotation, a class body, or an interpolated string, a docstring with the same text, or a mutable literal that code could keep or change.
- The literal text of an interpolated string, such as the `total` in `f"total{x}"`, is not an expression, so it is not a match.
- A literal inside a larger literal is a match, such as the `1` in `(1, 2)` and in `-1`.

## Literals

A literal is accepted when evaluating it has no observable effect, cannot fail, reads no variable, and always gives an equal value:

- **Immutable literals**: numbers (with a sign), strings, characters, booleans, the null value, and tuples or immutable aggregates of these, as each language defines them.
- **Mutable literals**: list, array, map, dictionary, and set literals whose elements are immutable literals.
  See [Sharing one object](#sharing-one-object).

Interpolated strings (f-strings, template literals, `$"..."`) are not literals: they read variables.

## Generated form

### Python

#### Before

```python
def running_score(points):
    return {0: "Love", 1: "Fifteen", 2: "Thirty", 3: "Forty"}[points]
```

#### After

```python
POINT_NAMES = {0: "Love", 1: "Fifteen", 2: "Thirty", 3: "Forty"}


def running_score(points):
    return POINT_NAMES[points]
```

The constant is a module global, defined after the module docstring, `from __future__` imports, and the other imports at the top of the module, before any other statement.

### Other languages

- C#: a `const` field where the type allows it, otherwise `static readonly`, in the innermost type that contains every occurrence.
- Java: a `static final` field in the innermost class that contains every occurrence.
- C++: a `constexpr` variable at namespace scope (in an unnamed namespace in a source file) or a `static constexpr` member.
- TypeScript: a `const` at the top of the module, before any statement that can run code that reads it.
- Rust: a `const` item in the module.
- Go: a package-level `const`, or `var` for a composite literal.

Comments inside the selection move with the literal into the constant.
Comments inside an additional occurrence are dropped, with the warning `comment-lost` (see [Trivia](../correctness-and-refusal-principles.md#trivia)).

## Where the constant goes

The constant must be initialized before any occurrence can run, and its initialization must not be observable:

- Put it before every statement of its module, file, or type that can run code, except the declarations the language requires to come first (Python docstrings and future statements, package and import declarations).
  Imports may run code of other modules, but no code of this module that contains an occurrence can run before the module's own statements after the imports.
- Evaluating the literal at load time instead of at each use is safe only because a literal has no effect, cannot fail, and gives an equal value each time.
- The occurrences must all be in the same module or file as the constant, unless the language can reach it without an import that changes load order.

## Sharing one object

A literal evaluated at each use may give a new object each time; a constant gives the same object to every use.

- **Immutable literals**: only an identity comparison can tell, which is a [limitation](../limitations.md#object-identity-of-equal-literals).
  So a literal inside a larger expression made only of literals (`60 * 60`) is accepted too.
- **Mutable literals**: accepted only when no replaced use can change the shared object or let code keep a reference to it.
  A use is safe when it only reads elements, and they are immutable literals: an index or key lookup (`{...}[key]`, `[...][i]`), a lookup with a default (`{...}.get(key, default)`), a membership test (`x in {...}`), or a slice that makes a copy (see below).
  Anything else (returning it, assigning it, passing it to a function, iterating it, calling another method on it, assigning to an element) is refused.
  A slice is safe only in these forms: a Python list slice (`[...][i:j]`), a C# range on an array (`new[] { ... }[i..j]`), and a TypeScript `.slice` call on an array literal (`[...].slice(i, j)`).
  Each makes a new list or array, which the caller may keep or change; the copy is shallow, which is safe only because the elements are immutable literals.
  Any other slice is refused, in particular one that is a view of the shared object, such as a Go slice expression or a borrowed Rust slice.
  Where the language has an immutable form (`frozenset`, `ImmutableDictionary`, `List.of`, `ReadonlyArray` with `as const`), the tool must not switch to it, since that changes the type.

## Preconditions (refuse otherwise)

- The selection, and every additional occurrence, is exactly one accepted literal, and every additional occurrence is written the same as the selection.
- The name follows the rules of [New names](../correctness-and-refusal-principles.md#new-names), and does not need mangling or special lookup (Python: no leading `__`).
  Nothing in the workspace already uses it where the constant would be visible: no binding, parameter, import, field, or member of that name in the module, file, or type, no builtin or global of that name, and no attribute of that name used on the module.
- No code may use the name by its spelling: Python `globals()["NAME"]`, `getattr` with the name, `eval`, `exec`, `from m import *` of the module; a string equal to the name that reflection may look up in C# and Java (see [Dynamic access by name](../correctness-and-refusal-principles.md#dynamic-access-by-name)).
  Code that only lists the names of the module or type is not a reason to refuse (see [limitations.md](../limitations.md#reflection-and-dynamic-access)).
- Each occurrence is in a position where a name means the same as the literal:
  - not a whole expression statement (a Python docstring or a JavaScript directive such as `"use strict"`);
  - not in a pattern (Python `case "quit":` would become a capture pattern; C# and Java `case` labels need a constant expression, so the constant must be `const`);
  - not in an annotation, attribute or decorator argument that is read as source text, a type alias, or a type parameter;
  - not in an interpolated string whose source text is observable (Python `f"{'x'=}"`);
  - not where the name would be looked up somewhere else first (Python class bodies, whose namespace a metaclass's `__prepare__` controls).
- The re-binding check passes, and the new constant is read exactly at the replaced positions and bound once, to the same literal.

## Safety argument

*What changes:* a literal is evaluated once, when its module or type is loaded, instead of at each use, and the uses read a name.

1. *Same evaluation.*
   Evaluating the literal has no effect, reads nothing and cannot fail, so neither the time nor the number of evaluations can be observed.
1. *It exists when it is read.*
   The constant is initialized before any code of its module, file or type that holds an occurrence can run.
1. *Same value.*
   The constant is bound once and never assigned.
   An immutable literal cannot change, and a mutable one is accepted only where no use can change it or keep a reference to it.
1. *Same object.*
   Which object an immutable literal is does not count as behavior.
   The uses allowed for a mutable literal give an element or a new copy, never the object itself.
1. *Same meaning of the expression.*
   The constant is itself a [compile-time constant](../behavior-change-hazards.md#h-9-constants) where the literal had to be one, and it is declared with the type that the literal had, so conversions and overloads stay; the positions where a name means something else than a literal are refused.
1. *No other name changes.*
   Nothing used or declared the new name where the constant is visible, and no code looks it up by its spelling.

*Assumptions:* nothing lists the members of the module or type (see [limitations.md](../limitations.md#reflection-and-dynamic-access)), or compares the identity of equal immutable literals (see [limitations.md](../limitations.md#object-identity-of-equal-literals)).

## Edge cases that must be handled (tests required)

- A mutable literal that is returned and then changed by the caller (refused).
- A mutable literal assigned to with `{...}[key] += 1` (refused).
- A Python list slice `[...][1:]` that the caller changes (accepted: a slice is a copy).
- A Go slice expression `[]int{...}[1:]` (refused: a view of the shared array).
- An additional occurrence that is equal but of another type: `1` and `true`/`True` (refused).
- A literal inside an expression of literals, `60 * 60` (accepted).
- A name that a local, a parameter, or a builtin already has (refused).
- A docstring, a match pattern, and an f-string `=` field (refused).
- A class body whose metaclass supplies the name (refused).
- A module with a docstring and a future statement (the constant goes after them).
- A module-level occurrence that runs at load time (the constant is defined before it).
- A literal next to a keyword with no space, `return"x"` (the name gets a space).
- A module that lists its globals (accepted: a listing is a limitation).
- A star import of the module from another module (refused).
- All occurrences: `1` with `True`, `1.0` and a string `"1"` in the file, which are not matches; the only one in the file; one in a pattern, an annotation and a docstring (each refused).
