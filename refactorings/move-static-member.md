# Move Static Member

Move a static member (a member that needs no instance) from one type or module to another, and update every reference to it, across the whole workspace.

Together with [Make Method Static](make-method-static.md) and [Convert Static Method to Instance Method](convert-to-instance-method.md), this gives Fowler's *Move Method*.

## Input

- A cursor on the declaration of the member, or on any reference to it.
- `target`: the destination, as a qualified name in the language's own syntax (C# `Shop.Pricing`, Java `com.shop.Pricing`, C++ `shop::Pricing`, Python `shop.pricing.Pricing` or a module `shop.pricing`, TypeScript `src/pricing.ts#Pricing` or a module `src/pricing.ts`, Rust `crate::pricing::Pricing` or a module `crate::pricing`, Go an import path `example.com/shop/pricing`).
- `widenAccessibility` (optional, default `false`): see [Widening accessibility](#widening-accessibility).
- `createTarget` (optional, default `false`): see [Creating the target](#creating-the-target).
- `allowImportChanges` (optional, default `false`): allow [import changes](#imports) that the tool cannot prove unobservable.

One member moves per request.

## What can move

| Language | Members | Targets |
| --- | --- | --- |
| C# | static methods (including extension methods), fields, properties, events, constants | classes, structs, records; a static class for extension methods |
| Java | static methods and fields | classes, records, enums; interfaces for static methods and constants |
| C++ | static member functions and data members; namespace-scope functions and variables | classes, namespaces |
| Python | `@staticmethod` functions, class attributes, module-level functions and variables | classes, modules |
| TypeScript | static methods, fields and accessors; exported module-level functions and `const` declarations | classes, modules |
| Rust | associated functions and constants of an inherent `impl`; free functions, `const` and `static` items | types defined in the same crate (a new or existing inherent `impl`), modules |
| Go | package-level functions, variables and constants | packages |

Types, operators, constructors, and instance members do not move.

## Algorithm (normative outline)

1. Resolve the member and every declaration of it (a C++ declaration and its out-of-line definition move together).
   Refuse if it is not one of the kinds above, or is not declared in the workspace.
1. Resolve the target.
   Refuse if it is the current container, is not declared in the workspace (without `createTarget`), or cannot hold the member.
1. Record the binding of:
   - every reference to the member, including implicit ones (extension method calls, `using static`, static imports, `from m import f`, `use` paths, ADL);
   - every name in the member's signature and body;
   - every reference anywhere to a symbol with the member's name that is visible in the target, its subtypes, or files that import it.
1. Move the declaration.
   Qualify the source's other members in it (`Source.Rate`), and replace self-type references (`Self` in Rust, the class name used unqualified) with the source type.
1. Rewrite every reference to `Target.M`, also an unqualified use inside the source, and add or update imports.
1. [Verify](../correctness-and-refusal-principles.md#verification-after-transformation) every recorded binding, including names in the moved body, calls elsewhere that now see the moved member in an overload set, and any widened declarations.
1. Check initialization, accessibility, and the import graph.

Placement in the target follows the language's conventions.
Where declaration order matters (C++ namespace scope, Python class and module bodies, TypeScript class static initializers and `const` declarations), the member goes before its first use there.

### Imports

- Add an import only when the re-binding check passes over every file that gains one.
- Refuse an import change that can change what runs, or when, unless it is provably unobservable by the rules below.
  With `allowImportChanges`, make such changes where the move needs them, with a warning for each.
  The option does not lift the re-binding check, the C++ `#include` rule, or the import cycle rule.
- C++: refuse when a reference site would need an `#include` that it does not already have, directly or transitively, since a header can define macros.
- Python: importing a module the first time runs it.
  A file gains an import of a module that it does not already import earlier, or stops importing one, only when:
  - the module and the packages that hold it run nothing observable when first imported (only undecorated definitions, constant assignments, and imports of such modules; a module that `createTarget` creates, holding the member and such imports, is one);
  - `from m import x` cannot raise `ImportError`;
  - no code reads what loading a module changes (`sys.modules`, or a submodule as an attribute of its package).
- TypeScript: when an import is left with no bindings, keep it as `import "./source";` if it was emitted at runtime under the project's compiler options; otherwise remove it.
- Go: remove unused imports.
  Refuse if adding or removing an import changes the program's package initialization order, unless every package whose position changes has no `init` functions and only constant package-level initializers.
- Refuse if the move adds an import cycle (Go, Python, TypeScript).
  In Rust, a cycle between the modules of one crate is no reason to refuse.

### Initialization

When static state is initialized is observable, and tied to the container:

- Java: using a static method or a non-constant field initializes its class, and only that class.
- C#: a static constructor runs before first use of its type; without one (`beforefieldinit`), field initializers run at some point before the first access to a static field, and a method call is no such access.
- C++: the order of dynamic initialization of variables depends on the translation unit.
- Python: class and module bodies run with the class statement or import; default arguments and decorators with the `def`.
- TypeScript: static fields and `static {}` blocks run with the class definition; module top-level code on first import.
- Go: variables initialize in dependency order within a package, packages in import order.
- Rust: no hazard, also for lazy statics.

So:

- The member's own initializer (field, constant, variable, Python default arguments) must be a constant of the declared type, or a constant where the language or the place has no declared type.
  Being free of observable effects is not enough, and no user-defined conversion or factory may run, as for a C# interpolated string converted to `FormattableString`.
- The source's and the target's static initialization must both be free of observable effects.
  This covers all that initializing the type triggers: static constructors, all static initializers, and the same for base types and, where the language initializes them, interfaces.
  In Java, these are free of effects too: creating an empty collection, or another object of the JDK whose constructor is known to do nothing that can be observed, without arguments (`new ArrayList<>()`, `new Object()`); and creating an array of a small constant length, or one whose elements are constants or such objects.
- C#: when the member has no storage, only a static constructor in the source or the target is refused, and their static initializers may have any effects.
  A method has no storage, and neither does a property or event whose accessors are written out and do not use `field`.
  A field, an automatically implemented property, a property that uses `field`, and an event without accessors have storage, and follow the rule above.

Warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Safety argument

*What changes:* the container that declares one static member, how references spell it, and possibly imports.

- Every name, and every [choice made without a name](../behavior-change-hazards.md#h-2-choices-made-without-a-name) in the moved declaration, binds as before.
- Neither container's initialization can be observed; in C#, a member without storage starts none unless there is a static constructor (ECMA-335 §II.10.5.3.1).
- The member has no [dispatch](../behavior-change-hazards.md#h-3-relationships-that-no-reference-names) or [conventional](../behavior-change-hazards.md#h-4-names-the-language-or-runtime-looks-up-by-convention) role in either container.
- The body does not depend on its container: access, type parameters, locks on the type object, run-time binding from the container, and attributes the container gives its members.

*Assumptions:* the workspace is the whole program; [the container is visible](../limitations.md#moved-members-the-container-is-visible); the runtime does not choose when to run `beforefieldinit` initializers early by which type a method is declared in (CoreCLR runs them at the access).

## Preconditions (refuse otherwise)

- No member with the same name in the target, except overloads (C#, Java, C++) that pass the re-binding check.
- The member does not hide, shadow, or override anything it did not before (an inherited static in the target's base types, a module-level name in Python, a glob-imported name in Rust).
- Every reference can access the member in the target with its current accessibility, and the body uses nothing that the target cannot access (private members of the source, C++ `friend` grants, Rust module-private items, Go unexported identifiers of the source package).
  The refusal suggests [`widenAccessibility`](#widening-accessibility).
- The member does not use the source's type parameters (C#, Java, C++ templates, Rust generic `impl`s).
  C#: no field moves out of or into a generic type.
- The member is not partial (C# partial methods), and has no [role](../correctness-and-refusal-principles.md#members-with-a-role) in the source or the target (such as Java `main` or Python `__init_subclass__`).
- No [lock](../correctness-and-refusal-principles.md#locks) is tied to the container, including `lock (typeof(Source))` in the body.
- Thread-local storage moves only with its attribute (`[ThreadStatic]`, `thread_local`) intact.
- In a reference through an expression (`order.M()` in Java or C++), the expression is side-effect free (a local, a parameter, `this`), since the rewrite drops it; in Java it may be `null`, which does not throw.
- Python: no string that is evaluated as a type names the member, such as the annotation `"typing.Literal[Item.LEVELS]"`.
- No [reference that the tool cannot see statically](../correctness-and-refusal-principles.md#dynamic-access-by-name): reflection, string-based lookup, Python `getattr`, TypeScript bracket access with a computed key.
- No [conditional compilation](../limitations.md#conditional-compilation) spanning the member or a reference.
  C#: nor any elsewhere that depends on more than the target framework, as another configuration could give the source or the target a static constructor, or a moved or rewritten name another meaning.
- C#: the member makes no delegate that shares its object, or its `Target`, with one made elsewhere in the source or the target.

## Widening accessibility

With `widenAccessibility`, the moved member, and members of the source that its signature or body uses, each get the least accessibility that every reference to it needs after the move.
Nothing is narrowed, and every other precondition still applies.

- The result has a warning for each widened declaration, naming its old and new accessibility.
- Refuse if a widening would change more than that declaration's own accessibility, for example an override or interface contract that must change with it.
- Go: exporting an identifier changes its name, so the option does not do it; use [Rename](rename.md) first.
- Python: the option has no effect.

## Creating the target

With `createTarget`, a missing target is created, and the same algorithm and preconditions apply.
Without it, a missing target is refused, and the refusal suggests the option.
If the target exists, the option has no effect.

- The new target goes in its own file next to the member's file, named by the language's conventions.
  Refuse if that file already exists.
- Its namespace, package or module comes from the qualified `target` name.
  Refuse if that would require creating more than the one file, or if a name in it would change what another reference binds to.
- It is the narrowest kind of container for the member (a static class in C#, a final class with a private constructor in Java, a class in C++ and TypeScript, a type with an inherent `impl` in Rust), or a module or package where the target syntax names one.
  Python's syntax is the same for both, so it creates a module for a module-level function or variable, and a class for a member of a class.
- It gets the least accessibility that every reference to it needs.
- The workspace's build must include the new file; refuse if that would require editing project or build files.

## Language-specific rules

### C #

- Extension methods move only to a top-level, non-generic static class.
  Every call written as `x.M()` must still find `M` by extension lookup; a `using` for the target's namespace is added only if the re-binding check passes for the whole file.
- Constants (`const`) move freely.
- `using static Source;` directives that no longer import anything stay.

### Java

- A non-final or non-public field cannot move to an interface.
  References to a static interface method are written `Target.m()`, never through an implementing class.
- Static imports (`import static Source.m;`) are updated; on-demand ones (`import static Source.*;`) gain an explicit `import static Target.m;` only if no other binding in the file changes.

### C++

- Unqualified calls of a namespace-scope function, which argument-dependent lookup may no longer find, become qualified only if the re-binding check passes.
- A static data member or variable with dynamic initialization is refused.
  One with constant initialization (`constexpr`, `constinit`, or other) moves only if it meets the [rule for the member's own initializer](#initialization): refuse a value built through a user-defined conversion, or a constructor run as a conversion, even at compile time.
- `inline`, `static` (internal linkage), anonymous namespaces, and the one-definition rule: a function with internal linkage moves only within its translation unit.

### Python

- A module-level function that moves into a class gains `@staticmethod`; one that moves out of a class loses it.
- Only references through the class or module name itself are rewritten.
  Refuse any reference through an instance, `cls`, `self`, or `type(...)`, because a subclass or an instance attribute may supply the name instead.
- A variable moves only if it is assigned once, at its definition.
- Each free name of a moved function must already resolve in the target module's globals to the same object, or be a name the source binds by an import, which the target then gains (an [import change](#imports)), provided the target does not use that name for anything else.
  A name that the source defines itself is refused, and the refusal suggests moving that name first.
- A new module goes in the source file's directory, so the target's package must be the source's.
  Refuse if the new module could shadow another module: one of the standard library or the environment, or one that an import or a string in the workspace names, under any name the new file may be imported as (a test runner can make a directory an import root, so `tests/helpers.py` may be `helpers`).
- Refuse bodies that use `global`, and decorators other than `@staticmethod`.
- Refuse a new import in a file that, or whose package, the workspace imports by a shorter name (`from pricing import RATE` for `app/pricing.py`): run from there, the names of the workspace may not work.
  This also holds for Move to Module, and for an import of the workspace that it copies into the target.

### TypeScript

- Refuse a static method that uses `this` or `super`: `this` may be a subclass.
- Refuse references through a value of constructor type (`cls.m()` where `cls: typeof Source`).

### Rust

- An associated function moves into an inherent `impl` of the target in the same crate.
- An inherent associated function takes priority over trait methods with the same name; the re-binding check catches calls that would change.
- `use` declarations are updated; a glob import that would now bring in a second item with the same name is refused.
- Item visibility (`pub(crate)`, `pub(super)`, `pub(in path)`) is kept as written; refuse if it would mean something different at the target.

### Go

- Moving between files of the same package is allowed.
- Moving to another package requires the identifier to be exported if anything outside the target package uses it.
  Refuse instead of changing its case; suggest [Rename](rename.md) first.
- Package-level variables move only with constant initializers.

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- A call in the target that bound to an existing overload and would bind to the moved member (`Target.M(long)` versus moved `M(int)`).
- The body uses another member of the source unqualified, and the target has a member with that name.
- The moved body needs an import that the target file lacks.
- A widening that would change what another reference binds to.
- References through subclasses (`Derived.M()`), method groups and function references.
- Static initialization with observable effects; tests record the trace of initializers.
- A member's initializer without observable effects that is not a constant (C# `new List<int>()`, Python `[]`; refused).
- C#: a method that reads a field of the source, whose static initializers have observable effects.
- C++: a declaration in a header with an out-of-line definition; ADL-only calls.
- Python: a subclass that defines the same name; a name that the source imports from a module with and without import effects.
- TypeScript: a module that is only imported for the moved binding.
