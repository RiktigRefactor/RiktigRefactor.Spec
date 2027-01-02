# To do

The only cross-repo to-do list: open decisions and remaining work.
Each repo's own `TODO.md` holds that repo's remaining work.

## Waiting for the owner

- [ ] Standalone ([issue 55](https://github.com/RiktigRefactor/RiktigRefactor.Spec/issues/55), unmerged branch `standalone`; [npm is the standard way](library-cli-mcp-and-editor-interfaces.md#installing) to install):
  - C#: an executable with `BuildHost` folders beside it (recommended), or one self-unpacking file; ReadyToRun or not (about twice the download, renames twice as fast).
  - TypeScript: Node SEA (recommended) or bun.
  - Linux: the oldest glibc (C++ needs 2.34 now), and whether Alpine (musl) is needed.
- [ ] Brand images from `brand/` of the `.github` repo: upload `avatar.png` as the org's picture and `social-preview.png` as the repos' social previews.
- [ ] Whether [C#'s rule](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/pull/110) becomes the spec's for every language: in Rename and Move Static Member, a string that is exactly the name refuses, unless it is only shown or compared.
  - ⭐ O1: First count how many renames and moves it refuses on real projects ([evidence first](AGENTS.md#evidence-first)), and adopt it if few.
  - ❌ O2: Adopt it now: no numbers from real projects.
  - ❌ O3: Leave it to each language: the hole it closes is not particular to C#.
- [ ] Whether "fix by effect" with a table of effects, as in [Python's effects](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/143), becomes a spec page for every language.
  - ⭐ O4: Yes: effects and their observers in the spec, each language's checkers in its repo.
  - ❌ O5: Keep it in each repo: an observer found in one language is then not looked for in the others.
- [ ] Other open decisions from the 2026-12-30 passes: in the `TODO.md` of Python ([#143](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/143)) and C# ([#110](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/pull/110)).

## After the adversarial passes of 2026-12-30

- [ ] None was clean, so repeat the [adversarial pass](hardening.md#5-adversarial-pass) until one is, to [keep the ✅](hardening.md#when-a-behavior-change-turns-up-later): Rename and Move Static Member in C#; Rename, Extract Non-capturing Lambda / IIFE, Extract Method and Move Static Member in Python.
- [ ] Count on real projects how much the new refusals of C# and Python refuse: they are broad and [unmeasured](AGENTS.md#evidence-first).
- [ ] Try in Python, Java, TypeScript and C++ what the passes found in C#:
  a name reaching a lookup through a conditional, variable, list, default value or decorator argument; a name a library builds from another; a name the runtime resolves again; a place where the analysis gives no binding; generated text, such as a dataclass's `repr`.
- [ ] Try in C#, Java, TypeScript and C++ what the passes found in Python:
  a name in a string matched only when equal, not as a word; a trusted framework base class that looks up members on `this`; APIs that ask who calls them; a new file found by listing; a serializer that finds types by name; a type parameter named in a string.

## Spec work

- [ ] Resolve where pages contradict each other:
  - [Trivia](correctness-and-refusal-principles.md#trivia) says that a comment never causes a refusal; [Change Type Annotation](refactorings/change-type-annotation.md) refuses one inside the old type.
  - [Limitations](limitations.md#conditional-compilation) refuses everything that touches `#if`; the principles [accept some](correctness-and-refusal-principles.md#conditional-code-around-a-statement).
  - [Extract Method](refactorings/extract-method.md) refuses `await`; Extract IIFE [accepts it in C#](refactorings/extract-iife.md#a-selection-that-awaits).
  - [Extract Variable](refactorings/extract-variable.md) refuses `a + b` out of `a + b + c`; the protocol says [it is a node](request-and-result-protocol.md#what-is-a-match).
  - Extract Variable says that Extract IIFE and Inline Function have its [rule on truth tests](refactorings/extract-variable.md#naming-a-condition-in-python); their pages don't state it.
- [ ] Whether every page that re-indents Python refuses a form feed in the indentation, as three do, and whether every page that refuses `locals()` refuses [the whole list](correctness-and-refusal-principles.md#locals-by-spelling), such as `exec` and `vars()`.
- [ ] Pages for the refactorings that tools have and the spec lacks: Inline Variable, Remove Dead Assignment, Introduce Guard Clause, Remove Unused Import / Using / Include (not in Python, where an import can run any code), Move to Module, Move to Module Level, Extract Generator.
  Also commit subject templates for refactorings without a page.
- [ ] C#, C++, Java and TypeScript: when a project targets several versions of its language or runtime, decide which one a change is checked against, and whether the user must say so, as in Python.
- [ ] A refactoring that adds or replaces a docstring, like [Change Comment](refactorings/change-comment.md), which leaves docstrings out, and [Add Type Annotation](refactorings/add-type-annotation.md).
- [ ] Map the habit-hooks smells to refactorings in [when-and-why.md](refactorings/when-and-why.md), once their catalog is known.

## Inverse refactorings

Almost every refactoring should have its inverse.
Rename, Reorder Parameters, Move Static Member and Move to Module are their own.

Specify, then implement, an inverse that no spec page or tool has:

| Inverse | Of | Note |
| --- | --- | --- |
| Inline Constant | [Extract Constant](refactorings/extract-constant.md) | TypeScript's Inline Variable inlines a module `const`, but not one that a function declaration reads |
| Inline IIFE | [Extract IIFE](refactorings/extract-iife.md) | [Inline Function](refactorings/inline-function.md) does not accept the lambda or local function it writes |
| Inline Method | [Extract Method](refactorings/extract-method.md) writing an instance method | Inline Function takes only free functions and static methods |
| Inline Parameter Object | [Extract Object from Arguments](refactorings/extract-object-from-arguments.md) | |
| Duplicate Method, sending chosen calls to the copy | [Replace Duplicate Method with Call](refactorings/replace-duplicate-method.md) | |
| Move the branches' returns to one `return` after the `if` | [Return from Each Branch](refactorings/return-from-each-branch.md) | |
| Unchain Ifs | [Chain Exclusive Ifs](refactorings/chain-exclusive-ifs.md) | |
| Remove Guard Clause, back to a nested conditional | Introduce Guard Clause | Introduce Else then Invert If (both below) do most of it |
| Roll Loop | [Unroll Loop](refactorings/unroll-loop.md) | |
| (none yet) | Introduce Parameter with a default value | Replace Parameter with Value refuses a parameter with one |
| Remove Type Annotation (Python) | [Add Type Annotation](refactorings/add-type-annotation.md) | |
| Remove Override Marker | [Add Override Marker](refactorings/add-override-marker.md) | |
| Merge Variables | [Split Variable](refactorings/split-variable.md) | |
| Move into Function (Python, TypeScript) | Move to Module Level | |
| Inline Generator (Python) | Extract Generator | |

The inverse exists only for some languages or forms:

- [ ] Inline Function: a method that returns nothing (only Java does; the [spec page](refactorings/inline-function.md) asks for a returned value), and a body with statements before its `return` (C++ inlines only one returned expression).
- [ ] Inline Variable, for any value Extract Variable takes out: Java inlines no method call or field read, C++ only variables of scalar types.
- [ ] Convert Static Method to Instance Method: accept [every form Make Method Static gives](refactorings/convert-to-instance-method.md), such as a Python `@staticmethod` and a C# receiver passed by `ref` or `in`.

## Missing refactorings that cleaning up the C# repo showed

From [cleaning up the C# repo](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/pull/106) with only Riktig; counts are estimates.
Before building one, do its job by hand in [10 real places](hardening.md#before-building-10-real-places).

- [ ] Replace Duplicate Constant or Field: use one of several equal ones everywhere and delete the others (about 27 copies, such as `ProjectFile` in 21 test classes).
- [ ] Replace Duplicate Type, for types with the same members (4 places, such as the private record `Problem`).
  Also to use an existing class, with more members, for an extracted one, as [C# PR 112](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/pull/112/commits/fe76edeffcd8678dcdbfc4bc674f927ebe374eb1) did with `SampleProject` by hand.
- [ ] Remove Unused Member, aware of tests: a member only tests use is kept alive by them, so say so, and which tests (`RunAsync` of 12 command classes).
- [ ] Remove Unused Parameter, with its arguments (3 places, each hidden by a discard such as `_ = method;`).
- [ ] Extract Method with early return, for a selection where only some paths return: the new method says whether to return, and the caller does, as in `if (F() is { } result) return result;` (5+ long methods).
- [ ] Change a parameter or return type to a wider or narrower one, including nullability (3 places where it blocked Replace Duplicate Method).
- [ ] Convert between `=>` and a block, and between `if`-return and `?:`, both directions (the difference blocks Replace Duplicate Method).
- [ ] Slide Statement: reorder a statement past others when neither affects the other (4 places).
- [ ] [Recipes](refactorings/recipes.md) for multi-step work:
  - Replace code with a call to an existing method: Extract Method, then Replace Duplicate Method (100+ places).
  - Turn differing code into a function parameter, for otherwise equal functions (about 25 refactoring entry points differ only in a title and a lambda).

## Loop conversions

Ways to write the same iteration, each with its inverse; no spec page or tool yet.
Before building one, do its job by hand in [10 real places](hardening.md#before-building-10-real-places).

- [ ] Index loop ↔ for-each.
  Refuse when the index is used for more than reading the element, or the body can change the collection.
- [ ] Loop that builds a list ↔ eager pipeline: Python list comprehension, C# `Select`/`Where` with `ToList`, TypeScript `map`/`filter`, Java streams collected at once.
  Refuse `break`, `return` and `await` in the body, and a closure that could tell one loop variable from several.
- [ ] Function that builds and returns a list ↔ generator.
  It runs later, maybe never or more than once, so effects and exceptions move: decide what to refuse.
- [ ] LINQ query ↔ method syntax; Python `map`/`filter` ↔ comprehension.
- [ ] After the synchronous ones, async forms that keep awaits one after another: Python async comprehension first, then async generators, then C# `await foreach` and async LINQ.
  Refuse to make awaits overlap (`Task.WhenAll`, `Promise.all`, `asyncio.gather`), and to pass an async lambda to a synchronous `Select`, `map`, `filter` or `forEach`.

## Implement in the language repos

Every language (C#, C++, Java, TypeScript, Python) unless noted.
New refactorings and options go to Python first, then C#, then the others.
Listed is what is missing on `main`.

Writing files, requests and the MCP server:

- [ ] The [`request` command](library-cli-mcp-and-editor-interfaces.md#cli), which takes a JSON request: Java, TypeScript, C++, Python.
- [ ] `--commit` refuses when [anything in the repository is uncommitted](commit-message-generation.md#committing), no longer looking for the files that matter: Python, C++, Java, TypeScript.
- [ ] Report a file outside the workspace, or a position outside its file, as a [mistake in the request](library-cli-mcp-and-editor-interfaces.md#mistakes-in-a-request): C++ (positions, `invalid-location`).

From the decisions:

- [ ] C++: Extract IIFE and Extract Method return [a variable declared in the selection and used after it](refactorings/extract-iife.md#a-variable-declared-in-the-selection-and-used-after-it), when there is one and its type is trivially copyable.
- [ ] [`additionalOccurrences`](request-and-result-protocol.md#several-locations), with its [flags](library-cli-mcp-and-editor-interfaces.md#several-locations) and [labeled markers](test-case-format.md#labeled-markers): TypeScript and C++ for Extract Constant and Extract Variable; C# for occurrences in other files in Extract Constant.
- [ ] [`allOccurrences`](request-and-result-protocol.md#all-occurrences), with `--all`, `replacedOccurrences` and refusals that name every obstacle: Extract Variable, Extract Constant, and Extract IIFE with `newName`, in C++, Java and TypeScript; Extract Constant and Extract IIFE in C#.
- [ ] [`allOccurrences` matches](request-and-result-protocol.md#what-is-a-match):
  - Cover an expression that means the same with or without `this.` or a type name: C++, Java, TypeScript; Python (`self.` is always written) for a module's name before a function.
  - Say in the result, with its place, which expression looks the same to a reader but is not included, as C# does with the warning `similar-expression-left`: every language with `allOccurrences`.
- [ ] Prereleases as `-ci.N` in npm packages, tags and update checks: C# and TypeScript, which use `-main.N`.
  Switch right after a version bump, since `-ci.9` sorts before `-main.8` of the same version.
- [ ] TypeScript (its `publish.yml` never commits the version): refuse to publish a version not above the latest release, and raise the version in `main` after a release, as Python's `scripts/release_version.py` does.
- [ ] Check that C#, TypeScript and C++ treat [a workspace that is only part of a project](library-cli-mcp-and-editor-interfaces.md#mistakes-in-a-request) as a mistake in the request.

Shared rules, to audit in every refactoring:

- [ ] C#, TypeScript, Java, C++, Python 2: find checks that recognize a function, type or module by its spelling, and so miss it under another name (in Python, 82 tried combinations changed behavior; `test_functions_under_another_name.py` tries each dangerous function under every form of name).
  Forms: C# `using X = ...`, `using static`; TypeScript `import { a as b }`, `import * as m`, re-exports, `const g = f`; Java static imports, method references; C++ `using`, `typedef`, namespace aliases, function pointers; Python 2 `import ... as`, `g = f`.
  First only investigate: a bug is only a program that behaves differently after the change, where the same program with the plain name is refused.
- [ ] Write `(?:...)` with three dots in help and messages (`…` comes out as `?` where output is not UTF-8): C#, TypeScript, C++.
- [ ] C++: refuse a conflict that a page predicts with a code of its own, not `internal-verification-failed`.
- [ ] C++: refuse detected access by name; only Rename with `allowDynamicAccess` warns instead.
- [ ] C++: follow the rules on [caller information](correctness-and-refusal-principles.md#caller-information), [moving and copying statements](correctness-and-refusal-principles.md#moving-and-copying-statements), [members with a role](correctness-and-refusal-principles.md#members-with-a-role) and [new names](correctness-and-refusal-principles.md#new-names).
- [ ] Each repo's `docs/hazards.md`:
  - Answer the [hazard catalogue](behavior-change-hazards.md) for the refactorings without answers: TypeScript, all but Extract Method and the two for comments; Python, the experimental ones.
    C#, Java and C++ have this in their own lists.
  - Answer [H-21](behavior-change-hazards.md#h-21-comments-that-something-reads) for the existing refactorings: they can drop or move a comment the language reads, with only `comment-lost`.
  - Answer [H-22](behavior-change-hazards.md#h-22-files-and-types-found-by-listing), and recheck [H-1](behavior-change-hazards.md#h-1-capture-hiding-and-overloads), [H-5](behavior-change-hazards.md#h-5-binding-at-run-time) and [H-17](behavior-change-hazards.md#h-17-access-linkage-and-scope-of-the-new-place), which say more now (C# and Python have a test that counts the hazards).
- [ ] Python, Java and TypeScript: the re-binding check skips text the refactoring rewrote (`edited_regions_are_rewritten`, `Mode.STRUCTURAL`, `unchecked` and pure insertions); compare names there too, or say in each refactoring which check replaces it.
- [ ] Check whether TypeScript and Python still lack a general [dispatch check](correctness-and-refusal-principles.md#verification-after-transformation) after a change, having only checks before it in single refactorings.

Features:

- [ ] Static method ↔ extension method (C#).
- [ ] Batch mode: several refactorings together, with locations in the original files.
  Switched off everywhere and out of the docs until entries that affect each other are handled reliably.
  Python and C# keep code and tests behind a switch; C++, Java, TypeScript and Python 2 never had it.
  Former spec: [protocol](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/ccb49382b30c086535b2d52322f757caa0f6c94f/request-and-result-protocol.md#batch-mode), [interfaces](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/ccb49382b30c086535b2d52322f757caa0f6c94f/library-cli-mcp-and-editor-interfaces.md#cli), [commit messages](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/ccb49382b30c086535b2d52322f757caa0f6c94f/commit-message-generation.md), [test cases](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/ccb49382b30c086535b2d52322f757caa0f6c94f/test-case-format.md#batch-tests).
  Open problems:
  - A name in an option (`parameters` of Reorder Parameters) is read after the batch's renames, so with two parameters swapped it means the other one.
    Python has an unfinished fix ([#87](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/87), branch `batch-names-in-options`); C# refuses, also when option and rename mean different things of one name.
  - Edit shares don't order two actions' insertions at one place.
  - An action's location can be in text another changed.
  - Which conflicting action is refused: the later in the input (former spec), or in the files (Python, for some).
  - `--commit`: one commit with a trailer per action, or one per step, as a recipe needs.
  - Little is saved beyond loading the workspace once: each action runs alone and again after the others.
  - Test cases for overlap, collision, swap, nested selection and order independence, in every language.
- [ ] `verify-commit` everywhere.
- [ ] `--version`: Python, Java, TypeScript, C++.
- [ ] Specify a shorter way to run many steps on one file than repeating `--experimental --file FILE`, such as opting in once for a project.
- [ ] One command for [Lift Conditional](refactorings/recipes.md#the-same-condition-is-tested-again-and-again-in-nested-code): the [Gilded Rose tutorial](https://github.com/RiktigRefactor/RiktigRefactor.Tutorial.GildedRose) needs 53 commands for three conditions.
- [ ] Move Static Member in C++, Java and TypeScript: [`widenAccessibility`](refactorings/move-static-member.md#widening-accessibility) and [`createTarget`](refactorings/move-static-member.md#creating-the-target) ([C++ #5](https://github.com/RiktigRefactor/RiktigRefactor.CPP/issues/5), [Java #3](https://github.com/RiktigRefactor/RiktigRefactor.Java/issues/3), [TypeScript #3](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript/issues/3)).
- [ ] Make Method Static [`pass: "members"`](refactorings/make-method-static.md#passing-members) in C# (first), C++, Java and TypeScript.
  Copies of a method in several classes then share a signature, which Replace Duplicate Method needs (C# tests have 20 copies of `PathOf`, 16 of `RestoreAsync`).
- [ ] Reorder Parameters in C++, Java and TypeScript.
- [ ] Change Comment and Remove Comment in C#: count in real projects how often a generated interceptor causes refusal, and decide whether to accept a change of only its locations.
- [ ] [Harden](hardening.md#steps) the built, experimental Change Comment and Remove Comment (every language) and Python's Change Type Annotation: each lacks the adversarial pass by another model.
- [ ] [Add Override Marker](refactorings/add-override-marker.md): Python first, then Java, TypeScript and C++, then [harden](hardening.md#steps) each (not C#: `override` changes behavior there).
  Look at [10 real places](hardening.md#before-building-10-real-places) in each other language first; only Python's were looked at.
  Python's [first adversarial pass](https://github.com/RiktigRefactor/RiktigRefactor.Python/blob/main/docs/hazards.md#adversarial-passes) was not clean, so it needs another, and left two decisions: whether classifiers such as `Programming Language :: Python :: 3.8` count as a declared version, and whether an import hook that sees the new import is refused or a limitation.
- [ ] Perhaps an Extract Variable `allOccurrences` option that trusts other libraries' calls [not to change the value in the middle](refactorings/extract-variable.md#all-occurrences), with a warning, if the refusals hurt in real use.
- [ ] C++, Java and TypeScript:
  - Consolidate Duplicate Conditional Fragments, Move Statement into Branches, Split And-Condition, Join Nested Ifs, Chain Exclusive Ifs.
  - [Introduce Empty Conditional](refactorings/introduce-empty-conditional.md), [Replace Condition with Known Value](refactorings/replace-condition-with-known-value.md).
  - [Split Variable](refactorings/split-variable.md), [Simplify Constant Condition](refactorings/simplify-constant-condition.md), which most [recipes](refactorings/recipes.md) need.
  - [Introduce Parameter](refactorings/introduce-parameter.md).
- [ ] C#: a [lone empty statement replaced](refactorings/move-statement-into-branches.md#generated-form) by Move Statement into Branches.
- [ ] [Collapse Else-If, Expand Else-If](refactorings/collapse-else-if.md) and [Remove Empty Conditional](refactorings/remove-empty-conditional.md): C#, then C++, Java, TypeScript.
- [ ] [Remove Unused Returned Value](refactorings/remove-unused-returned-value.md): C++ and TypeScript.
- [ ] [Add Returned Value](refactorings/remove-unused-returned-value.md#add-returned-value), every language, if someone needs it.
- [ ] Decide whether Rename in TypeScript needs [`trustTypeHints`](refactorings/rename.md#type-hints) for `any` and assertions.
  Do this before anything else about TypeScript types: it decides how well Rename works in messy code.
- [ ] Write out an inferred type the compiler knows: a missing annotation in TypeScript, and `var` ↔ the type in C# and Java.
  Low value in TypeScript (annotations vanish on compile, wrong ones are compile errors, editors infer them).
  Check what can still change: `emitDecoratorMetadata`, imports no longer only types, C# conversions when the type is not exactly the inferred one.
- [ ] Rename: refuse where [generated text](refactorings/rename.md#generated-text) containing the name is visibly used, or warn with `allowNameTextChanges`: every language that generates such text, C# first.
- [ ] Decide whether renaming an enum member follows the [generated text](refactorings/rename.md#generated-text) rule, where the language converts the member to its name.
- [ ] Later: [decide whether Rename refuses when a class's short name is compared as text](https://github.com/RiktigRefactor/RiktigRefactor.Spec/issues/59) (C#, Java, Python).
- [ ] Rename of a method in real Python code: decide what to accept next.

  | Methods accepted | 749 of nine packages | 99 of asciinema 2.4 |
  | --- | --- | --- |
  | No options | 0 | 8 |
  | `trustTypeHints` and `allowOpenClass` | 0 | 32 |
  | Those and `allowDynamicAccess` | 102 | 36 |

  In the packages, reflection anywhere in the program refuses all 102 of these without `allowDynamicAccess`.
  A smarter reflection check is not worth building: a prototype accepted only 13 more of 749 (all in one project), none of asciinema or of 20 in pip, since nearly every program also has uses it cannot judge (`pickle.loads`, `exec`, `f.__code__`).
  With every option, the rest are refused for (in brackets: accepted if only that reason were gone):

  | Reason | Packages | Application |
  | --- | --- | --- |
  | A decorator on the method: a project's own (`@hookimpl`), or `property` | 190 (150) | 19 (18) |
  | A test unittest finds by name, or a base class's name; rightly refused | 182 (169) | 0 |
  | An unknown base class, such as another package's | 77 (24) | 2 (2) |
  | A class under a module-level `if`, or in another class | 77 (0) | 0 |
  | Missing or weak hints, such as `Any` | 36 (35) | 29 (29) |
  | `__slots__`, `__getattr__` and other hooks | 31 (7) | 0 |
  | The name is defined twice (`@overload`, setter) | 21 (0) | 0 |
  | A private name (`__name`) | 1 (0) | 11 (11) |
  | Other | 32 (12) | 2 (0) |

- [ ] Python: module-qualified names in commit subjects.
- [ ] Opt-in [telemetry](testing-releases-and-telemetry.md#telemetry).
- [ ] Rust and Go are on hold.

## Close the readability gap that the Tennis kata shows

In the [Tennis example](evaluating-ai-refactoring-with-katas.md#example-tennis-in-python), hand edits read much better than Riktig's.
Python first.

- [ ] Extract Method for [a block whose every path returns](refactorings/extract-iife.md#not-the-tail): C++, Java, TypeScript.
- [ ] Turn a ladder of `if`s into a lookup, without changing results for other values.
- [ ] Turn `x = ""; x += a` string building into one expression, and concatenation into an f-string.
- [ ] Drop checks proven always true, such as `points >= 0`.
- [ ] Split an overlong conditional return.
- [ ] Invert If: negate the condition and swap the branches, for an `if` with `else` and a plain boolean condition.
  It is its own inverse.
- [ ] Simplify Negation: write the exact opposite of a negated condition (`!(x is not null)` → `x is null`, `!(a == b)` → `a != b`, `!(i < n)` → `i >= n`).
  Keep the `!` where the opposite is not exact: program-defined operators, and `<` and the like with `NaN` or a missing value.
  De Morgan only on request (not always easier to read).
  Invert If and Introduce Guard Clause negate by the same rules.
- [ ] Remove Redundant Else: move an `else`'s statements after the `if` when the end of the `if` body is unreachable.
  Refuse when a name declared in the `else` would conflict there.
- [ ] Introduce Else, its inverse: move the statements after such an `if` into an `else`.
- [ ] Replace Duplicate Function for functions differing only in parameter names.
- [ ] Replace Duplicate Function: an option, such as `--allow-different-doc-string`, to accept functions that differ in their docstrings.
- [ ] Remove leftover parentheses, and tidy blank and long lines that refactorings leave.

## Per-language gaps

C#:

- [ ] Extract IIFE: accept selections in switch sections and top-level statements; warn about trivia.
- [ ] Consider restoring an unrestored workspace automatically, instead of refusing it.
- [ ] `Refactor-Tool` reads `0.0.0-ci.N` on untagged builds (MinVer).
- [ ] Consider a table-driven registry: command classes take a `describe` delegate across 17 commands.

C++:

- [ ] Extract IIFE refuses anything inside a template.

Java:

- [ ] Move from JDK 25 to JDK 29, the next LTS (planned September 2027); code using Java 26+ features is unsupported until then.
- [ ] Rename records together, and labels.

Python:

- [ ] Run riktig-py directly on the last 4 Python versions (3.12–3.15 now, 3.13–3.16 once 3.16 is out), and check older projects through a probe on the project's Python, run by the newest of those 4 installed, as in Python 2.
  No version loses support or refactorings; the tool's code can use what the oldest of the 4 has.
  Steps: [Python's to-do list](https://github.com/RiktigRefactor/RiktigRefactor.Python/blob/main/TODO.md).
  Then update [Standalone](correctness-and-refusal-principles.md#standalone), which says the tool runs itself with the version it checks against.

TypeScript:

- [ ] Pinned to 6.0.3 (7.x has no classic compiler API; Dependabot ignores majors); revisit when 7.x has one.
- [ ] Decorator-metadata selections; `using` is untested; Node 22 or 26 LTS (`engines` says 22 or later).

## C#: correctness review

- [ ] Generated code and source generators, beyond the existing refusals and the test that a rename changing generated output is refused.
- [ ] Whether every edge-case assertion really depends on its edge case.
- [ ] The scripts and workflows.
- [ ] A catalog in the repo of every construct where a name's text affects behavior, from the C# spec ("inferred", "name of", "simple name", string-valued attributes) and from where Roslyn's lowering and emit read `Symbol.Name`; each gets a case or a documented limitation.
- [ ] Replace the ad-hoc checks in the Rename and Extract IIFE verifiers with a before/after comparison of the `IOperation` trees of every changed member, treating only the intended renames as equal.
- [ ] Run case programs in a separate process or on a bounded-stack thread: a stack overflow kills the test host.

## Testing infrastructure

- [ ] Check that CI is green on `main` in every language repo.
- [ ] Nightly attack corpora, as in C#, Java and Python: add TypeScript, C++ and Python 2; and nightly new random programs, also in C#.
- [ ] Fuzzing (nightly: riktig-py over the Python corpus; local: C#, Python, TypeScript, Java):
  - Add C++ and C# corpus entries, and reduce failures to test cases.
  - Count per refactoring on a release commit the applications, projects and breakages the [threshold](testing-releases-and-telemetry.md#releases) needs.
  - Count toward it only applications whose changed lines the project's tests run; now a pass can mean no test covers the change.
  - Round-trip Make Method Static and its inverse for [the forms the inverse accepts](testing-releases-and-telemetry.md#fuzzing).
  - Find sites in Python for Collapse and Expand Else-If, Remove Empty Conditional, Remove Unused Returned Value, Introduce Parameter and Add Type Annotation.
  - Add a way to mark a corpus entry as an expected failure linking its limitation, as [the spec asks](testing-releases-and-telemetry.md#fuzzing), and restore the toolz entry with seed 1 that way (replaced by seed 2 because renaming a local function changed its `__name__`, which `test_compose_metadata` checks).
- [ ] Python, Java, TypeScript and C++: check that every edge-case assertion fails when the behavior at risk changes, not only under the naive implementation (C#: see its correctness review above).
- [ ] Add a test for each refusal code that none triggers, or delete the code:
  - Java: `already-static`, `annotation-processor`, `inner-class-creation`, `invalid-receiver`, `method-reference-shape`, `receiver-in-nested-class`, `recursive-call-receiver`, `target-not-found`, `writes-outer-variable`.
  - TypeScript: `class-name-not-in-scope`, `initializer-has-effects`, `option-not-supported`, `target-not-in-scope`.
  - C++: `input-has-errors`, `not-an-instance-method`, `unsupported-member`, `unsupported-option`.
  - C#: `call-does-not-bind`.
  - Python: `not-a-nested-function`, `not-statements-of-a-generator`.
- [ ] Differential execution against the corpus projects' own test suites.
- [ ] Spec-coverage report: which sections of each language specification have no tests, from a shared list of section numbers per language so citations can be checked.
- [ ] Document filtered test runs in the TypeScript, Java and C++ AGENTS.md, and a recipe without `mise` in each repo.

## Performance dashboard (`perf/`)

- [ ] Pin the performance projects in FuzzTesting's corpus, and make each `perf/config.json` [name a project there](testing-releases-and-telemetry.md#fuzzing).
- [ ] Fork into `RiktigRefactor-Corpus` (cloud sessions can't fork) and change `repo` in each `perf/config.json`: `jbogard/MediatR`, `Radarr/Radarr` (C#); `cheeriojs/cheerio`, `date-fns/date-fns` (TypeScript); `jbeder/yaml-cpp`, `abseil/abseil-cpp` (C++); `hamcrest/JavaHamcrest`, `apache/lucene-solr` (Java); `python-pendulum/pendulum` (Python).

## CI performance

- [ ] C++: run `clang-tidy` in parallel (`run-clang-tidy`), and try a compiler cache.
- [ ] C#, Java and TypeScript: build packages without rerunning `build-and-test` after Build and Test passed on the same commit.
- [ ] C++: check that a later Release run on `main` restores the macOS x64 static LLVM cache (arm64 did after the tool caches were turned off); each active branch still adds about 1.7 GB of Linux mise cache toward the 10 GB limit.
- [ ] Spec: remove the lychee retry options from the link check unless they prove useful.

## Releases

- [ ] Reserve the `RiktigRefactor.*` prefix on NuGet; publish Java to Maven Central.
- [ ] Release automation as [the spec describes](testing-releases-and-telemetry.md#releases): an AI drafts the release and notes, a person approves.

## Dependabot auto-merge

- [ ] Check that a Dependabot pull request in Python and FuzzTesting merges by itself.
- [ ] Check that the first Dependabot update of the .NET SDK in `global.json` passes CI and merges by itself.

Merge by hand, or comment `@dependabot recreate`, when a Dependabot pull request was pushed to or rebased by comment by someone else (checks run as that person), or changes a workflow file that `main` changed since the branch was made (`GITHUB_TOKEN` may not).

## Planned features (documented as limitations)

- [ ] A [plugin model](plugins.md), for extra refusals and for carrying a change further, so Riktig needs no knowledge of frameworks and tools.
- [ ] Older language versions, to recover legacy code: Python before 3.5, and older versions of the other languages.
- [ ] Conditional compilation (`#if`, C++ preprocessor), on request.
- [ ] Refactorings that remove `return`, `break`, `continue` or `await` from a selection, so Extract IIFE can proceed.
- [ ] Reorder Parameters: opt-in extraction of blocking arguments to locals, if refusals prove common.
- [ ] Refactorings [when-and-why.md](refactorings/when-and-why.md#what-the-tools-cannot-do-yet) says are missing:
  - Extract Interface, dependency injection, replacing a global with a parameter.
  - Moving types and instance state, extracting a class or module, a forwarding stub for gradual migration, narrowing visibility.
    Extracting a class with its instance state comes before Replace Duplicate Type in that C# PR 112 commit; it also changed behavior (creation order, restore, cleanup), which stays manual.
  - Near-duplicates and fragments (Replace Duplicate Method handles only whole identical methods).
  - Large classes, switch statements, primitive obsession, shotgun surgery.
- [ ] Refactorings that habit-hooks on the C# repo showed missing:
  - Extract Superclass, or Pull Up for fields and methods, for setup test classes share, such as a temporary directory and its `Dispose`.
  - Moving an instance method that does not use its receiver, such as a test, to another class, to split large test classes (43 of 111 oversized files).
  - Turning a run of `if (x is not null) return x;` into `a ?? b ?? c`, which would also let Extract Method take the checks out (`RenameInCompilingCodeAsync` has 55 statements, mostly such checks).

## Process and tooling

- [ ] Check the languages table in the org profile (`.github/profile/README.md`) against each tool's commands and `--experimental` markers on `main`, in the profile repo's generation.
- [ ] Skills to write: test-case format (with `RIKTIG_WRITE_EXPECTED=1` and what `./tidy-code` deletes); cloud .NET setup without `mise`; `cpp-libtooling`; `maven-projects`; `node-projects`; `spec-authoring`, with a link check; `cloud-session-pr`; testing code that calls git; adding a CLI flag to many refactorings; adopting the conventions in a new repo.
- [ ] TypeScript: delete the temporary branches `diagnose-update-check` and `probe-links` (a cloud session got HTTP 403).
- [ ] Put the link-check command, and how to read CI logs without signing in, in the AGENTS.md files.
- [ ] A default license (MIT) for the project, so new-repo-setup doesn't ask.
- [ ] Add this project's extension intentions, dependency-update prefixes and a doc-only commit prefix to the arlos-commit-notation skill.
