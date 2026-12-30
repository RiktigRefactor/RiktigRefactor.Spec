# Limitations

No refactoring preserves *every* possibly observable behavior, so we must deliberately and carefully identify the limitations of refactoring if it's going to be useful.
An entry is added here because it's a deliberate, acceptable limitation necessary to make useful refactoring, never because a test or a fuzzed project failed.

## Not part of "behavior"

Performance, memory and allocations, stack depth, the contents of exception stack traces, and compiler warnings are **out of scope**.
A refactoring may add or remove a compiler warning (a C# nullable warning, a Python `SyntaxWarning`), which a build that treats warnings as errors could observe.
When the refactoring can be written in a form that adds no warning, the tool writes that form; when it cannot, it still proceeds rather than refusing.
For example, Extract Non-capturing Lambda / IIFE adds a stack frame and may allocate a delegate; code that inspects stack traces could observe that.
The frame counts for each level of a recursion too, so code that recurses through an extracted function overflows the stack, or reaches a limit such as Python's `sys.setrecursionlimit`, at a smaller depth than before.
We do not consider this a behavior change.

## Reflection and dynamic access

Code we cannot see statically is not accounted for: reflection, `eval`/`exec`, `getattr`/`setattr` with computed strings, serialization by member name, external callers of public APIs, and generated code.
Where the tool can detect a likely dynamic access to an affected symbol (e.g. a string literal equal to the old name passed to a reflection API, or `getattr` in Python), it refuses (see [Dynamic access by name](correctness-and-refusal-principles.md#dynamic-access-by-name)).
It cannot detect all such cases.
This includes code outside the workspace's source that assigns the locals of a running function, such as a debugger, or an installed package that writes through Python's `f_locals`.
[Add Type Annotation](refactorings/add-type-annotation.md#safety-argument) and [Change Type Annotation](refactorings/change-type-annotation.md#safety-argument) do not look for dynamic access: code that finds a function by a computed name and reads its annotations sees the new ones.
Nor do they look for code that deletes or replaces the name of a type, such as `drop.__globals__.pop("Any")`: where Python evaluates the type, the `def` then fails.
[Add Override Marker](refactorings/add-override-marker.md#safety-argument) does not look for code that replaces the marker, a base class or a metaclass while the program runs, or that copies or lists all attributes of a function, which can have `__override__` then.

Reflection also observes names as text, and a rename changes that text.
The tool does not detect these cases:

- `typeof(T).Name`: it returns the new type name, and so do the names that libraries take from it, such as the default name of a C# `EventSource`.
- Member and parameter names seen through expression trees: for `b => b.Count`, code that prints or inspects the tree sees the new names after the rename.
- Java: `getClass().getName()`, `Enum.name()`, a record's `toString()` where [its use is not visible](refactorings/rename.md#generated-text), and Java serialization's field names.
  Also what code compares with `Method.getName()`, as a `Proxy` handler or a `switch` does, where a string that equals the old name gets a warning.
- TypeScript and JavaScript: a function's or class's `.name`, including names inferred from the variable a function is assigned to.
- Rust: output of `#[derive(Debug)]` where [its use is not visible](refactorings/rename.md#generated-text), `std::any::type_name`, and serialization derives such as serde's.
- Go: `%+v` and `%T` output, `reflect`, and `encoding/json` field names when a field has no tag.

Binding at run time that is part of the language is not reflection, and is not excluded: C# `dynamic`, and Python's own attribute and global lookups, are refused or proven (see [H-5](behavior-change-hazards.md#h-5-binding-at-run-time)).

Names that a framework or library expects are not accounted for: a function or member that it finds by its name, by a naming convention, or through an annotation or attribute, such as `upgrade` in an Alembic migration, a field that Jackson maps, or the fields that Mockito injects.
The same goes for any other rule of a framework, such as JUnit running only test methods that are not static, or a mocking library replacing a module by its path: every framework has its own rules, and a tool can't know them all, so no refactoring refuses because of one.
The names that the language, its runtime and its standard library look up still are (see [Members with a role](correctness-and-refusal-principles.md#members-with-a-role)), and so are the names that packaging metadata of the workspace gives.

Reflection that lists members (Python `dir`, `inspect.getmembers`, `vars(obj)`; .NET `GetMembers`, `GetFields`; Java `getDeclaredFields`, `getDeclaredMethods`) sees members that moved or have another name.
It also sees members that a refactoring adds, such as the function Extract Method creates or the constant Extract Constant creates: a listing of a module or type (`vars(module)`, `globals()`, `dir`, `help`, `pydoc`, `module.__dict__`, `GetMethods`) has one more entry, also when another process lists it.
The tool does not account for it.
A name is protected only where code spells it (see [H-5](behavior-change-hazards.md#h-5-binding-at-run-time) and [H-6](behavior-change-hazards.md#h-6-names-in-strings)); reaching a module or type as a value is not by itself a reason to refuse.

So is code that walks the stack to find its caller's class or method, which finds another one in code that was moved.

Reflection on compiled code is not accounted for either: Python `__code__`, `gi_code` and other code objects run with other globals (`types.FunctionType(f.__code__, other_globals)`), `dis`, `sys.monitoring`, and their equivalents.
Code moved into a new function calls it by name, which such a copy may not find.

## Line numbers change

Refactorings add, remove and move lines, so line numbers seen at run time can differ: C# `[CallerLineNumber]`, C++ `__LINE__` and the line and column of `std::source_location`, Python traceback and `inspect` line numbers, and their equivalents in other languages.
The tool does not account for code that depends on them, and does not refuse or warn, with or without [`allowCallerInfoChanges`](correctness-and-refusal-principles.md#caller-information).
This includes what is keyed on a line or a frame: Python `warnings` (`stacklevel`, and the filter that shows a warning once per line) and `logging` (`stacklevel`, `funcName`).

## Programs that read their own source

A program can read its own text at run time, comments and layout included: Python `inspect.getsource` and `linecache`, a JavaScript function's `toString()`, or a source file opened by its path.
So can what the compiler takes from comments, such as the XML documentation file of C#.
The tool does not account for it, and does not refuse or warn.

## TypeScript types that the program does not keep

TypeScript checks types when it compiles, and nothing checks them when the program runs.
The TypeScript tool trusts the type of an expression to tell a primitive (a number, string, boolean, `null` or `undefined`) from an object, because every other rule would refuse nearly all code.
So it does not account for a value that has another type at run time, because it came through `any`, a type assertion, or unchecked data such as the result of `JSON.parse`.
An object in the place of a number, for example, can run its `valueOf` in arithmetic that the tool takes to have no effect.

Where the program visibly asserts that an object is a primitive, the tool does not trust the type.
Types are never proof that a value is not `null` or `undefined` where a page asks for a proof, as [Make Method Static](refactorings/make-method-static.md#evaluation-order-and-the-null-receiver) does for a receiver.

## Threads

The tool assumes that a local variable is not written by another thread unless a closure or a reference makes that possible, and that the program has no data races on the state a refactoring touches.
Moving code does not add or remove synchronization; a program that depends on an unsynchronized race can behave differently.

## Values that flow with the execution

A C# `async` method puts the values of every `AsyncLocal` back when it returns, and with them the current culture and the current `Activity`.
Extract Method and Extract IIFE of [a selection that awaits](refactorings/extract-iife.md#a-selection-that-awaits) refuse a change of such a value that they find in the code of the workspace.
A library method can change one too, and nothing but its documentation says so.
Code after the extracted call then sees the old value.

An awaited function also captures the current synchronization context.
With one that is not `SynchronizationContext.Current` while it runs its callbacks, unlike those of the known frameworks, the code after the call can go on in the context though the selection had left it.

## Code after an extracted `await` can run one callback later

Extract Method and Extract IIFE of [a selection that awaits](refactorings/extract-iife.md#a-selection-that-awaits) add one more `await` in C#: that of the new function.
With some synchronization contexts, the code after the call is then queued once more, when the new function completes, instead of running on in the callback that resumed the selection.
A callback that was already waiting in the queue, such as an input event or another `await`, then runs before that code instead of after it.

This happens when all of these hold:

- the selection really suspends;
- its `await`s have no `ConfigureAwait(false)`;
- the context gives each callback a new copy of itself, as that of WPF does by default, so the captured context is not the same object as the current one.
  A custom `TaskScheduler` that never runs a task inline does the same.

The context of Windows Forms is one object, and a program without a context is not affected.

The code still runs in the same context, and its results are the same, unless the program depends on the order of queued callbacks.
The tool neither refuses nor warns, because nothing in the code at hand shows which context will be current.

## Rename: symbols only

Rename updates symbols and their references.
It does **not** update comments, documentation, or string literals.

## Rename: names captured as strings change

Some language features turn a name into a string at compile time: C#'s `nameof`, `[CallerMemberName]`, and `[CallerArgumentExpression]`.
A rename changes those strings, by design, so they keep matching the source.
In C#, it does so without asking only where the string is not data: see [Names that may become data](refactorings/rename.md#names-that-may-become-data).
Likewise, renaming a C++ function changes what `__func__` and `std::source_location::function_name()` give inside it.
For example, renaming `customer` to `client` in `ArgumentNullException.ThrowIfNull(customer)` changes the exception's parameter name from `"customer"` to `"client"`.
A string that the compiler or the runtime itself acts on is not covered: if a rename would change the entry point of a `[DllImport]` or the symbol of a `[Conditional]` through `nameof`, it is refused.
Renaming an enum member likewise changes its name as text: `ToString()`, `Enum.Parse`, and serializers that write enum names (such as JSON) use the new name.
Where a type's conversion to text is generated and contains the name of the type or of its members, such as that of a C# record, renaming them changes that text.
The tool refuses or warns only where it [sees the text used](refactorings/rename.md#generated-text).
It does not detect text reached through a more general static type, such as an interface or a type parameter, through a collection or tuple, or by reflection, serializers or telemetry.
Code that depends on the exact text, such as tests that compare error messages, tools that parse logs, or stored data and config files that contain these names, may see a difference.

## Moved members: the container is visible

Moving a member (Move Static Member, Convert Static Method to Instance Method) changes the type or module that reflection reports for it: C# `DeclaringType`, Java `getDeclaringClass()`, Python `__module__` and `__qualname__`, and stack traces.
Python's `pickle` stores functions and classes by module and qualified name, so pickles written before the move may no longer load.

In Java, a member that moves leaves the annotations of its old class, of the classes around it and of its package, and comes under those of the new ones.
Code that reads such an annotation and lists the members of the class, or a framework that applies it to them, then treats the member differently, and no refactoring refuses because of it.
What the compiler does with `@SuppressWarnings` and `@Deprecated` on the old class is accounted for in the moved code: a warning that they suppressed there is suppressed on the member.
But a use of the member no longer gets the deprecation warning that a `@Deprecated` old class gave it.

## Extracted definitions: the qualified name changes

A Python function or class that a selection defines has the new function in its `__qualname__` after Extract Non-capturing Lambda / IIFE or Extract Method: `decorate.<locals>.wrapper` becomes `decorate.<locals>._extracted1.<locals>.wrapper` or `extracted.<locals>.wrapper`.
This includes one that the selection returns, as a decorator returns its wrapper.
The name shows in `repr` and in the messages of exceptions; `functools.wraps` replaces it, before and after.
`pickle` cannot find a name that holds `<locals>`, before or after.

Java numbers anonymous and local classes in the order of the file, as in `Main$1` and `Main$2`, so a refactoring that moves, copies or deletes one can change the name that `getClass().getName()` gives it, or another.

## Changed signatures and external callers

The workspace is treated as the whole program, so callers outside it are not updated when a refactoring renames, removes or moves a declaration or changes its signature.
When code outside the workspace could be using the declaration, the tool reports a warning (see [Visible outside the workspace](correctness-and-refusal-principles.md#visible-outside-the-workspace)).

The number and names of a function's parameters are also visible at runtime: JavaScript `Function.length`, Python `inspect.signature`, and reflection over parameters.
The tool does not account for code that inspects them.

## Files that are not source

A tool reads the files that its language's build or import system takes as the program's source, and the files that it lists as able to name the program's symbols, such as build files.
Code in other files under the workspace is outside the program, like code in other repositories: installed packages and virtual environments, caches and compiled output, the data of version control, and files that the program runs by their path at run time, such as a file of another suffix given to `exec`.
A refactoring can change what such code does.
Each language repo lists the files and directories that it does not read.

A file that is not source can still name the program's symbols, as packaging metadata, `META-INF` entries, configuration and build files, and code of another language that is compiled with the program do.
A tool refuses a change that takes away a name that it finds there in use.
Each language repo lists which files it looks in, and what it takes for a use; a name that such a file gives in another way, such as a method's name alone, is not noticed.

## Files with several names

A symbolic link, a Windows junction or a hard link gives a file another name, directly or through a directory around it.
A tool need not find out that a file it changes has other names, nor check the change for the code that uses them.
So a refactoring can change what such code does:

- An edit to a hard-linked file also changes the file under its other names, perhaps in another project, which the tool did not check.
- After a rename through one name, imports through another name can break.
  In Python, let `alias.py` be a symbolic link to `lib/m.py`, and let another file have `from alias import f`.
  Renaming `f` in `lib/m.py` can leave that import as it was, and it then fails.

A tool may still notice such a file, and treat its names as one file or refuse, as with [`several-file-names`](request-and-result-protocol.md#result).

This is not about a file that several projects list by its path, such as a C# file that a project links: the tool checks [each context that compiles it](correctness-and-refusal-principles.md#code-that-is-compiled-more-than-once).
Nor does it allow writing [through a link to a file outside the workspace](library-cli-mcp-and-editor-interfaces.md#writing-files).

## When the runtime prepares code

A runtime that compiles a function when it is first called, such as the .NET runtime, loads the types and assemblies the function names and interns its string literals then, before its first statement runs.
A refactoring that moves code into another function moves that work to the first call of the new function, or skips it when that call is never reached.
So a type that fails to load (`TypeLoadException`) may fail at another time or not at all, an assembly may load later or not at all (`AppDomain.AssemblyLoad`, `GetAssemblies`), and a literal may be interned later (`string.IsInterned`, `ReferenceEquals` with a string the program interned itself).
These timings are out of scope, like garbage collection.
Static initialization is not: it runs when the program first uses the type, which refactorings keep (hazard H-14).

## Values that the language does not allow

A refactoring relies on what the language's specification says about values, and the specification says nothing about a value that only unsafe code, a reinterpreted memory layout or native code can make.
Refusing wherever such a value is possible would refuse nearly every use, since nothing in the code at hand shows where a value came from.
So the tool does not account for:

- A `bool` that is neither 0 nor 1, such as one read through a `bool*` from the byte 2, from a C# struct whose fields overlap, or from interop.
  C# leaves open how such a value behaves, and the compiler tests it differently in `if (a) { if (b) ... }`, which branches on each value, and in `if (a && b)`, which can combine the two with a bitwise `and`.
  This matters to [Split And-Condition](refactorings/split-and-condition.md) and [Join Nested Ifs](refactorings/join-nested-ifs.md).
- A string whose characters are overwritten, such as through C# `MemoryMarshal.AsMemory`.
  Strings are immutable: the runtime and the compiler share them, and .NET does not support changing one.
- A pointer or reference that is used after what it points to may have moved or ended, such as a C# pointer kept after its `fixed` statement ends.

## Expression trees rewritten into assignments

A C# expression tree that reads a local variable or parameter holds the variable itself, so code can take the tree apart, build an assignment to the variable, such as with `Expression.Assign`, compile it, and run it.
Refusing every read in an expression tree would refuse ordinary queries, such as `db.Users.Where(u => u.Id == id)`.
So the tool does not account for code that rewrites a tree into an assignment.
This matters to [Chain Exclusive Ifs](refactorings/chain-exclusive-ifs.md), where such an assignment in the first body changes what the second condition gives.

## Object identity of equal literals

A refactoring can write a literal at another place, or give one evaluation of it to several uses, as Extract Constant, Extract Variable, Inline Function, Replace Parameter with Value and Unroll Loop do.
Whether two equal values are the same object can then change, when they come from literals of an immutable type: numbers, strings, characters, and tuples of these.
Python's `is` and `id` show it, and so does `==` on boxed numbers in Java and `ReferenceEquals` on boxed values in C#.
No refactoring accounts for it, in any language, and none refuses because of it.

This is only about such literals.
Making or sharing an object that can change, or that a call creates, is behavior (see [H-12](behavior-change-hazards.md#h-12-identity-of-objects-and-functions)).

## When the runtime frees an object

A refactoring can keep a value alive longer, or let go of it earlier or in another order, so an object that garbage collection or reference counting frees is finalized at another time.
Code can see that through a finalizer (Python `__del__`, C# `~T()`), a weak reference or its callback, Java's `Cleaner`, or JavaScript's `FinalizationRegistry`.
No refactoring accounts for it, in any language, also where the time is predictable, as with CPython's reference counting.
The exception is [Remove Unused Returned Value](refactorings/remove-unused-returned-value.md#the-end-of-the-value), since the variable that it removes may be there only to keep an object alive.

Cleanup that the language ties to a place in the code is behavior: C++ destructors, Rust `Drop`, C# and TypeScript `using`, Java `try`-with-resources, Python `with`, and Go `defer`.

## Conditional compilation

`#if` (C#) and preprocessor conditionals/macros spanning a selection (C++) are **not supported** for now.
Selections or renames that touch conditional regions are refused.
If you need this, please open an issue; we'll prioritize based on demand.

## Other build configurations

A tool loads the workspace in one configuration, on one platform, with every target framework.
A project that may compile different source files in another configuration is refused, as far as its own build files tell; those of the SDK and of packages are not read.
So is a project whose own targets may give the compiler files or options that are not loaded.
[Change Comment and Remove Comment](refactorings/change-comment.md#c-rules) refuse such a project only where what is not loaded could notice the comment.
Anything else that depends on the configuration is not accounted for: references, compiler options, and properties given on the build's command line.
This includes code elsewhere that `#if` compiles differently there, such as a `using` alias that names another type or a method with other parameters, except where the page of a refactoring says that it refuses.

Where a tool accepts `#if` because the build files define its symbol in every configuration, these can still compile the code without the symbol:

- a configuration or platform that only the build's command line names, or only a solution that is not loaded;
- `DefineConstants` given on the command line, which replaces what the build files say;
- a project that is not loaded and compiles the same file, such as through a link, without defining the symbol. Load the solution that has both.

## Files that the build writes

A tool does not edit a file that it can recognize as generated: by its name, its header, its directory, or because a build file names it as something the build may write.
It refuses a refactoring that would have to, with `generated-code`.
A file that the build overwrites without any of these signs, such as one written by a program that the build runs, is treated as source, so the next build undoes the change in it.

## Static Analyzers

A tool checks that the compiler accepts the change, not what analyzers report about it.
If the build treats an analyzer's diagnostic as an error, such as a style rule or a C# trimming warning, it can fail after a refactoring.
The change is still behavior-preserving, and the build says where the problem is.

## Language versions

The Python tool supports Python 3.5 and later when installed with npm, and Python 3.7 and later when installed from PyPI.
For now, the other tools target only the latest stable version of their language; support for older versions is planned, see [correctness-and-refusal-principles.md](correctness-and-refusal-principles.md#language-versions).

## Several versions at once

The Python tool checks a change against [one version of Python](correctness-and-refusal-principles.md#one-version-at-a-time).
If a project targets several, the change may not be valid on all of them.

## Trivia

Whitespace and comments inside the edited region cannot always be preserved (see [Trivia](correctness-and-refusal-principles.md#trivia)).
