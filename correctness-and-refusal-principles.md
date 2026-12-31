# Principles

## Behavior preservation

A refactoring is correct if, for every input, the program keeps its **observable behavior**: the same return values, outputs, side effects in the same order, and exceptions (by type and message) at the same points among those effects.
It never requires or expects **tests** of the code.
Some things are [not behavior](limitations.md#not-part-of-behavior).

## Soundness over completeness

- Each refactoring has explicit **preconditions** that guarantee a correct result.
- If one cannot be *proven*, the tool **refuses**.
  It never guesses.
- A refusal has a stable reason code, a human-readable explanation, the source location responsible, and where possible a suggested next step ("shrink the selection to exclude line 42").
- The suggestion names an option that can lift the refusal, as the caller spells it (`--allow-caller-info-changes` in the CLI, `allowCallerInfoChanges` elsewhere), or another refactoring that helps, such as [Rename](refactorings/rename.md) for a name that collides.

### Options that lift a refusal

An option whose name starts with `allow` lifts only the refusals that its description names.
A result that relies on it has a warning and [the commit prefix `! r`](commit-message-generation.md#results-that-rely-on-an-allow-option).

## Allow-lists

Preconditions name what the refactoring has an argument for, and refuse everything else; a list of known-bad constructs is not a precondition.

- The allow-list is over what the compiler or runtime does (bound operations, kinds of symbol, kinds of initializer).
- A construct, also of a new language version, is added with the reason it is safe and a test.
- Extra refusals for a hazard inside an allowed construct are fine.

## Safety arguments

Each refactoring's page has a *Safety argument*: what changes, why that preserves behavior, and the assumptions.
A refactoring answers every entry of the [hazard catalogue](behavior-change-hazards.md), in every language.

## Experimental refactorings

A refactoring is **experimental** in a language until it has earned its ✅ there, by the steps in [hardening.md](hardening.md).
The README does not show it as available, and it runs only with the option `experimental` (optional, default `false`), which every refactoring takes, though its page does not list it: `--experimental` on the command line, `"experimental": true` in the `options` of a request to the library or the MCP server.

- Without it, every interface refuses with `experimental-refactoring`, before looking at the workspace, and suggests the option.
- The check is in the library.
- The option lifts no other refusal, changes nothing for a refactoring that is not experimental, and does not count as an `allow…` option.

The **core set** needs no opt-in while it earns its ✅: Rename, Extract Non-capturing Lambda / IIFE, Extract Method, and Move Static Member, in C# and Python only.

## A workspace that compiles

Errors can hide what a reference binds to, and the errors that a change adds.
So every refactoring first refuses with `input-has-errors` when the code that it relies on has errors.

- The errors of every project connected to the file count: one that declares or compiles the code, that it uses or that uses it, directly or not, or that compiles one of the same files.
  Others don't, unless the tool compiles the workspace as one.
- A missing package or dependency counts, also when the code compiles without it, and so does a source file that is still to be generated.
  The message says how to get what is missing, such as `dotnet restore`.

| Language | What counts |
| --- | --- |
| C# | Compile errors, and packages that are not restored; not a warning that the project treats as an error. |
| Java, Rust, Go | Compile errors, including those of a library that is not found. |
| C++ | A compile error in any translation unit of `compile_commands.json`. |
| TypeScript | A file that does not parse. With a type error the tool goes on, and refuses when the change adds or alters an error, also one that the workspace hides (`// @ts-ignore`). |
| Python | A file that does not parse or compile, with its own code, `file-not-parseable`. |

## Semantic, not textual

Every implementation uses a real semantic model of its language (binding, types, scopes, data flow, control flow), never regex or token-level transformations.

## Verification after transformation

The tool analyzes the result again, and refuses if any check fails:

1. it parses and type-checks (where the language has a type checker);
1. **re-binding check**: every reference that existed before resolves to the same symbol (accounting for intended renames);
1. **dispatch check** (where the language has overriding or interfaces): every override and every interface slot is filled by the same member as before;
1. any refactoring-specific invariants hold.

The checks cannot see evaluation order, timing, identity, or copies, so passing them is never a reason to leave a hazard unanswered.

A failure that the page predicts, such as capture or a name conflict, has a reason code of the language's own.
Only one that no precondition explains is refused with `internal-verification-failed` and reported as a bug.

## Caller information

Some features pass a value taken from the source text at a call site: C# `[CallerFilePath]`, `[CallerMemberName]` and `[CallerArgumentExpression]`, C++ `__FILE__`, `__func__`, and the file and function name of `std::source_location`, and their equivalents.

The tool refuses when such a value would change.
With `allowCallerInfoChanges` (optional, default `false`) it proceeds, with a warning at each affected call.
Every refactoring takes this option, except [Rename](refactorings/rename.md), which [changes names by design](limitations.md#rename-names-captured-as-strings-change); a page mentions it only for an exception.

[Line numbers](limitations.md#line-numbers-change), and the column of `std::source_location`, are not covered.

## Dynamic access by name

A refactoring refuses when the tool detects code that may use an affected name by its spelling at run time, such as Python's `getattr` and `eval` (see [H-6](behavior-change-hazards.md#h-6-names-in-strings)).
What it cannot detect is a [limitation](limitations.md#reflection-and-dynamic-access).

- Only [Rename](refactorings/rename.md) has the option `allowDynamicAccess` (optional, default `false`), and finer ones: with them it proceeds, with a warning at each such use.
- [Add Type Annotation](refactorings/add-type-annotation.md#safety-argument), [Change Type Annotation](refactorings/change-type-annotation.md#safety-argument) and [Add Override Marker](refactorings/add-override-marker.md#safety-argument) change no name, and do not look for such code.

### Locals by spelling

What reaches a function's locals by spelling (a page that links here says where it is refused):

- Python: `locals()`, `vars()` without an argument, `eval`, `exec`, and frames with their `f_locals`; also `dir()` without an argument where the set of names matters.
- JavaScript and TypeScript: `eval` and `with`.

### Observed source text

A page that links here refuses to change the text of an expression where the program gets that text:

- Python: an f-string field with `=` (whitespace, closing parentheses and comments can come before the `=`), and a template string;
- C and C++: a macro that turns its argument into a string;
- Rust: `assert!`, `dbg!` and `stringify!`;
- [caller information](#caller-information), unless its option is given.

## Trusted type hints

In Python, PHP, Ruby and JavaScript with JSDoc, nothing enforces types, and in TypeScript, `any` and assertions let a value differ from its declared type.
So a type hint is not proof: a refactoring that needs to know what an object is refuses where only a hint says it.

The option `trustTypeHints` (optional, default `false`) accepts hints as proof.
Only [Rename](refactorings/rename.md#type-hints) has it now.
A result that relies on it is treated like one of [an `allow…` option](commit-message-generation.md#results-that-rely-on-an-allow-option).

It assumes that the workspace passes a type checker, such as mypy, with no errors, including on the code that uses the renamed member.
Suppressed errors (`# type: ignore`) count, and code that the type checker skips, such as unannotated functions in mypy's default mode, has not passed.
The tool does not check this, but still refuses where it notices the problem.
Where the type checker would report an error, a change of behavior is a limitation of the option, not a bug.

Believed:

- The declared type of a parameter, a variable, a field or attribute, and a returned value: the object is of that class or a subclass, or one of the members of the union.
- The type that type checkers give a receiver without a hint: Python `self` and `cls` in a method.
- A cast or an assertion of a type, such as Python `cast(Order, x)`.
- A type test, such as `isinstance`, where the variable is certainly not assigned between the test and the use.

From these, a tool may infer only through an assignment, a call of a function with a declared result, a new object, an attribute of an object that is known, and an item of a collection whose item type is declared.

Never believed:

- A type that says nothing about the class: `Any`, `object`, a type variable, a callable, and a protocol or structural type.
- A name that the tool cannot follow to a class of the workspace or of the standard library.
- A hint that another hint or the code contradicts, such as `order: Order = Invoice()`, where the tool sees it; it need not look for every one.

The option lifts no refusal about anything but types: other code that uses the name by its spelling, what a string means, or a library that looks the name up.
Code that visibly gets a class from a hint, as Python's `functools.singledispatch` and `dataclasses.fields` can, is refused like other access by spelling.

Each hint that a result relies on has one warning `type-hint-trusted`, at the hint, which says what was believed, and that the program can behave differently if it is false.
A hint that only confirms what is proven has none.

## Conditional code around a statement

`#if` (C#) and the preprocessor (C++) can compile other code around a statement, such as an `else`, braces, a loop, a `try`, or a call that takes the statement in a lambda.
So for a refactoring that changes how statements are nested or where they are, refusing a directive inside the code to change is not enough.

Refuse unless, in every configuration that the directives of the file allow, each statement that the refactoring changes, moves or gives another place is left out, or is the same statement: it begins and ends at the same places, and has the same constructs around it.
A statement that has to be the last of its block is the last one there too.
Conditional code that makes no such difference, such as a debugging statement before the `if`, is no reason to refuse.

An implementation can parse the file once for each combination of the symbols that its directives test, and leave out combinations that do not parse or that `#error` rejects.
But when it combined only the symbols tested near the statement, it must not leave any out, since another symbol can make the combination valid, decide a `#define` or `#undef` of one near the statement, begin a comment or string that hides code there, or be defined in the loaded configuration only.
For a file with too many symbols to combine, vary the ones near the statement and those that decide their `#define` or `#undef`, and refuse for a difference in any combination, also in one that does not parse.

## Moving and copying statements

These rules hold for a refactoring whose page links here; the page says which statements it moves, copies or re-indents.

### Leaving a block

When a statement moves into or out of the end of a block, leaving that block must run no code.
Refuse when:

- the block directly contains a `using` or `await using` declaration (C#, TypeScript), with or without a label before it;
- a local of the block, or a variable of the header of its `if`, has a non-trivial destructor (C++) or drop glue (Rust).

### Separate at each place

When one statement becomes several, or several become one, it contains nothing that is a separate function, type, or variable at each place it is written:

- C#: no lambda, anonymous method, query expression, or local function.
- Java: no lambda, method reference, or local or anonymous class.
- C++: no lambda, local class, or `static` local.
- Rust: no closure and no `static` or other item.
- TypeScript, Go, Python: accepted, since a function expression makes a new object each time it runs.

### Declarations and labels

A statement that moves into or out of a block has no label in it or on it, and is none of these, even when no other code uses the name:

- Python: `global`, `nonlocal`, and annotated assignments outside a function.
- A declaration whose scope is the block that directly contains it: C# and Java locals, C++ declarations, TypeScript `let`, `const`, `class`, and functions, Go `:=`, Rust `let`.
  In C# this includes a `using` declaration, a local function, and a variable that an expression of the statement declares into the enclosing block (`TryGet(key, out var x);`, `_ = o is T t;`).

A declaration in a block nested in the statement, such as the variable of a `foreach`, moves with it.

### Re-indenting

Lines that begin inside a string literal are not re-indented, including the expressions inside a Python f-string or template string, so Python has no recorded text to refuse for.

In the other languages, refuse when the statement has text that a language feature records, that spans lines, and that re-indenting would change.
For [caller information](#caller-information) (C# `[CallerArgumentExpression]`), its option applies.

### Directives and macros

No preprocessor directive (C#, C++) is inside the code that the page names, and in C++ no token of it comes from a macro that expands to part of a statement or condition.

### Docstrings

Only for a page that links to this heading.
Python: refuse when a string literal would become the first statement of a module, class or function, and so its docstring.

## Members with a role

A member can run, or matter, without a reference that names it:

- **Dispatch** ([H-3](behavior-change-hazards.md#h-3-relationships-that-no-reference-names)): it is `virtual`, `abstract`, an override, or an implementation of an interface or trait member (also `static`); or, where methods are virtual by default (Java, TypeScript, Python), a type in the workspace overrides it or it overrides something.
- **Convention** ([H-4](behavior-change-hazards.md#h-4-names-the-language-or-runtime-looks-up-by-convention)): the language, its runtime or its standard library looks it up by its name, signature or container.
  Each language keeps the list, such as:
  - `Main`, `init`;
  - C#: `Dispose`, `GetEnumerator`, `GetAwaiter`, `Deconstruct`, `Add`, and the members of `object`;
  - Java: `finalize`, `readObject`, and the members of `Object`;
  - JavaScript: `toString`, `valueOf`, `toJSON`, `then`, `constructor` and symbol-keyed members;
  - Python: dunder names, the `test` prefix of `unittest`, and every name that packaging metadata of the workspace gives, such as an entry point in `[project.scripts]`, in Poetry's script table, or in `setup.cfg`.

A refactoring that adds or deletes a member, or gives one another name, signature or container, refuses when the member has such a role before, or would have one after, except where its page differs, such as for changing a whole hierarchy together.

- Names that only [other frameworks or libraries](limitations.md#frameworks) expect are no role.
  Where a tool sees that one may look up a name that it changes, it succeeds with the warning `framework-may-use`.
- Java: refuse a change that would alter the computed `serialVersionUID` of a serializable class that declares none, and suggest declaring the present value.

### Constructors

Being a constructor is not a role.
A change of the parameters of a constructor that stays one is judged like one of an ordinary function: its name, and overriding or being overridden by another constructor, are no reason to refuse, and those other constructors do not change with it.
Another role still counts, such as that of a C++ copy or converting constructor, or one that the language, its runtime or its standard library calls by its signature.

Its calls include every object creation that runs it, also of a subtype that inherits it, and calls from other constructors, written or implicit, such as `super().__init__(...)`, `super(...)`, `this(...)` and `base(...)`.
Refuse:

- unless the tool finds all of them and proves which constructor each reaches, which a Python cooperative `super()`, `cls(...)`, or a class passed as a value can prevent;
- when something else uses the arguments of a creation, such as a Python `__new__`, a metaclass's `__call__`, or an exception's `args`.

### Locks

A Java `synchronized` method, and a C# one with `[MethodImpl(MethodImplOptions.Synchronized)]`, locks its object, or its class when it is static.
A refactoring that makes a method static or not static, or moves it to another container, refuses such a method.

## New names

A page that links here says in which scope the tool looks for the name.
[Rename](refactorings/rename.md) has its own rules.

- The name is a valid identifier that is not a keyword.
- It is not declared or used in that scope, nor a token in a conditionally excluded region of it ([H-19](behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration)).
- Adding it does not change what any existing name refers to, or which overload any existing call chooses, and the references that the refactoring writes reach the new declaration ([H-1](behavior-change-hazards.md#h-1-capture-hiding-and-overloads)).
- It takes no [role by convention](#members-with-a-role) for its kind of declaration.

## Every call is found

For a refactoring that changes what the calls of a function pass or get; a page that links here says which of these hold.

- Refuse a function used as a value (delegates, method groups, method references, function pointers, callbacks, `functools.partial`), since its calls cannot be updated.
- Refuse a call that passes arguments by unpacking (`*args`, `**kwargs`, spread).
- Refuse a call that would fail to bind, such as one with a missing argument: the tool must not make it succeed.
- Code that only inspects the signature is a [limitation](limitations.md#changed-signatures-and-external-callers), and no reason to refuse.

## Evaluation order

Refactorings that move expressions, or change how a value reaches a function, keep the order and the number of times every expression is evaluated.
Some can only do that when the expressions involved are independent.

Two expressions are **independent** when at most one of them has an observable effect (a write that the other or later code can see, I/O, throwing, or never returning), and neither reads anything the other writes.

- A literal, and reading a local variable or parameter that is certainly assigned and that neither expression writes, are independent of anything.
- Reading a local that may be unassigned, such as an unbound one in Python or a `let` before its declaration in JavaScript, can throw.
- What the tool cannot prove independent is dependent.

Where a language leaves an order unspecified (C++ function arguments, Go operands that are not calls), real programs still depend on what their compiler chooses.
So there too, change the written order, or narrow or widen the set of allowed orders, only when the expressions whose relative order could change are independent.

Only [Reorder Parameters](refactorings/reorder-parameters.md) has an option, `allowEvaluationOrderChanges` (optional, default `false`), which lets the order of arguments change, with a warning at each affected call.

## Standalone

Each tool runs without anything else installed, apart from what installs it ([npm is the standard way](library-cli-mcp-and-editor-interfaces.md#installing)), and without depending on the runtime or SDK of the repo being refactored.
Where possible it ships as a standalone executable; otherwise it brings its own runtime along.

- It may call the repo's own build tool to learn about the code.
  The C# tool loads a solution with the MSBuild of the .NET SDK that the repo uses, which `MSBuildLocator` finds.
- The Python tool starts with any Python that it finds, and then runs itself with [the version that the change is checked against](#one-version-at-a-time), or refuses when it cannot find that one.

## Opening a workspace may run its build

In every language, a tool may run the repo's build to learn which files, references and settings make up the program: C# part of it through MSBuild, Java the project's Maven or Gradle build for its class path.
It does so without a separate command or opt-in, for every call that loads the workspace, a preview and `doctor` too.
A build can do whatever the user can, so open a workspace only where you would build it.

## Whole-workspace

Refactorings operate on a workspace, not a single file: cross-file correctness (renames across files, partial classes, imports, headers) is required.

## Code that is compiled more than once

One file can be compiled in several contexts: a C++ header by each translation unit that includes it, a C# file by each project that links it and once for each target framework.
The preconditions and the verification hold for each context of the workspace; refuse when one fails them, or when the tool can't check one.
A file with [several names](limitations.md#files-with-several-names) through links is a limitation instead.

## Visible outside the workspace

The workspace is treated as the whole program: callers outside it (other repositories, compiled binaries that are not rebuilt) are not updated.
A refactoring that renames, removes or moves a declaration, or changes its signature, reports the warning `visible-outside-workspace` when code outside could be using that declaration, or when the tool cannot tell.
It never refuses for that reason, and no option turns the warning off.

- One warning for each such declaration, at its location, whose message names it and says what outside code would see.
- It does not change the commit prefix.
- The tool does not guess whether the project is a library: a public method of an application gets the warning too.
- Each page of a refactoring that can cause it links here.
  One that only adds a declaration, or only changes bodies, never does.

| Language | Code outside could use |
| --- | --- |
| C# | What is `public`, or `protected` in a type that is not sealed, with every type around it, and `internal` too in an assembly with `[InternalsVisibleTo]`. |
| Java | The same for `public` and `protected`, in a package that the module exports, or in any package when there is no `module-info.java`. Package-private too when Java files of the same package are outside the workspace, such as `src/test/java` beside a workspace of `src/main/java`. |
| C++ | What is declared in a header and has external linkage, except private members. |
| Python | What a module's `__all__` lists, and what has no name on its path (package, module, class, own name) that starts with an underscore, not counting dunder names. |
| TypeScript | What a module exports, or a script declares globally, with what outside code reaches through the type of an export, such as the members of an exported class, except `private` or `#` names. |
| Rust | What is `pub` with every module around it, or is re-exported by one that is. |
| Go | An exported name, in a package that is not `main`. |

- A parameter counts like its function where a call can name it (C#, Python).
- A local variable never counts.
- An import counts only in Python, by the rule above, when it is removed.

## Trivia

Whitespace and comments are preserved exactly outside the edited region and as faithfully as possible inside it.
A refactoring never refuses because a comment or documentation (a doc comment or a docstring) would be lost: it drops it, with the warning `comment-lost`.
[Change Comment and Remove Comment](refactorings/change-comment.md) don't report it for the comment that they are asked to change.
Any other case where trivia cannot be preserved, such as comments inside a selection that moves into a generated lambda header, has a warning, and is listed in each language repo.

## One version at a time

The Python tool checks a change against one version of Python, and does not ensure that it is valid on others that the project targets.
Its documentation says so near the start.

- The caller names the version with the option `python` (`--python 3.8`), or the project saves it as a setting of the tool.
- Otherwise, a project that allows exactly one minor version, as `requires-python = "==3.8.*"` does, names it.
- Refuse anything else: a range, no declaration, or one that cannot be read.
  The refusal says what the project declares, and gives the option and the setting to add.
- The version that happens to be installed, or to be first on `PATH`, never decides.

For the other languages, this is [open](TODO.md#spec-work).

## Language versions

Each tool targets the **latest** stable version of its language first, and then older ones as far back as is practical, including those past their end of life, whose projects often need refactoring before they can have tests.

- An older version gets the same guarantees.
  Where its compiler or parser gives less or wrong information, the tool works out what it needs or refuses.
- CI tests every supported version.
- Each language repo's README names the oldest [supported version](limitations.md#language-versions).
