# Principles

## Behavior preservation

A refactoring is correct if, for every input, the refactored program has the same **observable behavior** as the original: the same return values, outputs, side effects in the same order, and the same exceptions (by type and message) raised at the same points in the effect sequence.

It is critical that **tests** not be required nor expected.
These refactorings must be reliable even when the code being refactored lacks test coverage.

What does not count as behavior, such as performance and compiler warnings, is in [limitations.md](limitations.md#not-part-of-behavior).

## Soundness over completeness

- Each refactoring has explicit **preconditions**.
  If they hold, the result is guaranteed correct.
- If a precondition cannot be *proven*, the tool **refuses**.
  It never guesses.
- Every refusal carries a stable reason code, a human-readable explanation, the source location responsible, and where possible a suggested next step (e.g. "shrink the selection to exclude line 42").
- When an option can lift a refusal, the refusal message includes that option, spelled as the caller passes it (for example `--allow-caller-info-changes` in the CLI, `allowCallerInfoChanges` elsewhere).
- When another refactoring can get the user out of a refusal, the suggestion names it (e.g. [Make Method Static](refactorings/make-method-static.md) for an instance method that is to move, or [Rename](refactorings/rename.md) for a name that collides).

## Allow-lists

Preconditions name what the refactoring has an argument for, and refuse everything else.
A list of known-bad constructs is not a precondition: it accepts every construct that nobody thought of.

- The allow-list is over what the compiler or runtime does (bound operations, kinds of symbol, kinds of initializer), and its default is to refuse.
- A construct is added to an allow-list together with the reason it is safe and a test.
- A new language version's constructs are refused until someone adds them.
- Extra refusals for a hazard inside an allowed construct are fine; they narrow the list.

## Safety arguments

Each refactoring's page has a *Safety argument*: what changes, why each change preserves behavior, and the assumptions that rests on.
A refactoring answers every entry of the [hazard catalogue](behavior-change-hazards.md), in every language.

## Experimental refactorings

A refactoring is **experimental** in a language until it has earned its ✅ there, by the steps in [hardening.md](hardening.md).

An experimental refactoring runs only when the caller opts in, and the README does not show it as available.
The opt-in is the option `experimental` (optional, default `false`), which every refactoring takes, though its page does not list it:

- on the command line, `--experimental`;
- in a request, through the library or the MCP server, `"experimental": true` in `options`.

Without it, every interface refuses with `experimental-refactoring`, before looking at the workspace, and the refusal suggests the option as that interface spells it.
The check is in the library, so no interface can leave it out.
The option lifts no other refusal, and changes nothing for a refactoring that is not experimental.
The result does not count as one that [relies on an `allow…` option](commit-message-generation.md#results-that-rely-on-an-allow-option), since the preconditions still hold.

The **core set** needs no opt-in while it earns its ✅: Rename, Extract Non-capturing Lambda / IIFE, Extract Method, and Move Static Member, in C# and Python only.
In every other tool, those are experimental like the rest until they earn their ✅.

## A workspace that compiles

In code with errors, a reference can bind to nothing, or to another declaration than in the build, and the errors there would hide those that a change adds.
So every refactoring first checks the code that it relies on, and refuses with `input-has-errors` when that code has errors.

- The errors that count are those of every project connected to the file: a project that declares or compiles the code, one that it uses or that uses it, directly or not, and one that compiles one of the same files.
  Errors in other projects don't matter.
  A tool that compiles the workspace as one counts all of it.
- A missing package or dependency counts, also when the code compiles without it, because a call could then bind to something else.
  So does a source file that is still to be generated.
  The message says how to get what is missing, such as `dotnet restore` in C#.

What counts in each language:

- C#: compile errors, and packages that are not restored; not a warning that the project treats as an error.
- Java, Rust, Go: compile errors, including those of a library that is not found.
- C++: a compile error in any translation unit of `compile_commands.json`.
- TypeScript: a file that does not parse.
  A type error does not stop the program from running, so the tool goes on, and refuses when the change adds or alters an error, also one that the workspace hides (such as with `// @ts-ignore`).
- Python: a file that does not parse or compile.
  The tool refuses with its own code, `file-not-parseable`.

## Semantic, not textual

Every implementation uses a real semantic model of its language (binding, types, scopes, data flow, control flow).
Regex or token-level transformations are not acceptable.

## Verification after transformation

Implementations do not trust their own transformation logic alone.
After producing edits, they re-analyze the result and check that:

1. it parses and type-checks (where the language has a type checker);
1. **re-binding check**: every reference that existed before resolves to the same symbol after (accounting for intended renames), and no reference changed which symbol it binds to;
1. **dispatch check** (where the language has overriding or interfaces): every override and every interface slot is filled by the same member as before;
1. any refactoring-specific invariants hold.

These checks are a backstop, not a proof.
They compare what names and calls refer to; they cannot see evaluation order, timing, identity, or copies.
Those are the job of the preconditions, so a passing check is never a reason to leave a hazard unanswered.

If any check fails, the refactoring is refused.
A failure that the refactoring's page predicts, such as capture or a name conflict found by the re-binding check, is an ordinary refusal: it has a reason code of the language's own, and is not reported as a bug.
Only a failure that no precondition explains is refused with `internal-verification-failed` and reported as a bug.

## Caller information

Some features pass a value taken from the source text at a call site: C# `[CallerFilePath]`, `[CallerMemberName]` and `[CallerArgumentExpression]`, C++ `__FILE__`, `__func__`, and the file and function name of `std::source_location`, and their equivalents.
A refactoring that moves or rewrites code can change those values.

Every refactoring except [Rename](refactorings/rename.md), which changes names by design (see [limitations.md](limitations.md)), takes the option `allowCallerInfoChanges` (optional, default `false`), though its page does not list it.
Without it, the tool refuses when such a value would change, and the refusal suggests the option.
With it, the tool proceeds and reports a warning at each affected call.
A page mentions the option only for an exception.

Line numbers, and the column of `std::source_location`, are not covered: see [limitations.md](limitations.md#line-numbers-change).

## Dynamic access by name

Code can use a declaration by spelling its name at run time, such as Python's `getattr` and `eval` (see [H-6](behavior-change-hazards.md#h-6-names-in-strings)).
A refactoring refuses when the tool detects such code that may use an affected name.
Only [Rename](refactorings/rename.md) has the option `allowDynamicAccess` (optional, default `false`), and finer ones: with them it proceeds and reports a warning at each such use.
The exceptions are [Add Type Annotation](refactorings/add-type-annotation.md#safety-argument), [Change Type Annotation](refactorings/change-type-annotation.md#safety-argument) and [Add Override Marker](refactorings/add-override-marker.md#safety-argument), which change no name, and do not look for such code.

## Trusted type hints

In Python, PHP, Ruby and JavaScript with JSDoc, types are optional, and the program runs the same when they are wrong.
In TypeScript, `any` and assertions let a value differ from its declared type.
So a type hint is not proof, and a refactoring that needs to know what an object is refuses where only a hint says it.

The option `trustTypeHints` (optional, default `false`) accepts hints as if they were proof.
Its name does not start with `allow`, because it adds a source of facts instead of lifting a check, but a result that relies on it is treated [the same way](commit-message-generation.md#results-that-rely-on-an-allow-option).
Only [Rename](refactorings/rename.md#type-hints) has it now.

The option assumes that the workspace passes a type checker, such as mypy for Python, with no errors, including on the code that uses the renamed member.
An error that is suppressed, as with `# type: ignore`, still counts as an error, and code that the type checker skips, such as the body of a function without annotations in mypy's default mode, has not passed.
The tool does not run the type checker or check that one was run.
Where the type checker would report an error, the result can change behavior, and that is a limitation of the option, not a bug.
The tool still refuses such code where it notices the problem.

What may be believed:

- The declared type of a parameter, a variable, a field or attribute, and a returned value: the object is of that class or of a subclass, or it is one of the members of the union.
- The type that the language's type checkers give a receiver without a hint: Python `self` and `cls` in a method.
- A cast or an assertion of a type, such as Python `cast(Order, x)`.
- A type test, such as `isinstance`, where it is certain that the variable is not assigned between the test and the use.

From these, a tool may infer only by steps that a reader would make without looking anything else up: an assignment, a call of a function with a declared result, a new object, an attribute of an object that is known, an item of a collection whose item type is declared.
It does not run a type checker, and it may infer less than one does.

What is never believed:

- A type that says nothing about the class: `Any`, `object`, a type variable, a callable, and a protocol or structural type, which any class can satisfy.
- A name that the tool cannot follow to a class of the workspace or of the standard library.
- A hint that another hint or the code contradicts, such as `order: Order = Invoice()`.
  The tool refuses where it sees a contradiction; it does not look for every one.

A hint is about types, and about nothing else.
It does not show that no other code uses the name by its spelling, that a string means something else, or that a library does not look the name up, so the option lifts no refusal for those.
Code that visibly gets a class from a hint, as Python's `functools.singledispatch` and `dataclasses.fields` can, is refused like other access by spelling.

Every result that relies on a hint has the warning `type-hint-trusted` for each such hint, at the hint, which says what was believed and that the program can behave differently if it is false.
A hint is named once, however many uses rest on it, and a hint that only confirms what is proven has no warning.
A refusal that the option would lift suggests it, as for every option.

## Conditional code around a statement

A refactoring that changes how statements are nested or where they are must also be right where `#if` (C#) or the preprocessor (C++) compiles other code around them.
Refusing a directive inside the code to change is not enough:

- An `else` that follows an `if` only in another configuration can belong to another `if` after a change of the nesting, or run in other cases.
- Braces that only some configurations have change which statements are in the scope of a variable.
- A loop, an `if` without braces or a `try` around a statement in another configuration decides how often a statement that is moved out of it runs, or what runs after it.
- A call around a statement in another configuration, such as one that takes it in a lambda, can receive its text as [caller information](#caller-information).

So refuse unless, in every configuration that the directives of the file allow, each statement that the refactoring changes, moves or gives another place is left out, or is the same statement: it begins and ends at the same places, and has the same constructs around it.
A statement that the refactoring needs to be the last of its block is the last one there too.
Conditional code that makes no such difference, such as a statement for debugging before the `if`, is no reason to refuse.

An implementation can parse the file once for each combination of the symbols that its directives test, compare what is at and around the statement, and leave out combinations that do not parse or that `#error` rejects.
It must not leave one out when it combined only the symbols that are tested near the statement:

- Another symbol, tested elsewhere in the file, can make the combination valid, such as `BAR` where the file has `#if FOO && !BAR` and an `#error` in it.
- A `#define` or `#undef` that depends on another symbol can decide whether one near the statement is defined.
- A comment or string that begins in the conditional code of another symbol can hide directives and code near the statement.
- A symbol that is defined in the configuration that the tool loads can be undefined in another.

For a file with too many symbols to combine, vary the ones near the statement and those that decide their `#define` or `#undef`, and refuse for a difference in any combination, also in one that does not parse.
Languages without a preprocessor have nothing to check.

## Moving and copying statements

These rules hold for a refactoring whose page links here; the page says which statements it moves, copies or re-indents.

### Leaving a block

When a statement moves into or out of the end of a block, leaving that block must run no code.
Refuse when the block directly contains a `using` or `await using` declaration (C#, TypeScript), with or without a label before it (`L: using var d = ...;`), or when a local of the block, or a variable of the header of its `if`, has a non-trivial destructor (C++) or drop glue (Rust).
Otherwise the statement would run on the other side of the disposal, and of the handling of its exceptions.

### Separate at each place

When one statement becomes several, or several become one, it contains nothing that is a separate function, type, or variable at each place it is written:

- C#: no lambda, anonymous method, query expression, or local function.
  The delegates of two copies are not equal, and those of one lambda are, so a `HashSet<Action>`, `==`, or unsubscribing an event could tell.
- Java: no lambda, method reference, or local or anonymous class.
- C++: no lambda, local class, or `static` local; Rust: no closure and no `static` or other item.
- TypeScript, Go, and Python make a new function object each time a function expression runs, so they accept them.

### Declarations and labels

A statement that moves into or out of a block is not a declaration whose meaning depends on where it is written, even when no other code uses the name:

- Python: `global`, `nonlocal`, and annotated assignments outside a function (recorded differently inside an `if`).
- A declaration whose scope is the block that directly contains it: C# and Java locals, C++ declarations, TypeScript `let`, `const`, `class`, and functions, Go `:=`, Rust `let`.
  In C# this includes a `using` declaration, a local function, and a variable that an expression of the statement declares into the enclosing block (`TryGet(key, out var x);`, `_ = o is T t;`).

A declaration in a block nested in the statement, such as the variable of a `foreach`, moves with it.
The statement has no label in it or on it.

### Re-indenting

Lines that begin inside a string literal are not re-indented.
This includes the expressions inside a Python f-string or template string, so the text that an f-string `=` field or a template string records does not change, and Python has nothing to refuse.

In the other languages, refuse when the statement has text that a language feature records, that spans lines, and that re-indenting would change.
Where the text is [caller information](#caller-information) (C# `[CallerArgumentExpression]`), its option applies.

### Directives and macros

No preprocessor directive (C#, C++) is inside the code that the page names, and in C++ no token of it comes from a macro that expands to part of a statement or condition.

## Members with a role

A member can run, or matter, without a reference that names it:

- **Dispatch** ([H-3](behavior-change-hazards.md#h-3-relationships-that-no-reference-names)): it is `virtual`, `abstract`, an override, or an implementation of an interface or trait member (also `static`); or, where methods are virtual by default (Java, TypeScript, Python), a type in the workspace overrides it or it overrides something.
- **Convention** ([H-4](behavior-change-hazards.md#h-4-names-the-language-or-runtime-looks-up-by-convention)): the language, its runtime or its standard library looks it up by its name, signature or container.
  Examples are `Main`, `init`, C# `Dispose`, `GetEnumerator`, `GetAwaiter`, `Deconstruct` and `Add`, Java `finalize` and `readObject`, the members of Java `Object` and C# `object`, JavaScript `toString`, `valueOf`, `toJSON`, `then` (which makes an object awaitable), `constructor` and symbol-keyed members, Python dunder names, and the `test` prefix of Python's `unittest`.
  Names that only a framework or library outside the standard one expects are a [limitation](limitations.md#reflection-and-dynamic-access).
  Where a tool sees that a framework or test framework may look up a name that it changes, it succeeds with the warning `framework-may-use`.
  Each language keeps the list.
  In Java, a change to a class that is serializable and declares no `serialVersionUID` is refused when it would alter the value that is computed for it, because data serialized before could no longer be read; the refusal suggests declaring the present value.
  In Python it includes every name that packaging metadata of the workspace gives, such as an entry point in `[project.scripts]`, in Poetry's script table, or in `setup.cfg`.

A refactoring that adds or deletes a member, or gives one another name, signature or container, refuses when the member has such a role before, or would have one after.
A page says where it differs, such as a refactoring that changes a whole hierarchy together.

### Constructors

Being a constructor is not a role.
A change of the parameters of a constructor that stays a constructor, such as a Python `__init__` or a TypeScript `constructor`, is judged like one of an ordinary function: its name, and overriding or being overridden by another constructor, are no reason to refuse, and those other constructors do not change with it.
A role that it has for another reason still is, such as a C++ copy or converting constructor, or one that the language, its runtime or its standard library calls by its signature.

The calls of a constructor include every object creation that runs it, also of a subtype that inherits it, and calls from other constructors, written or implicit, such as `super().__init__(...)`, `super(...)`, `this(...)` and `base(...)`.
The tool refuses unless it finds all of them and proves which constructor each reaches: a Python cooperative `super()`, `cls(...)`, or a class passed as a value can reach another `__init__`, or this one, at run time.
It also refuses when something else uses the arguments of a creation, such as a Python `__new__`, a metaclass's `__call__`, or an exception's `args`.

## New names

A page that links here says in which scope the tool looks for the name.
[Rename](refactorings/rename.md) has its own rules.

- The name is a valid identifier that is not a keyword.
- Adding it does not change what any existing name refers to, or which overload any existing call chooses, and the references that the refactoring writes reach the new declaration ([H-1](behavior-change-hazards.md#h-1-capture-hiding-and-overloads)).
  Refuse when the name is declared or used in the scope that the page gives.
- Code that the configuration leaves out is checked as text ([H-19](behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration)): refuse when the name appears as a token in a conditionally excluded region of that scope.
- The name takes no role by convention for its kind of declaration (see [Members with a role](#members-with-a-role)).

## Evaluation order

Refactorings that move expressions, or change how a value reaches a function, keep the order and the number of times every expression is evaluated.
Some refactorings can only do that when the expressions involved are independent.

Two expressions are **independent** when evaluating them in either order gives the same behavior: at most one of them has an observable effect (a write that the other or later code can see, I/O, throwing, or never returning), and neither reads anything the other writes.
Reading a local variable or parameter that is certainly assigned and that neither expression writes, and a literal, are always independent of anything.
Reading a local that may be unassigned, such as an unbound one in Python or a `let` before its declaration in JavaScript, can throw.
When the tool cannot prove two expressions independent, it treats them as dependent.

Where a language leaves an order unspecified (for example C++ function arguments, or Go operands that are not calls), the original program may already run in any of the allowed orders.
Real programs still depend, by accident, on the order that their current compiler chooses.
So that the language allows both orders is not a reason why a change is safe: a refactoring may not change the written order of such expressions, or narrow or widen the set of allowed orders, unless the expressions whose relative order could change are independent.

[Reorder Parameters](refactorings/reorder-parameters.md) takes the option `allowEvaluationOrderChanges` (optional, default `false`), which lets the order of arguments change, with a warning at each affected call.

## Standalone

Each tool runs without anything else installed, apart from what installs it, and without depending on the runtime or SDK of the repo being refactored, so that it is easy to use.
[npm is the standard way to install](library-cli-mcp-and-editor-interfaces.md#installing).
Where possible it ships as a standalone executable; otherwise it brings its own runtime along.
It may call the repo's own build tool to learn about the code.
The C# tool loads a solution with the MSBuild of the .NET SDK that the repo uses, which `MSBuildLocator` finds.
The Python tool starts with any Python that it finds, and then runs itself with [the version that the change is checked against](#one-version-at-a-time), since the grammar, scopes and builtins depend on it.
When it cannot find that Python, it refuses.

## Opening a workspace may run its build

In every language, a tool may run the repo's build to open a workspace, when that is what tells which files, references and settings make up the program.
Running the real build is the only way to be correct about them.

- The C# tool runs part of the build through MSBuild.
- The Java tool runs the project's Maven or Gradle build to learn its class path.

The tool does this by itself, with no separate command or opt-in, for every call that loads the workspace, a preview and `doctor` too.
A build runs code that the repo and its dependencies choose: it can do whatever the user who runs the tool can, use the network, and write files.
So open a workspace only where you would build it.

## Whole-workspace

Refactorings operate on a workspace, not a single file.
Cross-file correctness (renames across files, partial classes, imports, headers) is required, not optional.

## Code that is compiled more than once

One file can be compiled in several contexts: a C++ header by each translation unit that includes it, a C# file by each project that links it and once for each target framework.
Names, types, overloads, macros, and whether a piece of code is compiled at all can differ between them.
An edit must be right in every context of the workspace: the preconditions and the verification hold for each, and the refactoring refuses when one fails them, or when the tool can't check one.
A file that has several names through symbolic or hard links is a [limitation](limitations.md#files-with-several-names) instead.

## Visible outside the workspace

The workspace is treated as the whole program: callers outside it (other repositories, compiled binaries that are not rebuilt) are not updated.
So a refactoring that renames, removes or moves a declaration, or changes its signature, reports the warning `visible-outside-workspace` when code outside the workspace could be using that declaration.
It never refuses for that reason, and no option turns the warning off.

- There is one warning for each such declaration, at its location, whose message names it and says what outside code would see.
- It does not change the commit prefix.
- The tool does not guess whether the project is a library: a public method of an application gets the warning too.
  When the tool cannot tell whether outside code can use the declaration, it warns.
- Each page of a refactoring that can cause it links here.
  A refactoring that only adds a declaration, or only changes bodies, never does.

Code outside the workspace could use:

- C#: what is `public`, or `protected` in a type that is not sealed, with every type around it, and `internal` too in an assembly with `[InternalsVisibleTo]`.
- Java: the same for `public` and `protected`, in a package that the module exports, or in any package when there is no `module-info.java`.
  Package-private counts too when Java files of the same package are outside the workspace, such as in `src/test/java` beside a workspace of `src/main/java`.
- C++: what is declared in a header and has external linkage, except private members.
  A function that no header declares does not count, although another program could declare it itself.
- Python: what a module's `__all__` lists, and what has no name on its path (package, module, class, own name) that starts with an underscore, not counting dunder names.
- TypeScript: what a module exports, or a script declares globally, with what outside code reaches through the type of an export, such as the members of an exported class, except those that are `private` or `#` names.
- Rust: what is `pub` with every module around it, or is re-exported by one that is.
- Go: an exported name, in a package that is not `main`.

A parameter counts like its function in the languages where a call can name it (C#, Python).
A local variable never counts.
An import is not a declaration, except in Python, where it binds a name in the module that others can import: removing it warns by the Python rule above.

## Trivia

Whitespace and comments are preserved exactly outside the edited region and as faithfully as possible inside it.
A refactoring never refuses because a comment or documentation (a doc comment or a docstring) would be lost: it succeeds, drops it, and reports the warning `comment-lost`.
[Change Comment and Remove Comment](refactorings/change-comment.md) don't report it for the comment that they are asked to change.
Any other case where trivia cannot be preserved (e.g. comments inside a selection that moves into a generated lambda header) is reported as a warning on the result, and listed in each language repo.

## One version at a time

The Python tool checks a change against one version of Python, and does not ensure that it is valid on others that the project targets.
Its documentation says so near the start.

- The caller names the version with the option `python` (`--python 3.8`), or the project saves it as a setting of the tool.
- Otherwise, a project that allows exactly one minor version, as `requires-python = "==3.8.*"` does, names it.
- Anything else is refused: a range, no declaration, or one that cannot be read.
  The refusal says what the project declares, and gives the option and the setting to add.
- The version that happens to be installed, or to be first on `PATH`, never decides.

For the other languages, this is [open](TODO.md#spec-work).

## Language versions

Each tool targets the **latest** stable version of its language first, and then supports older versions as far back as is practical, including those past their end of life.

A project that is stuck on an old version needs tests before it can upgrade safely, and often needs refactoring before it can have tests.
That is when a refactoring that can be trusted without tests matters most.

- An older version gets the same guarantees as the latest one.
  Where its own compiler or parser gives less information, or wrong information, the tool works out what it needs or refuses.
- CI tests every supported version.
- Each language repo's README names the oldest supported version; see [limitations.md](limitations.md) for how far this is.
