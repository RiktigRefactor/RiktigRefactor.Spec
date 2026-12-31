# Limitations

An entry is a deliberate, acceptable limit that useful refactoring needs, never added because a test or a fuzzed project failed.

## Not part of "behavior"

Performance, memory and allocations, stack depth, the contents of exception stack traces, and compiler warnings are **out of scope**.

- A refactoring may add or remove a compiler warning, also where a build treats it as an error, but writes a form that adds none where there is one.
- Recursion through an extracted function reaches a stack limit at a smaller depth.

## Reflection and dynamic access

Code we cannot see statically is not accounted for: reflection, `eval`/`exec`, `getattr`/`setattr` with computed strings, serialization by member name, external callers of public APIs, and generated code.
[Dynamic access that the tool detects](correctness-and-refusal-principles.md#dynamic-access-by-name) and [binding at run time that is part of the language](behavior-change-hazards.md#h-5-binding-at-run-time) are.

Also not accounted for:

- Code outside the workspace's source that assigns the locals of a running function, such as a debugger, or an installed package that writes through Python's `f_locals`.
- Code that finds a function by a computed name and reads its annotations, or that deletes or replaces the name of a type, such as `drop.__globals__.pop("Any")`, after which a `def` that evaluates the type fails ([Add](refactorings/add-type-annotation.md#safety-argument) and [Change Type Annotation](refactorings/change-type-annotation.md#safety-argument)).
- Code that replaces the marker, a base class or a metaclass while the program runs, or that copies or lists all attributes of a function, which can have `__override__` then ([Add Override Marker](refactorings/add-override-marker.md#safety-argument)).
- Code that walks the stack to find its caller's class or method, in code that was moved.
- Reflection on compiled code: Python `__code__`, `gi_code` and other code objects run with other globals (`types.FunctionType(f.__code__, other_globals)`), which may not find a new function by its name, `dis`, `sys.monitoring`, and their equivalents.

### Names as text

A rename changes the names that reflection gives as text, which the tool does not detect:

- C#: `typeof(T).Name`, and the names that libraries take from it, such as the default name of an `EventSource`; member and parameter names in expression trees, such as `b => b.Count`.
- Java: `getClass().getName()`, `Enum.name()`, a record's `toString()` where [its use is not visible](refactorings/rename.md#generated-text), and Java serialization's field names.
  Also what code compares with `Method.getName()`, as a `Proxy` handler or a `switch` does, where a string that equals the old name gets a warning.
- TypeScript and JavaScript: a function's or class's `.name`, including names inferred from the variable a function is assigned to.
- Rust: output of `#[derive(Debug)]` where [its use is not visible](refactorings/rename.md#generated-text), `std::any::type_name`, and serialization derives such as serde's.
- Go: `%+v` and `%T` output, `reflect`, and `encoding/json` field names when a field has no tag.

### Frameworks

No refactoring refuses because of a framework's or library's own rules, since a tool can't know them all: a member that it finds by its name, a naming convention, an annotation or an attribute (`upgrade` in an Alembic migration, a field that Jackson maps), JUnit running only test methods that are not static, or a mocking library replacing a module by its path.
Names that the language, its runtime, its standard library or packaging metadata look up [are accounted for](correctness-and-refusal-principles.md#members-with-a-role).

### Listing members

Reflection that lists members (Python `dir`, `inspect.getmembers`, `vars`, `globals()`, `help`, `pydoc`, `module.__dict__`; .NET `GetMembers`, `GetFields`, `GetMethods`; Java `getDeclaredFields`, `getDeclaredMethods`) sees members that moved, have another name, or were added, such as the function that Extract Method creates, also when another process lists them.
A name is protected only where code spells it (see [H-5](behavior-change-hazards.md#h-5-binding-at-run-time) and [H-6](behavior-change-hazards.md#h-6-names-in-strings)); reaching a module or type as a value is not by itself a reason to refuse.

## Line numbers change

Line numbers seen at run time can differ: C# `[CallerLineNumber]`, C++ `__LINE__` and the line and column of `std::source_location`, Python traceback and `inspect` line numbers, and their equivalents.
The tool does not refuse or warn, with or without [`allowCallerInfoChanges`](correctness-and-refusal-principles.md#caller-information).
This includes what is keyed on a line or a frame: Python `warnings` (`stacklevel`, and the filter that shows a warning once per line) and `logging` (`stacklevel`, `funcName`).

## Programs that read their own source

No refusal or warning where a program reads its own text at run time, comments and layout included: Python `inspect.getsource` and `linecache`, a JavaScript function's `toString()`, a source file opened by its path, or what the compiler takes from comments, such as the XML documentation file of C#.

## TypeScript types that the program does not keep

The TypeScript tool trusts the type of an expression to tell a primitive (a number, string, boolean, `null` or `undefined`) from an object, because every other rule would refuse nearly all code.
So it does not account for a value that has another type at run time, through `any`, a type assertion, or unchecked data such as from `JSON.parse`.

- It does not trust the type where the program visibly asserts that an object is a primitive.
- Types are never proof that a value is not `null` or `undefined` where a page asks for a proof.

## Threads

The tool assumes that a local variable is not written by another thread unless a closure or a reference makes that possible, and that the program has no data races on the state a refactoring touches.
Moving code does not add or remove synchronization.

## Values that flow with the execution

A C# `async` method puts the values of every `AsyncLocal` back when it returns, and with them the current culture and `Activity`.
Extract Method and Extract IIFE of [a selection that awaits](refactorings/extract-iife.md#a-selection-that-awaits) refuse a change of such a value that they find in the code of the workspace, but not one in a library method, after which the code after the call sees the old value.

With a synchronization context that is not `SynchronizationContext.Current` while it runs its callbacks, unlike those of the known frameworks, the code after the call can go on in the context though the selection had left it.

## Code after an extracted `await` can run one callback later

Extract Method and Extract IIFE of [a selection that awaits](refactorings/extract-iife.md#a-selection-that-awaits) add one more `await` in C#, that of the new function.
A callback that was already waiting, such as an input event, can then run before the code after the call instead of after it.
This needs a selection that really suspends, `await`s without `ConfigureAwait(false)`, and a context that gives each callback a new copy of itself, as that of WPF does by default (that of Windows Forms does not), or a custom `TaskScheduler` that never runs a task inline.
The tool neither refuses nor warns, since the code does not show which context will be current.

## Rename: symbols only

Rename does **not** update comments, documentation, or string literals.

## Rename: names captured as strings change

A rename changes, by design, the strings that the language makes from names: C# `nameof`, `[CallerMemberName]` and `[CallerArgumentExpression]`, C++ `__func__` and `std::source_location::function_name()`.

- In C#, it does so without asking only where the string is not data: see [Names that may become data](refactorings/rename.md#names-that-may-become-data).
- A string that the compiler or the runtime itself acts on is not covered: a rename that would change the entry point of a `[DllImport]` or the symbol of a `[Conditional]` through `nameof` is refused.
- Renaming an enum member changes its name as text: `ToString()`, `Enum.Parse`, and serializers that write enum names use the new name.
- Where a type's conversion to text is generated and contains the name of the type or of its members, such as that of a C# record, renaming them changes that text.
  The tool refuses or warns only where it [sees the text used](refactorings/rename.md#generated-text), not where the text is reached through a more general static type, such as an interface or a type parameter, through a collection or tuple, or by reflection, serializers or telemetry.

## Moved members: the container is visible

Moving a member (Move Static Member, Convert Static Method to Instance Method) changes the type or module that reflection reports for it: C# `DeclaringType`, Java `getDeclaringClass()`, Python `__module__` and `__qualname__`, and stack traces.
Python pickles written before the move may no longer load.

In Java, the member leaves the annotations of its old class, of the classes around it and of its package, and comes under the new ones.
No refactoring refuses because code or a framework that reads them then treats it differently.
A compiler warning that the old class's `@SuppressWarnings` or `@Deprecated` suppressed in the moved code is suppressed on the member, but uses of the member lose the deprecation warning that a `@Deprecated` old class gave them.

## Extracted definitions: the qualified name changes

A Python function or class that a selection defines, also one that it returns, has the new function in its `__qualname__` after Extract Non-capturing Lambda / IIFE or Extract Method: `decorate.<locals>.wrapper` becomes `decorate.<locals>._extracted1.<locals>.wrapper` or `extracted.<locals>.wrapper`.
The name shows in `repr` and in the messages of exceptions, unless `functools.wraps` replaces it.

Java numbers anonymous and local classes in the order of the file (`Main$1`, `Main$2`), so a refactoring that moves, copies or deletes one can change the name that `getClass().getName()` gives it, or another.

## Changed signatures and external callers

Callers outside the workspace are not updated; the tool warns where there could be some (see [Visible outside the workspace](correctness-and-refusal-principles.md#visible-outside-the-workspace)).

The tool does not account for code that inspects the number and names of a function's parameters: JavaScript `Function.length`, Python `inspect.signature`, and reflection over parameters.

## Files that are not source

A tool reads the program's source, as the language's build or import system finds it, and the files that it lists as able to name the program's symbols, such as build files.
Other code under the workspace is outside the program: installed packages and virtual environments, caches and compiled output, the data of version control, and files that the program runs by their path at run time, such as a file of another suffix given to `exec`.

Packaging metadata, `META-INF` entries, configuration and build files, and code of another language that is compiled with the program can name its symbols.
A tool refuses a change that takes away a name that it finds there in use.

Each language repo lists the files and directories that it does not read, the files in which it looks for names, and what it takes for a use; a name given in another way, such as a method's name alone, is not noticed.

## Files with several names

A symbolic link, a Windows junction or a hard link gives a file another name, directly or through a directory around it.
A tool need not find that out, nor check the change for the code that uses the other names:

- An edit to a hard-linked file also changes the file under its other names, perhaps in another project.
- After a rename through one name, imports through another name can break.

A tool may still treat the names as one file or refuse, as with [`several-file-names`](request-and-result-protocol.md#result).

This does not cover [a file that several projects compile](correctness-and-refusal-principles.md#code-that-is-compiled-more-than-once), nor allow writing [through a link to a file outside the workspace](library-cli-mcp-and-editor-interfaces.md#writing-files).

## When the runtime prepares code

A runtime that compiles a function when it is first called, such as .NET, then loads the types and assemblies it names and interns its string literals.
For code moved into another function this happens later or never, which is out of scope: a `TypeLoadException`, `AppDomain.AssemblyLoad` and `GetAssemblies`, `string.IsInterned`, and `ReferenceEquals` with a string the program interned itself.
[Static initialization](behavior-change-hazards.md#h-14-initialization-of-the-types-or-modules-involved) is behavior.

## Values that the language does not allow

The tool does not account for a value that only unsafe code, a reinterpreted memory layout or native code can make:

- A `bool` that is neither 0 nor 1, such as one from a `bool*`, a C# struct whose fields overlap, or interop.
  C# can combine the two tests of `if (a && b)` with a bitwise `and`, unlike `if (a) { if (b) ... }`, which matters to [Split And-Condition](refactorings/split-and-condition.md) and [Join Nested Ifs](refactorings/join-nested-ifs.md).
- A string whose characters are overwritten, such as through C# `MemoryMarshal.AsMemory`.
- A pointer or reference that is used after what it points to may have moved or ended, such as a C# pointer kept after its `fixed` statement ends.

## Expression trees rewritten into assignments

A C# expression tree that reads a local variable or parameter holds the variable itself, so code can rewrite the tree into an assignment to it (`Expression.Assign`) and run that.
The tool does not account for it, since refusing every read in a tree would refuse ordinary queries, such as `db.Users.Where(u => u.Id == id)`.

## Object identity of equal literals

Moving a literal, or giving one evaluation of it to several uses, can change whether two equal values are the same object, when they come from literals of an immutable type: numbers, strings, characters, and tuples of these.
Python's `is` and `id`, `==` on boxed numbers in Java, and `ReferenceEquals` on boxed values in C# show it.
No refactoring refuses because of it, in any language.

Making or sharing an object that can change, or that a call creates, is [behavior](behavior-change-hazards.md#h-12-identity-of-objects-and-functions).

## When the runtime frees an object

An object that garbage collection or reference counting frees can be finalized earlier, later or in another order, which a finalizer (Python `__del__`, C# `~T()`), a weak reference or its callback, Java's `Cleaner`, or JavaScript's `FinalizationRegistry` can see.
No refactoring accounts for it, in any language, also where the time is predictable, as in CPython.
The exception is [Remove Unused Returned Value](refactorings/remove-unused-returned-value.md#the-end-of-the-value).

Cleanup that the language ties to a place in the code is behavior: C++ destructors, Rust `Drop`, C# and TypeScript `using`, Java `try`-with-resources, Python `with`, and Go `defer`.

## Conditional compilation

`#if` (C#) and preprocessor conditionals/macros spanning a selection (C++) are **not supported** for now: selections or renames that touch conditional regions are refused.

## Other build configurations

A tool loads the workspace in one configuration, on one platform, with every target framework.
It refuses:

- a project that may compile different source files in another configuration, as far as its own build files tell; those of the SDK and of packages are not read;
- a project whose own targets may give the compiler files or options that are not loaded.

[Change Comment and Remove Comment](refactorings/change-comment.md#c-rules) refuse such a project only where what is not loaded could notice the comment.

Anything else that depends on the configuration is not accounted for: references, compiler options, and properties given on the build's command line.
This includes code elsewhere that `#if` compiles differently there, such as a `using` alias that names another type or a method with other parameters, except where the page of a refactoring says that it refuses.

Where a tool accepts `#if` because the build files define its symbol in every configuration, these can still compile the code without the symbol:

- a configuration or platform that only the build's command line names, or only a solution that is not loaded;
- `DefineConstants` given on the command line, which replaces what the build files say;
- a project that is not loaded and compiles the same file, such as through a link, without defining the symbol.
  Load the solution that has both.

## Files that the build writes

A tool does not edit a file that it can recognize as generated: by its name, its header, its directory, or because a build file names it as something the build may write.
It refuses a refactoring that would have to, with `generated-code`.
A file that the build overwrites without any of these signs is treated as source, so the next build undoes the change in it.

## Static Analyzers

A tool checks that the compiler accepts the change, not what analyzers report about it.
A build that treats an analyzer's diagnostic as an error, such as a style rule or a C# trimming warning, can fail after a refactoring, though behavior is preserved.

## Language versions

The Python tool supports Python 3.5 and later when installed with npm, and Python 3.7 and later when installed from PyPI, and checks a change against [one version](correctness-and-refusal-principles.md#one-version-at-a-time) only.
For now, the other tools target only the latest stable version of their language; support for older versions is [planned](correctness-and-refusal-principles.md#language-versions).

## Trivia

Whitespace and comments inside the edited region cannot always be preserved (see [Trivia](correctness-and-refusal-principles.md#trivia)).
