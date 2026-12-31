# Rename

Rename a symbol (variable, parameter, field, property, method, type, namespace or module member, etc.) and every reference to it, across the whole workspace.

## Input

- A cursor on any declaration or reference of the symbol.
- `newName`: the new identifier.

Options, all optional with default `false`:

- `allowDynamicAccess`, for languages where code can use a name [by its spelling at run time](../correctness-and-refusal-principles.md#dynamic-access-by-name), such as Python's `eval`, `getattr` and `locals()`: proceed where such code may use the renamed name, with a warning at each such use.
- `allow<Kind>Access`, such as Python's `allowEvalAccess`: the same for one kind of such code.
  Each language defines and documents its kinds, each named for the construct written in the code, not for what it can reach; `allowDynamicAccess` is all of them together.
- `allowOpenClass` (Python): see [Python](#python).
- `trustTypeHints`, for languages whose types are optional and not enforced at run time: see [Type hints](#type-hints).
- `allowNameTextChanges`, for languages that turn names into text: see [Generated text](#generated-text) and, for C#, [Names that may become data](#names-that-may-become-data).

[An `allow…` option](../correctness-and-refusal-principles.md#options-that-lift-a-refusal) lifts nothing else.

Comments, documentation, and string literals are [not updated](../limitations.md#rename-symbols-only).

## Algorithm (normative outline)

1. Refuse if there is no symbol at the cursor, or it is not renameable (e.g. defined outside the workspace, in metadata or a third-party package).
1. Record the binding of at least all references to the symbol, and to any symbol named `newName`.
1. Rewrite the declaration and all references, with language-specific spelling (C# `@` escapes, keyword collisions).
1. Refuse if the [re-binding or dispatch check](../correctness-and-refusal-principles.md#verification-after-transformation) finds a change.

Conflict repairs that insert casts are never accepted: where renaming `G(short)` to `F` makes `G(1)` call an existing `F(int)`, refuse, and don't write Roslyn's `F((short)1)`.

Warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

### Implicit names

Where the language derives an observable name from the renamed one, the tool writes the old name explicitly, after checking that this keeps the implicit name unchanged.
C# examples:

- Inferred member of an anonymous type: renaming `Count` in `new { box.Count }` gives `new { Count = box.Size }`.
- `[DllImport]` with no `EntryPoint`: renaming `strlen` writes `[DllImport("c", EntryPoint = "strlen")]`.
  The attribute can be on another part of a partial method than the cursor, or on an accessor, whose name comes from the property: refuse where the entry point can't be written.

Names captured as strings (`nameof` and similar) [change on purpose](../limitations.md#rename-names-captured-as-strings-change) instead, and so does an inferred `.name` in JavaScript (see [TypeScript](#typescript)).

## Type hints

Without static types, renaming a method or an attribute needs proof of what each object is, and type hints are not proof.
With `trustTypeHints`, the tool [believes them](../correctness-and-refusal-principles.md#trusted-type-hints) for three questions:

1. *Which object is a member used on?*
   A use of the old name on an object hinted as the class, or as a subclass or base class that shares the member, is renamed.
   A use of the old or the new name on one hinted as an unrelated class stays.
1. *Is the new name free?*
   A use of the new name on an object hinted as the class refuses the rename.
1. *Who gets the class?*
   An annotation that names a class does not count as code that gets the class as a value.

A use is settled only when every class that the hint allows gives the same answer.
So a union with another class is refused when that class may have the name, and accepted when it certainly does not; `None` never has it.

Still refused:

- a use by spelling (needs `allowDynamicAccess` or its parts);
- a class with a base class from outside the workspace that may have the name or look it up;
- a string that has the name;
- a class used as a value other than in an annotation (in Python, needs `allowOpenClass`).

A rename that needs two options must have both.
Where a hint settles a use, the warning is `type-hint-trusted` and not `open-class`.

A use that no hint settles refuses the rename.
The refusal says where the use is, and what is missing: no hint, `Any`, a protocol or interface that other classes can satisfy, a type variable, a union, or hints that contradict each other.
Without the option, a refusal suggests it when hints would settle the use.

## Generated text

Where the language or its standard library generates a type's conversion to text, which contains the name of the type or its members, renaming one changes the text.

Refuse with `name-may-be-data` at each visible use of the changed text, unless the text is known not to be data, such as in the message of an exception, or by the language's rules for [names that may become data](#names-that-may-become-data).
With `allowNameTextChanges`, warn at each instead.

A use is visible where an expression whose type is the renamed type, the type that declares the renamed member, or a type derived from it whose text has the renamed name, is:

- converted to text explicitly;
- interpolated in a string or concatenated with one;
- passed directly to a call that formats its arguments, such as formatting, printing or logging, also where the parameter accepts any type.

A visible use of a type is also one of the declared type of each member that its text prints, and of that type's members in turn.
For example, this C# code refuses a rename of the types `Order` and `Address`, and of the members `Id`, `Address` and `City`:

```csharp
record Address(string City);
record Order(int Id, Address Address);

Console.WriteLine($"Shipping {order}");
// Shipping Order { Id = 7, Address = Address { City = Oslo } }
```

The refusal is at the place that prints the `Order`, and says through which members the renamed name gets there.

The search through the members visits each type once, and stops at a type that writes its own text.
Nothing is refused where the type writes its own text without the renamed name.

Other uses are not detected, a [limitation](../limitations.md#rename-names-captured-as-strings-change).

## Safety argument

*What changes:* the spelling of one symbol; no code moves.
So behavior can change only through what depends on spelling:

- names in the source: the re-binding check;
- [choices made without a name](../behavior-change-hazards.md#h-2-choices-made-without-a-name) and [conventional names](../behavior-change-hazards.md#h-4-names-the-language-or-runtime-looks-up-by-convention): refused when the old or the new name has such a role for that kind of symbol;
- [overriding and interface slots](../behavior-change-hazards.md#h-3-relationships-that-no-reference-names): the dispatch check compares every slot of every type in the workspace, including slots that library types and interfaces declare;
- [binding at run time](../behavior-change-hazards.md#h-5-binding-at-run-time): refused when a lookup spells the old or the new name;
- [strings](../behavior-change-hazards.md#h-6-names-in-strings): refused unless `allowDynamicAccess` allows it.

*Assumptions:* the workspace is the whole program; [names as text](../limitations.md#names-as-text); the language implementation's own model of binding is right.
With `trustTypeHints`, also: each hint named in a warning is true whenever the program runs, and nothing gets a class by evaluating an annotation.

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- [Generated text](#generated-text) through a type in between that writes its own text (accepted), and of a type with a member of its own type.
- Capture: renaming `x` to `y` where a reference to `x` would bind to an existing inner `y`.
- Un-shadowing: a reference to a renamed inner `x` would bind to an outer `x`, or the renamed symbol captures a reference to an outer one.
- Shadowing across every scope kind (block, lambda, class, namespace or module, comprehension, etc.).
- A call that would bind to a different overload or to an extension method (C#, C++).
- Overrides, interface implementations, virtual members: the whole hierarchy is renamed, or refused.
- Named arguments, `nameof` (C#), keyword arguments (Python).
- Partial types, multiple files, headers and translation units.
- Generic or template parameters; dependent names and ADL (C++).
- Python: `global`/`nonlocal`, class-body and comprehension scopes, `__all__`, dynamic attribute access.
- With `trustTypeHints`: each kind of hint above, a variable assigned again after a type test, and a wrong hint (the result changes behavior, and the warning names the hint).

## Language-specific rules

### C #

#### Names that may become data

`nameof`, `[CallerMemberName]` and `[CallerArgumentExpression]` turn a name into a string, which can become data, such as a JSON key or a column name.
A rename that changes such a string is refused, or with `allowNameTextChanges` warned about, as for [generated text](#generated-text).

The string is known not to be data only when it goes directly to:

- the constructor of an exception, also inside a message written there, such as `new ArgumentException($"{nameof(count)} is negative")`;
- a library method that only checks an argument, such as `ArgumentNullException.ThrowIfNull(customer)`, recognized by the conventions of .NET names and not by a list of libraries;
- an attribute whose argument names a member of the source, such as `[MemberData(nameof(Cases))]` or `[DebuggerDisplay]`;
- a lookup of that same declaration by name, such as `typeof(Order).GetProperty(nameof(Order.Total))`.

Everything else needs the option, including a string that is assigned, returned, compared, concatenated, logged or passed to a method of the workspace (also the project's own guard method, such as `Guard.Against.Zero(count)`), and an attribute argument that is itself data, such as `[JsonPropertyName(nameof(Total))]`.
A name that the compiler or the runtime acts on is [refused even with the option](../limitations.md#rename-names-captured-as-strings-change).

### Java

- Refuse as new names keywords and reserved names (`_`, `var`, `record`, `yield`, `sealed`, `permits` where they are restricted).
- Find and rewrite references written with Unicode escapes (`\u0061` for `a`).
- Obscuring: a variable takes precedence over a type or package, so a local renamed to `Math` captures `Math.max(...)`; the re-binding check covers qualifiers too.
- Refuse a lambda parameter that collides with an enclosing local; an anonymous or local class can shadow one, which goes through the capture check.
- Check field hiding across subclasses, static imports shadowed by members, single-type imports shadowing on-demand imports, and overloads with varargs, boxing and generics.
- Renaming a method covers every override and implementation, including compiler-generated bridge methods, or refuses.
- Renaming a record component renames its field, accessor, and canonical and compact constructor parameter together.
  Its name is in [generated text](#generated-text) and [reflection](../limitations.md#names-as-text).
- Refuse renaming the annotation element `value()`, which would break the `@A(5)` shorthand.
- Refuse names that the runtime looks up: `main`, serialization members (`serialVersionUID`, `writeObject`, `readObject`, `readResolve`, `writeReplace`), enum `values`/`valueOf`.
- Labels have their own namespace.

### Python

An attribute that is looked up on an object at run time (`self.name`), when another class uses the new name, is accepted only when no method of either class can get an object of the other.
Refuse where code hands out a class or one of its functions, as in `Match.total(game)`, a list of classes, or `handlers.append(total)` in a class body, unless `allowOpenClass` allows it, with the warning `open-class`.

### TypeScript

- Reserved words are refused as identifiers, but allowed as property names.
- Renaming a property renames it in every type related by assignability (interfaces, object literals, classes that implement or are passed as them), or refuses.
- Shorthand and destructuring keep the property name: renaming the variable in `{ x }` writes `{ x: y }`, and in `const { x } = o` writes `const { x: y } = o`.
- Renaming a module export renames it in every importer in the workspace; renaming only the local binding of an import writes `import { x as y }`.
- Property names as text (bracket access with a string literal, `in`, `Object.keys`, `JSON.stringify`, `keyof`, string literal types): refuse literal uses of the old name, and computed keys whose type includes it.
- Refuse if any declaration of the symbol is outside the workspace (declaration merging of interfaces, namespaces and `declare global`; ambient declarations; `.d.ts` files).
- Refuse a member that an ambient declaration alone gives or takes, such as one of `declare const settings: Settings`: the object is made elsewhere, or other code uses the old name.
- Refuse a decorated member, since a decorator receives the name.
- Scoping: `var` is function-scoped and hoisted; `let`/`const` have a temporal dead zone, so a capture can turn a working read into a `ReferenceError`; class `#private` names have their own scope.
- The `.name` of functions and classes, also inferred from a variable (`const f = () => 0`), changes: a [limitation](../limitations.md#names-as-text).

### Rust

- Write keywords as raw identifiers (`r#match`); refuse `self`, `Self`, `super` and `crate` as new names.
- `let` may shadow a binding in the same block, so check capture and un-shadowing within one block too.
- Refuse renaming a pattern's binding to the name of a constant, unit struct or unit enum variant in scope (it would match instead of bind), or a constant to a name used as a binding.
- Shorthand `S { x }`, in expressions and patterns, becomes `S { x: y }` when only one side is renamed.
- Inline format arguments are references: `format!("{x}")` becomes `format!("{y}")`.
- Rename identifiers in `macro_rules!` bodies and procedural macro input only when the expansion shows that they refer to the symbol; refuse what the tool cannot trace through a macro.
- Renaming a trait method renames every implementation and every call through the trait, or refuses.
- Handle `use` declarations, `as` renames, and glob imports (an explicit item shadows a glob-imported one).
- Lifetimes and loop labels have their own namespaces.
- Exported symbols keep their linker-visible name: a `#[no_mangle]` or `extern "C"` function gets `#[export_name = "old"]`, and a foreign function in an `extern` block gets `#[link_name = "old"]`.
- `#[derive(Debug)]` and serialization derives: see [Generated text](#generated-text) and [Names as text](../limitations.md#names-as-text).

### Go

- The first letter decides whether a name is exported: refuse renaming an exported name to an unexported one if anything outside the package uses it.
- Refuse renaming a variable of `x, err := f()` to a name already declared in the same scope, which would turn its declaration into an assignment.
- Renaming a method changes which interfaces its type satisfies: refuse unless every interface and implementation involved is renamed together, and refuse names that interfaces outside the workspace use (`String`, `Error`, `Read`).
- Renaming an embedded type renames the field (`s.OldType` becomes `s.NewType`), and promoted names can collide at a different depth.
- Renaming a package updates every import's default name; an import with an explicit name keeps it.
- `init`, `main`, and `_` cannot be renamed.
- Struct field names seen by `encoding/json`, `%+v`, and reflection are a [limitation](../limitations.md#names-as-text).
