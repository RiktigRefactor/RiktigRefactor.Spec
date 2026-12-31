# Hazards

The ways a refactoring can change behavior while every name still refers to the same declaration.
There is one list for all languages and refactorings, so a hazard learned in one place is checked everywhere.

## How to use it

- Every refactoring answers every hazard, in every language that implements it.
  Each language repo keeps its answers in `docs/hazards.md`.
- An answer is one of:
  - **Cannot arise**, with the reason.
  - **Refused** or **Preserved**, naming the check that does it and a test case that fails without that check.
  - **Limitation**, linking the entry in [limitations.md](limitations.md) that covers it.
- "We have not seen it" is not an answer.
- When a behavior change is found, first find its hazard here, or add one.
  Then re-read the answers of every refactoring to that hazard, not only the one that failed.
- IDs are stable: a hazard is never renumbered, and a removed one leaves its number unused.

## Which names mean what

### H-1: Capture, hiding and overloads

A name binds to another declaration, or an overload set gains or loses a candidate.
A name can also stop being a name: a word that is a keyword only in some places, such as C# `field`, `not` and `_`, is parsed differently there.
This is what the [re-binding check](correctness-and-refusal-principles.md#verification-after-transformation) compares, and it must compare the changed text parsed again, not the tree the tool made.
Sometimes the analysis API can't say what a name refers to, although the compiler knows, such as a name in the size of a C# `fixed` buffer.
The check would then compare nothing with nothing and wrongly pass, so such a name is refused.

### H-2: Choices made without a name

The compiler or runtime picks a declaration for code that does not spell it: constructors, operators, conversions, indexers, deconstruction, enumeration, disposal, awaiting, interpolated-string handlers, collection builders.
The re-binding check must compare these too, or the refactoring must refuse where they can change.
An analysis API may not tell all of them; where the compiler writes code that can be compared, comparing it before and after a rename or a move finds them all.

### H-3: Relationships that no reference names

Which member overrides which, and which member fills an interface slot.
A member that gains a name, a signature, or a container can start to override or implement something, and one that loses them can stop.
Includes default interface members, explicit re-implementation, `static virtual` members, and members of library types.

### H-4: Names the language or runtime looks up by convention

Entry points, `Dispose`, `GetEnumerator`, `toString`, dunder methods, finalizers, serialization hooks, module initializers.
Types count as well: a compiler can recognize an attribute or a type by its full name, such as `System.Diagnostics.ConditionalAttribute`, also when the workspace declares it.
So do members that only compiled code calls, such as those of a C# `async` method builder, and members matched by name with something else, such as a property with the positional parameter of its record.
A member can gain or lose such a role by its name, its signature, or its container.

### H-5: Binding at run time

Code that binds by spelling or by run-time type as part of the language: C# `dynamic`, every Python attribute and global lookup, JavaScript property access.
This is the language's own name lookup, not reflection, so it is refused or proven, not documented away.
It includes a name that the runtime resolves again by other rules than the compiler's, such as a named argument of a .NET attribute, or a Python annotation kept as a string and evaluated in other globals.

### H-6: Names in strings

A string that a library resolves to a declaration: `getattr(x, "name")`, `mock.patch("module.name")`, `nameof`-like attributes.
A string literal that spells an affected name in a form the language's common libraries resolve is refused (see [Dynamic access by name](correctness-and-refusal-principles.md#dynamic-access-by-name)).
The lookup may ignore case, as C# reflection can, and the string may be the name that an object was given when it was made, as in Python's `Point = namedtuple("Point", ...)`, which `pickle` looks up.
Names computed at run time are a [limitation](limitations.md#reflection-and-dynamic-access).
Files that are not source can give names too, such as packaging metadata, `META-INF` entries, configuration files and code of another language that is compiled with the program (see [Files that are not source](limitations.md#files-that-are-not-source)).

## What is evaluated

### H-7: Order and count

An expression runs earlier, later, twice, or not at all, including conversions and property reads that look like plain values.
Something that no expression shows can run before the first argument or operand, such as the initialization of the class whose static method is called, or the check that a receiver is not null, so code that is moved in front of it changes the order.

### H-8: Arguments that are not always evaluated

Short-circuit operators, conditional expressions, `[Conditional]` methods, interpolated-string handlers that skip their holes, macros, default arguments.

### H-9: Constants

An expression stops being a compile-time constant, or becomes one.
That changes implicit conversions, overload resolution, string interning, constant folding, reachability, definite assignment, `dynamic` binding, and what a `switch` or an attribute accepts.

### H-10: Arithmetic context

Checked or unchecked arithmetic, integer width, and floating-point evaluation differ at the new place.

## Which object

### H-11: Copies of values

A variable is replaced by a copy of its value, so a later write to one is not seen through the other: structs, by-reference variables, pointers, spans, closures, `ref` returns, boxing.
The write can be in a member that the code does not name, such as a getter called by a pattern.
A reference can be made without saying so: a C# operator or conversion with an `in` parameter, and an extension that a pattern, a deconstruction or a loop calls, get a reference to the variable itself.
A closure can be written without looking like one: the clauses of a C# query are lambdas, and can assign what they capture.

### H-12: Identity of objects and functions

A new object, function or type is created where one was shared, or the reverse: lambdas and delegates (which can be equal as long as they capture the same object), interned strings, literals, classes created in a function.
This includes a change that only reference identity shows, where the delegates still compare equal.
What a lambda captures can depend on the other lambdas around it: in C#, one that uses only `this` is a method of the object that holds the captured variables of the member, if there are any, so moving another lambda away changes its identity.
The [identity of equal immutable literals](limitations.md#object-identity-of-equal-literals) is a limitation.

### H-13: Lifetime

When an object is destroyed, disposed or collected changes.
Deterministic destruction (C++ destructors, `using`, Python context managers) is behavior; [when the runtime frees an object](limitations.md#when-the-runtime-frees-an-object) is a limitation.
The storage of a local can also end earlier, and a C++ compiler can start or stop building a local in place as the function's result.

## When things run

### H-14: Initialization of the types or modules involved

Static constructors, static initializers, class bodies, module top levels, including those of base types, interfaces, and modules imported indirectly.
A constant-looking initializer can run code through a user-defined conversion.

### H-15: Failure

An exception is raised at another point, has another type, or leaves variables in another state, because writes that had happened are lost.

### H-16: Suspension and concurrency

Code moves across an `await`, a `yield`, or a lock, or a variable that another thread can write is read at another time.
An `await` can also be added without being written: `return` with a value in a TypeScript async generator awaits it, and `return` without one does not.

## Where code lives

### H-17: Access, linkage and scope of the new place

Private and protected access, nullable and `unsafe` contexts, `checked` options, pragmas, file-local types, and type parameters of the old container.
Code can also depend on the class or module that it is in without naming it, such as Java's `MethodHandles.lookup()` or a reflective call, whose access checks use the calling class.
A library can also ask which module or function calls it, as Python's `namedtuple` and `importlib.resources.files()` without an argument do, and .NET's `Assembly.GetCallingAssembly` and `MethodBase.GetCurrentMethod`, so code moved to a new function or module is seen differently.

### H-18: Attributes and markers tied to a declaration

Attributes, decorators, locks on the type object, thread-local markers, and attributes that the new declaration inherits from its container.

### H-19: Code the tool does not see in this configuration

Conditional compilation, also [next to the code that changes](correctness-and-refusal-principles.md#conditional-code-around-a-statement), other target frameworks, source files that only some build configurations compile, generated code, files that the build writes, linked files, files that do not parse.

### H-20: Where code runs, seen from inside

Line numbers, stack frames, stack depth, `__name__`, reflection over members, caller information.
Almost every edit changes some of these, so they are [limitations](limitations.md), except [caller information](correctness-and-refusal-principles.md#caller-information) and the cases the limitations page names.
A position that the compiler resolves to a declaration or a call, such as C# `[InterceptsLocation]`, is not one of them.

### H-21: Comments that something reads

A comment that the compiler or runtime acts on, such as `// @ts-ignore`, a Python encoding declaration or Javadoc `@deprecated`, is changed, dropped, or moved away from the code it is about.
The text of a comment can also end it early or hide the code after it, and a comment can separate tokens or count as a line break.
See [Comments that the language reads](refactorings/change-comment.md#comments-that-the-language-reads).

### H-22: Files and types found by listing

A new file or type is picked up by code or a tool that lists a directory or the modules of a package, or finds types by reflection, such as a plugin loader, a test runner or a serializer.
No name in the program refers to it.
