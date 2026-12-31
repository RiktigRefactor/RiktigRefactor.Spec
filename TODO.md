# To do

The only cross-repo to-do list: open decisions and remaining work, across all repos.
Each repo's own `TODO.md` holds that repo's remaining work.

## Waiting for the owner

- [ ] Standalone, from [issue 55](https://github.com/RiktigRefactor/RiktigRefactor.Spec/issues/55) and the unmerged branch `standalone`.
  Whether to keep npm as a second way to install is answered: [npm is the standard way](library-cli-mcp-and-editor-interfaces.md#installing).
  Still open:
  - C#: an executable with `BuildHost` folders beside it (recommended), or one file that unpacks itself; and whether to use ReadyToRun (about twice the download, renames twice as fast).
  - TypeScript: Node SEA (recommended) or bun.
  - Linux: the oldest glibc (C++ needs 2.34 now), and whether Alpine (musl) is needed.
- [ ] Brand images: from `brand/` of the `.github` repo, upload `avatar.png` as the org's picture and `social-preview.png` as the repos' social previews.
- [ ] Whether [C#'s rule](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/pull/110) becomes the rule of the spec for every language: in Rename and Move Static Member, a string that is exactly the name refuses, unless it is only shown or compared.
  - ⭐ O1: Count first how many renames and moves it refuses on real projects, and make it the rule if they are few.
  - ❌ O2: Make it the rule now: there are no numbers from real projects, which [AGENTS.md](AGENTS.md#evidence-first) asks for.
  - ❌ O3: Leave it to each language: the hole that it closes is not particular to C#.
- [ ] Whether "fix by effect" with a table of effects, as in [Python's effects](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/143), becomes a page of the spec for every language.
  - ⭐ O4: Yes, with the effects and their observers in the spec, and each language's checkers in its repo.
  - ❌ O5: Keep it in each repo: an observer found in one language is then not looked for in the others.
- [ ] The other open decisions of the passes of 2026-12-30 about Python: its `TODO.md`, from [#143](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/143).
- [ ] The other open decisions of the passes of 2026-12-30 about C#: its `TODO.md`, from [#110](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/pull/110).

## After the adversarial passes of 2026-12-30

- [ ] Merge the fixes of the passes: [Python #143](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/143), [C# #111](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/pull/111) and [C# #110](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/pull/110).
- [ ] Run another [adversarial pass](hardening.md#5-adversarial-pass) on each of these until one is clean, since none was, so they [need it to keep their ✅](hardening.md#when-a-behavior-change-turns-up-later): Rename and Move Static Member in C#; Rename, Extract Non-capturing Lambda / IIFE, Extract Method and Move Static Member in Python.
- [ ] Count on real projects how much the new refusals of both languages refuse: they are broad, and were [not measured](AGENTS.md#evidence-first).
- [ ] Try in Python what the passes found in C#:
  - A name that reaches a lookup through a conditional, a variable, a list, a default value or a decorator argument.
  - A name that a library builds from another name.
  - A name that the runtime resolves again.
  - A place where the analysis gives no binding.
  - Generated text, such as a dataclass's `repr`.
- [ ] Try in C# what the passes found in Python:
  - A name in a string that is matched only when equal, and not as a word.
  - A trusted base class of a framework that looks members up on `this`.
  - APIs that ask who calls them.
  - A new file that is found by listing.
  - A serializer that finds types by name.
  - A type parameter named in a string.
- [ ] Try what the passes found in C# and in Python, as listed above, in Java, TypeScript and C++.
- [ ] In each language repo's `docs/hazards.md`, answer [H-22](behavior-change-hazards.md#h-22-files-and-types-found-by-listing), and check the answers to [H-1](behavior-change-hazards.md#h-1-capture-hiding-and-overloads), [H-5](behavior-change-hazards.md#h-5-binding-at-run-time) and [H-17](behavior-change-hazards.md#h-17-access-linkage-and-scope-of-the-new-place) again, which say more now.
  C# and Python have a test that counts the hazards.

## Spec work

- [ ] Commit subject templates for the refactorings without a page, such as Remove Unused Import / Using and Introduce Guard Clause.
- [ ] Pages for the refactorings that tools have and the spec does not: Inline Variable, Remove Dead Assignment, Introduce Guard Clause, Remove Unused Import / Using / Include, Move to Module, Move to Module Level, Extract Generator.
- [ ] When a project targets several versions of its language or runtime, which one a change is checked against, and whether the user must say so, as in Python: C#, C++, Java and TypeScript.
- [ ] Map the habit-hooks smells to refactorings in [when-and-why.md](refactorings/when-and-why.md), once their catalog is known.
- [ ] Check which blind spots, cheating-audit and safety-net items (BS, CH, FZ, MA) in [reviews/2026-12-03.md](reviews/2026-12-03.md) are still open.

## Inverse refactorings

Almost every refactoring should have its inverse available.
Rename, Reorder Parameters, Move Static Member and Move to Module are their own.

Specify, then implement, an inverse that no spec page or tool has:

- [ ] Inline Constant, for [Extract Constant](refactorings/extract-constant.md).
  TypeScript's Inline Variable inlines a module `const`, but not one that a function declaration reads.
- [ ] Inline IIFE, for [Extract IIFE](refactorings/extract-iife.md): [Inline Function](refactorings/inline-function.md) does not accept the lambda or local function that it writes.
- [ ] Inline Method, for [Extract Method](refactorings/extract-method.md) where it writes an instance method: Inline Function takes only free functions and static methods.
- [ ] Inline Parameter Object, for [Extract Object from Arguments](refactorings/extract-object-from-arguments.md).
- [ ] Duplicate Method, sending chosen calls to the copy, for [Replace Duplicate Method with Call](refactorings/replace-duplicate-method.md).
- [ ] Move the returns of the branches to one `return` after the `if`, for [Return from Each Branch](refactorings/return-from-each-branch.md).
- [ ] Unchain Ifs, for [Chain Exclusive Ifs](refactorings/chain-exclusive-ifs.md).
- [ ] Remove Guard Clause, back to a nested conditional, for Introduce Guard Clause.
  Introduce Else and then Invert If, both below, do most of it.
- [ ] Roll Loop, for [Unroll Loop](refactorings/unroll-loop.md).
- [ ] Introduce Parameter with a default value has no inverse: Replace Parameter with Value refuses a parameter with one.
- [ ] Remove Type Annotation, for [Add Type Annotation](refactorings/add-type-annotation.md) (Python).
- [ ] Remove Override Marker, for [Add Override Marker](refactorings/add-override-marker.md).
- [ ] Merge Variables, for [Split Variable](refactorings/split-variable.md).
- [ ] Move into Function, for Move to Module Level (Python and TypeScript).
- [ ] Inline Generator, for Extract Generator (Python).

The inverse is there only for some languages or forms:

- [ ] Inline Function, for a method that returns nothing: only Java inlines one, and the [spec page](refactorings/inline-function.md) asks for a returned value.
- [ ] Inline Function, for a body with statements before its `return`: C++ inlines only a body that is one returned expression.
- [ ] Inline Variable, for any value that Extract Variable takes out: Java inlines no method call or field read, and C++ only variables of scalar types.
- [ ] Convert Static Method to Instance Method does not accept [every form that Make Method Static gives](refactorings/convert-to-instance-method.md), such as a Python `@staticmethod` and a C# receiver passed by `ref` or `in`.

## Missing refactorings that cleaning up the C# repo showed

From [the cleanup of the C# repo](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/pull/106) with only Riktig.
The counts are estimates from reading that code.
Before building each one, do its job by hand in [10 real places](hardening.md#before-building-10-real-places).

- [ ] Replace Duplicate Constant or Field: use one of several equal ones everywhere, and delete the others.
  About 27 copies, such as `ProjectFile` in 21 test classes.
- [ ] Replace Duplicate Type, for types with the same members: 4 places, such as the private record `Problem`.
- [ ] Remove Unused Member, aware of tests: a member that only tests use is kept alive by them, so say so, and which tests.
  `RunAsync` of 12 command classes is such a member.
- [ ] Remove Unused Parameter, with its arguments: 3 places, each hidden by a discard such as `_ = method;`.
- [ ] Extract Method with early return: for a selection where only some paths return, the new method says whether to return, and the caller does, as in `if (F() is { } result) return result;`.
  At least 5 long methods.
- [ ] Change a parameter or return type to a wider or narrower one, including nullable or not: 3 places, where it kept Replace Duplicate Method from merging equal bodies.
- [ ] Convert between `=>` and a block, and between `if`-return and `?:`, each in both directions.
  The difference keeps Replace Duplicate Method from merging methods.
- [ ] Slide Statement: reorder a statement past others that it does not affect, and that do not affect it.
  4 places, where it would make two pieces of code equal.
- [ ] Instructions, as [recipes](refactorings/recipes.md), for what takes several steps:
  - Replace code with a call to an existing method: Extract Method, then Replace Duplicate Method.
    Over 100 places.
  - Turn differing code into a function parameter, for functions that are otherwise equal.
    About 25 entry points of refactorings differ only in a title and a lambda.

## Loop conversions

Convert between the ways to write the same iteration, each with its inverse.
None has a spec page or a tool yet.
Before building each one, do its job by hand in [10 real places](hardening.md#before-building-10-real-places).

- [ ] Index loop to for-each, and back.
  Refuse when the index is used for more than reading the element, or when the body can change the collection.
- [ ] Loop that builds a list to an eager pipeline, and back: a Python list comprehension, C# `Select` and `Where` with `ToList`, TypeScript `map` and `filter`, and Java streams that are collected at once.
  Refuse `break`, `return` and `await` in the body, and a closure that could tell one loop variable from several.
- [ ] Function that builds and returns a list to a generator, and back.
  It runs later, perhaps never or more than once, so effects and exceptions move: decide what to refuse.
- [ ] Between two pipeline forms: LINQ query and method syntax, and Python `map` or `filter` and a comprehension.
- [ ] After the synchronous ones, the async forms that keep the awaits one after another: first a Python async comprehension, then async generators, then `await foreach` and async LINQ in C#.
  Refuse to make awaits overlap (`Task.WhenAll`, `Promise.all`, `asyncio.gather`), which changes behavior, and to pass an async lambda to a synchronous `Select`, `map`, `filter` or `forEach`.

## Implement in the language repos

Every language (C#, C++, Java, TypeScript and Python) unless noted.
New refactorings and options go to Python first, then C#, then the others.
What is named is what is missing on `main`.

Writing files, requests and the MCP server:

- [ ] The [`request` command](library-cli-mcp-and-editor-interfaces.md#cli), which takes a JSON request: Java, TypeScript, C++, Python.
- [ ] `--commit` refuses when [anything in the repository is not committed](commit-message-generation.md#committing), and no longer looks for the files that matter: Python, C++, Java and TypeScript.
- [ ] Report a file outside the workspace, or a position outside its file, as a [mistake in the request](library-cli-mcp-and-editor-interfaces.md#mistakes-in-a-request): C++ (positions, `invalid-location`).

From the decisions:

- [ ] C++: Extract IIFE and Extract Method return [a variable declared in the selection and used after it](refactorings/extract-iife.md#a-variable-declared-in-the-selection-and-used-after-it), when there is one and its type is trivially copyable.
- [ ] [`additionalOccurrences`](request-and-result-protocol.md#several-locations), with its [flags](library-cli-mcp-and-editor-interfaces.md#several-locations) and [labeled markers](test-case-format.md#labeled-markers): TypeScript and C++ for Extract Constant and Extract Variable; C# for occurrences in other files in Extract Constant.
- [ ] [`allOccurrences`](request-and-result-protocol.md#all-occurrences), with `--all`, `replacedOccurrences` and refusals that name every obstacle: Extract Variable, Extract Constant, and Extract IIFE with `newName`, in C++, Java and TypeScript; and Extract Constant and Extract IIFE in C#.
- [ ] With [`allOccurrences`](request-and-result-protocol.md#what-is-a-match), cover an expression that means the same though it is written with `this.` or the name of a type, or without: Python, where `self.` is always written, for a module's name before a function, TypeScript, C++ and Java.
  Also say in the result, with its place, which expression looks the same to a reader but is not included, as C# does with the warning `similar-expression-left`: Python, and the others with `allOccurrences`.
- [ ] Prereleases as `-ci.N` in the npm packages, tags and update checks: C# and TypeScript, which use `-main.N`.
  Switch right after a version bump, because `-ci.9` sorts before `-main.8` of the same version.
- [ ] Refuse to publish a version that is not above the latest release, and raise the version in `main` after a release, as Python's `scripts/release_version.py` does: TypeScript, whose `publish.yml` never commits the version.
- [ ] Check that C#, TypeScript and C++ treat [a workspace that is only a part of a project](library-cli-mcp-and-editor-interfaces.md#mistakes-in-a-request) as a mistake in the request.

Shared rules, to audit in every refactoring:

- [ ] Look for checks that recognize a function, type or module by how its name is spelled, and so miss it under another name: C#, TypeScript, Java, C++ and Python 2.
  In Python, 82 of the combinations that were tried changed behavior; its test `test_functions_under_another_name.py` tries each dangerous function under every form of name.
  Such forms are `using X = ...` and `using static` in C#, `import { a as b }`, `import * as m`, re-exports and `const g = f` in TypeScript, static imports and method references in Java, `using`, `typedef`, namespace aliases and function pointers in C++, and `import ... as` and `g = f` in Python 2.
  First only investigate: count as a bug only a program that behaves differently after the change, where the same program with the plain name is refused.
- [ ] Write `(?:...)` with three dots in help and messages, since `…` comes out as `?` where the output is not UTF-8: C#, TypeScript, C++.
- [ ] Refuse a conflict that a page predicts with a code of the language's own, not `internal-verification-failed`: C++.
- [ ] Refuse detected access by name, and warn instead only in Rename with `allowDynamicAccess`: C++.
- [ ] Follow the rules on [caller information](correctness-and-refusal-principles.md#caller-information), [moving and copying statements](correctness-and-refusal-principles.md#moving-and-copying-statements), [members with a role](correctness-and-refusal-principles.md#members-with-a-role) and [new names](correctness-and-refusal-principles.md#new-names): C++.

Features:

- [ ] Batch mode: several refactorings together, with locations in the original files.
  It is switched off in every language, and out of the docs, until there is a reliable way to handle entries that affect each other.
  Python and C# keep the implementation and its tests behind a switch; C++, Java, TypeScript and Python 2 never had it.
  The specification had it in [the protocol](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/ccb49382b30c086535b2d52322f757caa0f6c94f/request-and-result-protocol.md#batch-mode), [the interfaces](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/ccb49382b30c086535b2d52322f757caa0f6c94f/library-cli-mcp-and-editor-interfaces.md#cli), [commit messages](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/ccb49382b30c086535b2d52322f757caa0f6c94f/commit-message-generation.md) and [test cases](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/ccb49382b30c086535b2d52322f757caa0f6c94f/test-case-format.md#batch-tests).
  Known problems:
  - A name in an option, such as `parameters` of Reorder Parameters, is read after the batch's renames, not in the original files, so with two parameters swapped it means the other one.
    Python has an unfinished fix in [#87](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/87), on the branch `batch-names-in-options`.
    C# refuses instead, also when the option and the rename mean different things that have one name.
  - When two actions insert text at the same place, their own shares of the edits don't tell the order.
  - The location of an action can be in text that another one changed.
  - Which of two conflicting actions is refused: the later in the input, as the specification had it, or the later in the files, as Python does for some.
  - `--commit` for a batch: one commit with a trailer for each action, or one for each step, as a recipe needs.
  - Loading the workspace once is most of what a batch saves, but each action runs alone and again after the others.
  - Test cases for overlap, collision, swap, nested selection and order independence, in every language.
- [ ] `verify-commit` everywhere.
- [ ] `--version`: Python, Java, TypeScript and C++.
- [ ] Specify a shorter way to run many steps on one file, which now repeat `--experimental --file FILE` on every command, such as opting in once for a project.
- [ ] One command for the whole [Lift Conditional](refactorings/recipes.md#the-same-condition-is-tested-again-and-again-in-nested-code), for which the [Gilded Rose tutorial](https://github.com/RiktigRefactor/RiktigRefactor.Tutorial.GildedRose) needs 53 commands for three conditions.
- [ ] Move Static Member: [`widenAccessibility`](refactorings/move-static-member.md#widening-accessibility) and [`createTarget`](refactorings/move-static-member.md#creating-the-target) in C++, Java and TypeScript (issues [C++ #5](https://github.com/RiktigRefactor/RiktigRefactor.CPP/issues/5), [Java #3](https://github.com/RiktigRefactor/RiktigRefactor.Java/issues/3) and [TypeScript #3](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript/issues/3)).
- [ ] Make Method Static: [`pass: "members"`](refactorings/make-method-static.md#passing-members) in C#, C++, Java and TypeScript, C# first.
  It gives copies of a method in several classes the same signature, which Replace Duplicate Method needs; passing the receiver gives each a parameter of its own class.
  The tests of the C# repo have 20 copies of `PathOf` and 16 of `RestoreAsync` that differ only in their class.
- [ ] Reorder Parameters in C++, Java and TypeScript.
- [ ] Change Comment and Remove Comment in C#: count in real projects how often a generated interceptor makes the tool refuse, and decide whether to accept a change of its locations only.
- [ ] [Harden](hardening.md#steps) Change Comment and Remove Comment, which are built and experimental: the adversarial pass by another model is missing in every language.
- [ ] Answer hazard [H-21](behavior-change-hazards.md#h-21-comments-that-something-reads) for the existing refactorings in each `docs/hazards.md`: they can drop or move a comment that the language reads, with only `comment-lost`.
- [ ] [Harden](hardening.md#steps) Change Type Annotation in Python, which is built and experimental: the adversarial pass by another model is missing.
- [ ] [Add Override Marker](refactorings/add-override-marker.md): Python first, then Java, TypeScript and C++, and then [harden](hardening.md#steps) it in each.
  C# has none, since `override` changes behavior there.
  The [10 real places](hardening.md#before-building-10-real-places) were only in Python: before building it in another language, look at 10 there.
  In Python, the [first adversarial pass](https://github.com/RiktigRefactor/RiktigRefactor.Python/blob/main/docs/hazards.md#adversarial-passes) was not clean, so it needs another one.
  It left two decisions: whether classifiers such as `Programming Language :: Python :: 3.8` count as a declared version, and whether an import hook that sees the new import is refused or a limitation.
- [ ] Perhaps an option for Extract Variable with `allOccurrences` that trusts calls of other libraries [not to change the value in the middle](refactorings/extract-variable.md#all-occurrences), with a warning, if the refusals turn out to hurt in real use.
- [ ] Consolidate Duplicate Conditional Fragments, Move Statement into Branches, Split And-Condition, Join Nested Ifs and Chain Exclusive Ifs in C++, Java and TypeScript.
- [ ] [Introduce Empty Conditional](refactorings/introduce-empty-conditional.md) and [Replace Condition with Known Value](refactorings/replace-condition-with-known-value.md) in C++, Java and TypeScript, and a [lone empty statement replaced](refactorings/move-statement-into-branches.md#generated-form) by Move Statement into Branches in C#.
- [ ] [Split Variable](refactorings/split-variable.md) and [Simplify Constant Condition](refactorings/simplify-constant-condition.md) in C++, Java and TypeScript, which most [recipes](refactorings/recipes.md) need.
- [ ] Decide whether Rename in TypeScript needs [`trustTypeHints`](refactorings/rename.md#type-hints) for `any` and assertions.
  This comes before anything else about types in TypeScript, since it decides how well Rename works in messy code.
- [ ] Write out an inferred type, where the compiler already knows it: a missing annotation in TypeScript, and `var` to the type and back in C# and Java.
  Adding a type annotation as in Python brings little in TypeScript: annotations are gone after compiling, a wrong one is a compile error, and editors already infer them.
  Check what can still change: decorator metadata (`emitDecoratorMetadata`), imports that are no longer only types, and conversions in C# when the type is not exactly the inferred one.
- [ ] Rename: refuse where [generated text](refactorings/rename.md#generated-text) that contains the name is visibly used, or warn with `allowNameTextChanges`: every language that generates such text, C# first.
- [ ] Decide whether renaming an enum member follows the same rule as [generated text](refactorings/rename.md#generated-text), where the language converts the member to its name.
- [ ] Later: [decide whether Rename refuses when a class's short name is compared as text](https://github.com/RiktigRefactor/RiktigRefactor.Spec/issues/59), in C#, Java and Python.
- [ ] Rename of a method in real Python code: decide what to accept next.
  Of 749 methods of nine packages, none is accepted, also with `trustTypeHints` and `allowOpenClass`, and 102 with `allowDynamicAccess` too; of the 99 methods of an application (asciinema 2.4), 8 without options, 32 with the two and 36 with all three.
  In the packages, reflection anywhere in the program refuses all 102.
  A smarter reflection check is not worth building: a prototype that reads computed names (`"visit_" + kind`) and knows the class of the object accepted 13 more methods of 749, all in one project, none of asciinema and none of 20 in pip, since nearly every program also has uses that neither can judge, such as `pickle.loads`, `exec` and `f.__code__`.
  With every option, this refuses the rest (methods refused, and how many would be accepted if only that reason were gone):

  | Reason | Packages | Application |
  | --- | --- | --- |
  | A decorator on the method: a project's own (`@hookimpl`, 127 in pluggy), or `property` (30 and 19) | 190 (150) | 19 (18) |
  | A test that unittest finds by its name (164), or a name of the base class (18); rightly refused | 182 (169) | 0 |
  | A base class that is not known, such as one of another package | 77 (24) | 2 (2) |
  | A class under an `if` at module level (tomlkit), or in another class | 77 (0) | 0 |
  | Hints that are missing or say too little, such as `Any` | 36 (35) | 29 (29) |
  | `__slots__`, `__getattr__` and other hooks | 31 (7) | 0 |
  | The name is defined twice, as with `@overload` or a setter | 21 (0) | 0 |
  | A private name (`__name`) | 1 (0) | 11 (11) |
  | Other | 32 (12) | 2 (0) |

- [ ] [Collapse Else-If, Expand Else-If](refactorings/collapse-else-if.md) and [Remove Empty Conditional](refactorings/remove-empty-conditional.md): C#, then C++, Java and TypeScript.
- [ ] [Remove Unused Returned Value](refactorings/remove-unused-returned-value.md): C++ and TypeScript.
- [ ] [Introduce Parameter](refactorings/introduce-parameter.md): C++, Java and TypeScript.
- [ ] [Add Returned Value](refactorings/remove-unused-returned-value.md#add-returned-value), in every language, if someone needs it.
- [ ] Python: module-qualified names in commit subjects.
- [ ] Opt-in [telemetry](testing-releases-and-telemetry.md#telemetry).
- [ ] Rust and Go are on hold.

## Close the readability gap that the Tennis kata shows

In the [Tennis example](evaluating-ai-refactoring-with-katas.md#example-tennis-in-python), code edited by hand was much more readable than code refactored with Riktig.
Python first.

- [ ] Extract Method for [a block whose every path returns](refactorings/extract-iife.md#not-the-tail): C++, Java and TypeScript.
- [ ] Turn a ladder of `if`s into a lookup, without changing the results for other values.
- [ ] Turn string building with `x = ""; x += a` into one expression, and concatenation into an f-string.
- [ ] Drop checks that are always true, such as `points >= 0`, where that can be proven.
- [ ] Split an overlong conditional return.
- [ ] Invert If: negate the condition and swap the branches, for an `if` with an `else` and a condition that is a plain boolean.
  It is its own inverse, and writes the condition as Simplify Negation does.
- [ ] Simplify Negation: write the exact opposite of a negated condition, such as `x is null` for `!(x is not null)`, `a != b` for `!(a == b)` and `i >= n` for `!(i < n)`.
  Leave the `!` where the opposite is not exact: operators that the program defines, and `<` and the like with `NaN` or a missing value.
  De Morgan's laws only on request, since the result is not always easier to read.
  Invert If and Introduce Guard Clause use the same rules for the conditions that they negate.
- [ ] Remove Redundant Else: move the statements of an `else` after the `if`, when the end of the `if` body can't be reached.
  Refuse when a name that the `else` declares would conflict there.
- [ ] Introduce Else, its inverse: move the statements after such an `if` into an `else`.
- [ ] Replace Duplicate Function for functions that differ only in parameter names.
- [ ] Remove leftover parentheses, and tidy the blank lines and long lines that refactorings leave.

## Per-language gaps

C#:

- [ ] Extract IIFE: accept selections in switch sections and top-level statements; warn about trivia.
- [ ] A workspace that is not restored is refused; consider restoring it automatically.
- [ ] `Refactor-Tool` reads `0.0.0-ci.N` on untagged builds (MinVer).
- [ ] The command classes take a `describe` delegate across 17 commands; consider a table-driven registry.

C++:

- [ ] Extract IIFE refuses anything inside a template.

Java:

- [ ] Move from JDK 25 to JDK 29, the next long-term support release, planned for September 2027.
  Code that uses features of Java 26 or later is not supported until then.
- [ ] Rename records together, and labels.

Python:

- [ ] Run riktig-py directly on the last 4 versions of Python (3.12 to 3.15 now, and 3.13 to 3.16 once 3.16 is released), and check older projects through a probe.
  For an older project, the tool runs on the newest of these versions that is installed, and a small probe runs on the Python that the project uses, as in Python 2.
  No version loses support or refactorings, and the code of the tool can use what the oldest of the 4 versions has.
  The steps are in [Python's to-do list](https://github.com/RiktigRefactor/RiktigRefactor.Python/blob/main/TODO.md).
  When the probe is there, update [Standalone](correctness-and-refusal-principles.md#standalone), which says that the tool runs itself with the version that it checks against.

TypeScript:

- [ ] TypeScript is pinned to 6.0.3 because 7.x has no classic compiler API, and Dependabot ignores majors; revisit when 7.x has one.
- [ ] Decorator-metadata selections; `using` is untested; Node 22 or 26 LTS (`engines` says 22 or later).

## C#: correctness review

- [ ] Generated code and source generators, beyond the existing refusals and the test that a rename changing generated output is refused.
- [ ] Whether every edge-case assertion really depends on its edge case.
- [ ] The scripts and workflows.
- [ ] A catalog, in the repo, of every construct where the text of a name affects behavior, from the C# spec ("inferred", "name of", "simple name", string-valued attributes) and from where Roslyn's lowering and emit read `Symbol.Name`.
  Each entry gets a case or a documented limitation.
- [ ] Compare the `IOperation` trees of every changed member before and after, treating only the intended renames as equal, in place of the ad-hoc checks in the Rename and Extract IIFE verifiers.
- [ ] Run case programs in a separate process or on a thread of bounded stack size: one that overflows the stack kills the test host.

## Testing infrastructure

- [ ] Check that CI is green on `main` in every language repo.
- [ ] Attack corpora that run every night, as in C#, Java and Python: TypeScript, C++ and Python 2; and new random programs every night, also in C#.
- [ ] Fuzzing: the nightly run covers riktig-py over the Python corpus, and local runs cover C#, Python, TypeScript and Java.
  Add C++ and C# corpus entries, and reduce failures to test cases.
  Count, for each refactoring on a release commit, the applications, projects and breakages that the [threshold](testing-releases-and-telemetry.md#releases) needs.
  Round-trip Make Method Static and its inverse for [the forms that the inverse accepts](testing-releases-and-telemetry.md#fuzzing).
  Find sites for Collapse and Expand Else-If, Remove Empty Conditional, Remove Unused Returned Value, Introduce Parameter and Add Type Annotation in Python.
- [ ] Differential execution against the corpus projects' own test suites.
- [ ] Spec-coverage report: which sections of the language specification have no tests, from a shared list of section numbers per language so that citations can be checked.
- [ ] Document filtered test runs in the TypeScript, Java and C++ AGENTS.md, and a recipe without `mise` in each repo.

## Performance dashboard (`perf/`)

- [ ] Pin the performance projects in FuzzTesting's corpus, and make each `perf/config.json` [name a project there](testing-releases-and-telemetry.md#fuzzing).
- [ ] Fork these projects into `RiktigRefactor-Corpus` (cloud sessions can't fork) and change `repo` in each `perf/config.json`: `jbogard/MediatR` and `Radarr/Radarr` (C#), `cheeriojs/cheerio` and `date-fns/date-fns` (TypeScript), `jbeder/yaml-cpp` and `abseil/abseil-cpp` (C++), `hamcrest/JavaHamcrest` and `apache/lucene-solr` (Java), `python-pendulum/pendulum` (Python).

## CI performance

Measured 2026-12-24.

- [ ] C++: run `clang-tidy` in parallel (`run-clang-tidy`), and try a compiler cache.
- [ ] C#, Java and TypeScript: build the packages without running `build-and-test` again after Build and Test passed on the same commit.
- [ ] C++: check that a later Release run on `main` restores the macOS x64 static LLVM cache (arm64 did after the tool caches were turned off); each active branch still adds a Linux mise cache of about 1.7 GB toward the 10 GB limit.
- [ ] Spec: remove the lychee retry options from the link check unless they prove useful.

## Releases

- [ ] Publishing: reserve the `RiktigRefactor.*` prefix on NuGet; publish Java to Maven Central.
- [ ] Release automation as [the spec describes](testing-releases-and-telemetry.md#releases): an AI drafts the release and its notes, and a person approves it.

## Dependabot auto-merge

- [ ] Check that a Dependabot pull request in Python and FuzzTesting merges by itself.
- [ ] Check that the first Dependabot update of the .NET SDK in `global.json` passes CI and merges by itself.
- [ ] A Dependabot pull request that someone else pushed to, or had rebased by comment, is not merged automatically, because the checks run as that person: merge it by hand, or comment `@dependabot recreate`.
- [ ] Auto-merge cannot merge a Dependabot pull request that changes a workflow file that `main` has changed since the branch was made, because `GITHUB_TOKEN` may not: merge it by hand, or comment `@dependabot recreate`.

## Planned features (documented as limitations)

- [ ] A [plugin model](plugins.md), for additional refusals and for carrying a change further, so that Riktig needs no knowledge of frameworks and tools.
- [ ] Older language versions, for recovering legacy code: Python before 3.5, and older versions of the other languages.
- [ ] Conditional compilation (`#if`, C++ preprocessor), on request.
- [ ] Refactorings that remove `return`, `break`, `continue` or `await` from a selection, so that Extract IIFE can proceed.
- [ ] Reorder Parameters: extract blocking arguments to locals, as an opt-in, if refusals turn out to be common.
- [ ] Refactorings that [when-and-why.md](refactorings/when-and-why.md#what-the-tools-cannot-do-yet) says are missing:
  - Extract Interface, dependency injection, and replacing a global with a parameter.
  - Moving types and instance state, extracting a class or module, a forwarding stub for gradual migration, and narrowing visibility.
  - Near-duplicates and fragments; Replace Duplicate Method handles only whole identical methods.
  - Large classes, switch statements, primitive obsession and shotgun surgery.
- [ ] Refactorings that running habit-hooks on the C# repo showed to be missing:
  - Extract Superclass, or Pull Up for fields and methods, for setup that test classes share, such as a temporary directory and its `Dispose`.
  - Moving an instance method that does not use its receiver, such as a test, to another class, to split a large test class: 43 of the 111 oversized files in the C# repo are classes of test cases.
  - Turning a run of `if (x is not null) return x;` checks into one `a ?? b ?? c`, which would also let Extract Method take the checks out: `RenameInCompilingCodeAsync` in the C# repo has 55 statements, mostly such checks.

## Process and tooling

- [ ] Check the languages table of the org profile (`.github/profile/README.md`) against the commands and `--experimental` markers of each tool's current main, in the profile repo's generation.
- [ ] Skills to write: the test-case format, with `RIKTIG_WRITE_EXPECTED=1` and what `./tidy-code` deletes; cloud .NET setup without `mise`; `cpp-libtooling`; `maven-projects`; `node-projects`; `spec-authoring`, with a link check; `cloud-session-pr`; testing code that calls git; adding a CLI flag to many refactorings; adopting the conventions in a new repo.
- [ ] TypeScript: delete the temporary branches `diagnose-update-check` and `probe-links`, which a cloud session could not (HTTP 403).
- [ ] Put the link-check command, and how to read CI logs without signing in, in the AGENTS.md files.
- [ ] A default license (MIT) for the project, so that new-repo-setup doesn't ask.
- [ ] Add this project's extension intentions, dependency-update prefixes and a prefix for doc-only commits to the arlos-commit-notation skill.
