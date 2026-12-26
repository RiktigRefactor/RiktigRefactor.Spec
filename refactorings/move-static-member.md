# Move Static Member

Move a static member (a member that needs no instance) from one type or module to another, and update every reference to it, across the whole workspace.

Together with [Make Method Static](make-method-static.md) and [Convert Static Method to Instance Method](convert-to-instance-method.md), this gives Fowler's *Move Method*.

## Input

- A cursor on the declaration of the member, or on any reference to it.
- `target`: the destination, as a qualified name in the language's own syntax (C# `Shop.Pricing`, Java `com.shop.Pricing`, C++ `shop::Pricing`, Python `shop.pricing.Pricing` or a module `shop.pricing`, TypeScript `src/pricing.ts#Pricing` or a module `src/pricing.ts`, Rust `crate::pricing::Pricing` or a module `crate::pricing`, Go an import path `example.com/shop/pricing`).
- `widenAccessibility` (optional, default `false`): allow the move to widen accessibility where it requires it (see [Widening accessibility](#widening-accessibility)).
- `createTarget` (optional, default `false`): create the target if it does not exist (see [Creating the target](#creating-the-target)).
- `allowImportChanges` (optional, default `false`): allow import changes that the tool cannot prove unobservable (see [Imports](#imports)).

The target must be declared in the workspace (unless `createTarget` creates it), and must be a kind of container that can hold the member.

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

Types, operators, constructors, and instance members do not move with this refactoring.

## Algorithm (normative outline)

1. Resolve the member and every declaration of it (a C++ declaration and its out-of-line definition move together).
   Refuse if it is not one of the kinds above, or is not declared in the workspace.
1. Resolve the target.
   Refuse if it is the current container, is not in the workspace (without `createTarget`), or cannot hold the member.
1. Record the binding of every identifier that could be affected:
   every reference to the member, including implicit ones (extension method calls, `using static`, static imports, `from m import f`, `use` paths, ADL);
   every name used in the member's signature and body, which today resolve from the source's scope;
   and every reference anywhere to a symbol with the member's name that is visible in the target, its subtypes, or files that import it.
1. Move the declaration.
   Rewrite names in the signature and body that resolved through the source's scope so they still resolve to the same symbols from the target: qualify the source's other members (`Source.Rate`), and replace self-type references (`Self` in Rust, the class name used unqualified) with the source type.
1. Rewrite every reference: `Source.M` becomes `Target.M`, an unqualified use inside the source becomes `Target.M`, and imports are added or updated.
1. **Re-binding check**: re-bind the result.
   Every recorded reference to the member binds to the moved member; every other recorded reference binds to the same symbol as before, including names in the moved body and calls elsewhere that now see the moved member in an overload set.
   Refuse if any binding changed.
1. Check the refactoring-specific invariants: initialization (below), accessibility, and the import graph.
   With `widenAccessibility`, the widenings are part of the result that the re-binding check examines.

Placement inside the target follows the language's conventions.
Where declaration order matters (C++ namespace scope, Python class and module bodies, TypeScript class static initializers and `const` declarations), the member goes before its first use in the target.

### Imports

Adding or removing an import can run code (Python, TypeScript, Go package initialization) or change other bindings (C# `using`, C++ `#include`).

- Imports are added only when the re-binding check passes over every file that gains one.
- An import change that can change what runs, or when, is made only when it is provably unobservable, by the rules for each language below.
  With `allowImportChanges`, the tool also makes the import changes the move needs that it cannot prove unobservable, and reports a warning for each.
  Without it, it refuses them, and the refusal suggests the option.
  The option lifts only those refusals: the re-binding check, the C++ `#include` rule, and the import cycle rule still apply.
- C++: refuse when a reference site would need an `#include` that it does not already have, directly or transitively; adding a header can define macros that change other code.
- Python: an import runs the module the first time, so adding one can run code earlier or at all, and removing one can stop code from running.
  Without `allowImportChanges`, a file gains an import of a module that it does not already import earlier, or stops importing a module, only when that is provably unobservable:
  the module and the packages that hold it run nothing observable when first imported (only undecorated definitions, constant assignments, and imports of such modules; a module that `createTarget` creates, holding the member and such imports, is one), `from m import x` cannot raise `ImportError`, and no code reads what loading a module changes (`sys.modules`, or a submodule as an attribute of its package).
- TypeScript: when an import is left with no bindings, keep it as `import "./source";` if it was emitted at runtime under the project's compiler options; otherwise remove it.
- Go: unused imports must be removed.
  Refuse if adding or removing an import changes the program's package initialization order, unless every package whose position changes has no `init` functions and only constant package-level initializers.
- Refuse if the move adds an import cycle: Go forbids them, and in Python and TypeScript a cycle changes evaluation order and can expose half-initialized modules.
  In Rust a cycle between the modules of one crate is legal and changes nothing, so it is no reason to refuse; only crates cannot depend on each other in a cycle, and a move stays in one crate.

### Initialization

When static state is initialized is observable, and it is tied to the container:

- Java: using a static method or a non-constant field initializes its class (running static initializers), and only that class.
- C#: a type with a static constructor runs it before first use; a type without one (`beforefieldinit`) runs its field initializers at some point before the first access to one of its static fields.
  Calling a method of such a type is not an access to a field, so it does not start them.
- C++: namespace-scope and static data member variables with dynamic initialization run in an order that depends on the translation unit.
- Python: class and module bodies run when the class statement or import runs; default argument values and decorators run when the `def` runs.
- TypeScript: static fields and `static {}` blocks run when the class definition is evaluated; module top-level code runs on first import.
- Go: package-level variables initialize in dependency order within a package, packages in import order.
- Rust: `const` and `static` items have no runtime initialization, so Rust has no hazard here (lazy statics initialize on first access wherever they live).

So:

- The member's own initializer (field, constant, variable, Python default arguments) must be a constant of the declared type, or a constant where the language or the place has no declared type.
  An initializer that is only free of observable effects is not enough.
- The source's and the target's static initialization must both be free of observable effects.
  Otherwise, using the member could stop triggering the source's initialization or start triggering the target's.
  In Java, these initializers are free of effects too: creating an empty collection, or another object of the JDK whose constructor is known to do nothing that can be observed, without arguments (`new ArrayList<>()`, `new Object()`); and creating an array of a small constant length, or one whose elements are constants or such objects.
- C#: when the member has no storage, only a static constructor in the source or the target is refused, and their static initializers may have any effects.
  A method has no storage, and neither does a property or event whose accessors are written out and do not use `field`.
  A field, an automatically implemented property, a property that uses `field`, and an event without accessors have storage, and follow the rule above.

When code outside the workspace could be using the member, the tool reports the warning [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Safety argument

*What changes:* the container that declares one static member, how references spell it, and possibly imports.
The member's body is the same code, called with the same arguments.

1. *Same references.*
   The re-binding check compares every name in the workspace and in the moved declaration, and the [choices made without a name](../behavior-change-hazards.md#h-2-choices-made-without-a-name) in the moved declaration.
1. *Same initialization.*
   Using the member may stop initializing the source and start initializing the target, so neither may have initialization that can be observed.
   This covers everything that initializing a type triggers: static constructors, all static initializers, and the same for base types and, where the language initializes them, interfaces.
   An initializer is allowed only when it is a constant *of the declared type*, so that no user-defined conversion runs, and no factory, as for a C# interpolated string converted to `FormattableString`.
   In C#, using a member without storage initializes neither type when neither has a static constructor: only an access to a static field can start a `beforefieldinit` type's initializers (ECMA-335 §II.10.5.3.1).
   The fields that the member's body reads and writes stay in the types that declare them, and the body accesses them at the same points as before.
   The runtime may run such initializers earlier than the first access, before the move as well as after it.
   This assumes that the runtime does not choose that earlier time by which type a method is declared in; CoreCLR runs them at the access.
1. *Same role.*
   In the target, the member does not hide, override or implement anything ([H-3](../behavior-change-hazards.md#h-3-relationships-that-no-reference-names)), and has no conventional role there or in the source ([H-4](../behavior-change-hazards.md#h-4-names-the-language-or-runtime-looks-up-by-convention)).
1. *Same context.*
   The body does not depend on its container: access, type parameters, locks on the type object, run-time binding from the container, and attributes the container gives its members.

*Assumptions:* the workspace is the whole program; nothing inspects which type declares the member (see [limitations.md](../limitations.md)).

## Preconditions (refuse otherwise)

- No member with the same name in the target, except overloads (C#, Java, C++) that pass the re-binding check.
- The moved member does not hide, shadow, or override anything it did not before (an inherited static with the same name in the target's base types, a module-level name in Python, a glob-imported name in Rust).
- Every reference to the member can still access it from the target, with its current accessibility; and the body does not use anything the target cannot access (private members of the source, C++ `friend` grants, Rust module-private items, Go unexported identifiers of the source package).
  Widening accessibility is a design change, so the tool refuses unless asked to with [`widenAccessibility`](#widening-accessibility), and the refusal suggests that option.
- The member does not use the source's type parameters (C#, Java, C++ templates, Rust generic `impl`s).
  C#: no field moves out of or into a generic type, since each constructed generic type has its own copy of its static fields.
- The member is not partial (C# partial methods), and has no [role](../correctness-and-refusal-principles.md#members-with-a-role) in the source or the target (such as C# static abstract interface members, Java `main`, or Python `__init_subclass__`).
- No lock is tied to the container: Java `static synchronized`, C# `[MethodImpl(MethodImplOptions.Synchronized)]` on a static method, and `lock (typeof(Source))` in the body all lock the class object, which would change.
- Thread-local storage moves only with its attribute (`[ThreadStatic]`, `thread_local`) intact.
- A reference through an expression (`order.M()` in Java or C++, where `M` is static) evaluates the expression and discards it (in Java, without throwing when it is `null`).
  The rewrite drops the expression, so it must be side-effect free (a local, a parameter, `this`).
- Python: no string that is evaluated as a type names the member, such as the annotation `"typing.Literal[Item.LEVELS]"`, since strings are not rewritten.
- No reference the tool cannot see statically: reflection, string-based lookup, Python `getattr`, TypeScript bracket access with a computed key (see [limitations.md](../limitations.md)).
- No conditional compilation spanning the member or a reference (see [limitations.md](../limitations.md)).
  C#: nor any elsewhere that depends on more than the target framework, as another configuration could give the source or the target a static constructor, or a moved or rewritten name another meaning.
- C#: the member makes no delegate that shares its object, or its `Target`, with one made elsewhere in the source or the target.

## Widening accessibility

With `widenAccessibility`, the tool widens only what the move needs: the moved member, and members of the source that its signature or body uses.
Each gets the least accessibility that every reference to it needs after the move.
Nothing is narrowed, and every other precondition still applies.

- The result has a warning for each widened declaration, naming its old and new accessibility.
- The re-binding check covers the widened declarations, since a more accessible member can join an overload set or hide another name.
- Refuse if a widening would change more than that declaration's own accessibility, for example an override or interface contract that must change with it.
- Go: exporting an identifier changes its name, so the option does not do it; use [Rename](rename.md) first.
- Python has no enforced accessibility, so the option has no effect.

## Creating the target

With `createTarget`, a target that does not exist is created, and the member then moves into it under the same algorithm and preconditions.
Without it, a missing target is refused, so a misspelled name cannot create a type, and the refusal suggests the option.
If the target already exists, the option has no effect.

- The new target goes in its own file next to the member's file, named by the language's conventions.
  Refuse if that file already exists.
- Its namespace, package or module comes from the qualified `target` name.
  Refuse if that would require creating more than the one file, or if a name in it would change what another reference binds to.
- It is the narrowest kind of container for the member (a static class in C#, a final class with a private constructor in Java, a class in C++ and TypeScript, a type with an inherent `impl` in Rust).
  Where the target syntax names a module or package, a module or package is created.
  Python's syntax is the same for both, so Python creates a module for a module-level function or variable, and a class for a member of a class.
- It gets the least accessibility that every reference to it needs.
- The workspace's build must include the new file; refuse if that would require editing project or build files.
- One member moves per request.

## Language-specific rules

### C #

- Extension methods move only to a top-level, non-generic static class.
  Every call site written as `x.M()` must still find `M` by extension lookup; adding a `using` for the target's namespace is allowed only if the re-binding check passes for the whole file, since it can change other extension and type lookups.
- Constants (`const`) move freely: their values are copied into callers at compile time.
- `using static Source;` directives that no longer import anything stay; the tool does not remove them, so other bindings are unchanged.

### Java

- Interfaces hold only `public static final` fields; a non-final or non-public field cannot move to an interface.
  Static interface methods cannot be called through an implementing class, so references must be written `Target.m()`.
- Static imports (`import static Source.m;`) are updated; on-demand static imports (`import static Source.*;`) gain an explicit `import static Target.m;` only if no other binding in the file changes.

### C++

- A namespace-scope function found by argument-dependent lookup may lose that lookup when it moves to another namespace.
  Unqualified calls become qualified calls only if the re-binding check passes.
- Moving a static data member or variable with dynamic initialization is refused (initialization order, see above).
  A `constexpr`, `constinit`, or other constant-initialized variable moves only if its initializer also meets the [rule for the member's own initializer](#initialization).
  Refuse one whose value is built through a user-defined conversion, or a constructor run as a conversion, even when that happens at compile time: it is not a constant of the declared type.
- `inline`, `static` (internal linkage), anonymous namespaces, and the one-definition rule: a function with internal linkage moves only within its translation unit.

### Python

- A module-level function that moves into a class gains `@staticmethod`; one that moves out of a class loses it.
- Only references through the class or module name itself are rewritten.
  Refuse any reference through an instance, `cls`, `self`, or `type(...)`, because a subclass or an instance attribute may supply the name instead.
- A variable moves only if it is assigned once, at its definition.
  `from source import x` copies the binding at import time, so a variable rebound later behaves differently depending on where it lives.
- A moved function's free names resolve in the target module's globals.
  Each one must already resolve there to the same object, or be a name the source binds by an import, which the target then gains (an import change, above), provided the target does not use that name for anything else.
  A name that the source defines itself is refused, and the refusal suggests moving that name first: the target would have to import the source, which ties them together and often forms an import cycle.
- A new module goes in the source file's directory, so the target's package must be the source's.
  Refuse if the new module could shadow another module: one of the standard library or the environment, or one that an import or a string in the workspace names, under any name the new file may be imported as (a test runner can make a directory an import root, so `tests/helpers.py` may be `helpers`).
- Refuse bodies that use `global`, and decorators other than `@staticmethod`.

### TypeScript

- A static method that uses `this` or `super` is refused: `this` is the class it was called through, which may be a subclass.
- References through a value of constructor type (`cls.m()` where `cls: typeof Source`) are refused.
- Function declarations are hoisted and `const` declarations are not; a `const` moves only before its first use in the target module.

### Rust

- An associated function moves into an inherent `impl` of the target in the same crate.
  `Self` in its signature and body is rewritten to the source type.
- An inherent associated function takes priority over trait methods with the same name; the re-binding check catches calls that would change.
- `use` declarations are updated; a glob import that would now bring in a second item with the same name is refused.
- Item visibility (`pub(crate)`, `pub(super)`, `pub(in path)`) is kept as written, which is relative to the module, so refuse if it would mean something different at the target.

### Go

- Moving between files of the same package changes nothing and is allowed.
- Moving to another package requires the identifier to be exported if anything outside the target package uses it.
  Refuse instead of changing its case; suggest [Rename](rename.md) first.
- Package-level variables move only with constant initializers.

## Edge cases that must be handled (tests required)

- A call in the target that bound to an existing overload and would bind to the moved member (`Target.M(long)` versus moved `M(int)`).
- A member in the target's base type with the same name, which the moved member would hide.
- The body uses another member of the source unqualified, and the target has a member with that name.
- The moved body needs an import that the target file lacks.
- A `private` member that moves, and a body that uses a `private` member of the source: refused without `widenAccessibility`, widened to the least needed level with it.
- A widening that would change which overload or name another reference binds to.
- A missing target with and without `createTarget`; a new type name that would change what an existing reference binds to; an existing file at the new file's path.
- References through subclasses (`Derived.M()`), through `using static` / static imports / `from m import f` / `use` paths, and through method groups or function references.
- Static initialization with observable effects in the source, the target, and the member's initializer; tests record the trace of initializers.
- A member's initializer that has no observable effects but is not a constant, such as C# `new List<int>()` or Python `[]`, and a constant that a user-defined conversion converts to the declared type (refused).
- C#: static initializers with observable effects in the source and the target, for members with and without storage, and for a method that reads a field of the source.
- Java `expr.m()` with a side-effecting `expr`, and with `expr` evaluating to `null`.
- C# extension method calls after the move, with and without the target namespace imported.
- C# static field of a generic type.
- C++ declaration in a header with an out-of-line definition; ADL-only calls.
- C++ `constexpr`, `constinit`, or constant-initialized member or variable whose value is built through a user-defined conversion, or a constructor run as a conversion (refused).
- Python: a reference through `self`, a subclass that defines the same name, a module that would need a new import, a moved function whose body uses a global of the source module.
- Python: a body that uses a name the source imports, from a module with no import effects and from one with them, with and without `allowImportChanges`; a target module that `createTarget` creates, and one whose name would shadow a standard module.
- TypeScript: a module that is only imported for the moved binding, an import cycle, a static method using `this`.
- Rust: `Self` in the body; a trait method with the same name; glob imports.
- Go: package initialization order; unexported identifiers; an import cycle.
