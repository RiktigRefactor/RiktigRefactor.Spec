# Principles

## Behavior preservation

A refactoring is correct if, for every input, the refactored program has the same **observable behavior** as the original: the same return values, outputs, side effects in the same order, and the same exceptions (by type and message) raised at the same points in the effect sequence.

It is critical that **tests** not be required nor expected.
These refactorings must be reliable even when the code being refactored lacks test coverage.

Out of scope (see [limitations.md](limitations.md)): performance, memory/allocations, stack depth, stack-trace contents, and compiler warnings.

A warning that a refactoring adds or removes is not a change of behavior, even where a build setting turns warnings into errors.
When the refactoring can be written in a form that adds no warning, the tool writes that form; when it cannot, it still proceeds rather than refusing.

## Soundness over completeness

- Each refactoring has explicit **preconditions**.
  If they hold, the result is guaranteed correct.
- If a precondition cannot be *proven*, the tool **refuses**.
  It never guesses.
- Every refusal carries a stable reason code, a human-readable explanation, the source location responsible, and where possible a suggested next step (e.g. "shrink the selection to exclude line 42").
- When an option can lift a refusal, the refusal message includes that option, spelled as the caller passes it (for example `--allow-caller-info-changes` in the CLI, `allowCallerInfoChanges` elsewhere).
- When future refactorings can get users out of a refusal (e.g. a transformation that removes a `return` from the selection), refusal messages should point to them.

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

A refactoring is **experimental** in a language until it has earned its ✅ there:

1. Its page has a safety argument with its assumptions.
1. Its preconditions are allow-lists.
1. The language repo's `docs/hazards.md` answers every hazard for it.
1. Each of its tests asserts on the code being refactored, so the test fails if the refactoring changes that code's behavior (see [test-case-format.md](test-case-format.md#assertions)).
1. An adversarial pass by a different model than the one that wrote it finds no behavior change.

Until a refactoring has an agreed place in this process, the CLI refuses it without `--experimental`, and the README does not show it as available.
The **core set** comes first: Rename, Extract Non-capturing Lambda / IIFE, and Move Static Member, in C# and Python.
They can be used without the flag while they earn their ✅; the README marks them as in development.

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

Some features pass a value taken from the source text at a call site: C# `[CallerFilePath]`, `[CallerMemberName]` and `[CallerArgumentExpression]`, C++ `__FILE__`, `__func__` and `std::source_location`, and their equivalents.
A refactoring that moves or rewrites code can change those values.

Every refactoring except [Rename](refactorings/rename.md), which changes names by design (see [limitations.md](limitations.md)), takes the option `allowCallerInfoChanges` (optional, default `false`).
Without it, the tool refuses when such a value would change, and the refusal suggests the option.
With it, the tool proceeds and reports a warning at each affected call.

Line numbers are not covered: see [limitations.md](limitations.md#line-numbers-change).

## Dynamic access by name

Code can use a declaration by spelling its name at run time, such as Python's `getattr` and `eval` (see [H-6](behavior-change-hazards.md#h-6-names-in-strings)).
A refactoring refuses when the tool detects such code that may use an affected name.
Only [Rename](refactorings/rename.md) has the option `allowDynamicAccess` (optional, default `false`), and finer ones: with them it proceeds and reports a warning at each such use.

## Conditional code around a statement

A refactoring that changes how statements are nested or where they are must also be right where `#if` (C#) or the preprocessor (C++) compiles other code around them.
Refusing a directive inside the code to change is not enough:

- An `else` that follows an `if` only in another configuration can belong to another `if` after a change of the nesting, or run in other cases.
- Braces that only some configurations have change which statements are in the scope of a variable.
- A loop, an `if` without braces or a `try` around a statement in another configuration decides how often a statement that is moved out of it runs, or what runs after it.
- A call around a statement in another configuration, such as one that takes it in a lambda, can receive its text as [caller information](#caller-information).

So refuse unless, in every configuration that the directives around the statement allow, each statement that the refactoring changes, moves or gives another place is left out, or is the same statement: it begins and ends at the same places, and has the same constructs around it.
A statement that the refactoring needs to be the last of its block is the last one there too.
Conditional code that makes no such difference, such as a statement for debugging before the `if`, is no reason to refuse.

An implementation can parse the file once for each combination of the symbols that these directives test, compare what is at and around the statement, and leave out combinations that do not parse.
Languages without a preprocessor have nothing to check.

## Evaluation order

Refactorings that move expressions, or change how a value reaches a function, keep the order and the number of times every expression is evaluated.
Some refactorings can only do that when the expressions involved are independent.

Two expressions are **independent** when evaluating them in either order gives the same behavior: at most one of them has an observable effect (a write that the other or later code can see, I/O, throwing, or never returning), and neither reads anything the other writes.
Reading a local variable or parameter that neither expression writes, and a literal, are always independent of anything.
When the tool cannot prove two expressions independent, it treats them as dependent.

Where a language leaves an order unspecified (for example C++ function arguments, or Go operands that are not calls), the original program may already run in any of the allowed orders.
Real programs still depend, by accident, on the order that their current compiler chooses.
So that the language allows both orders is not a reason why a change is safe: a refactoring may not change the written order of such expressions, or narrow or widen the set of allowed orders, unless the expressions whose relative order could change are independent.

[Reorder Parameters](refactorings/reorder-parameters.md) takes the option `allowEvaluationOrderChanges` (optional, default `false`), which lets the order of arguments change, with a warning at each affected call.

## Standalone

Each tool runs without anything else installed and without depending on the runtime or SDK of the repo being refactored.
It may call the repo's own build tool to learn about the code.

## Whole-workspace

Refactorings operate on a workspace, not a single file.
Cross-file correctness (renames across files, partial classes, imports, headers) is required, not optional.

## Trivia

Whitespace and comments are preserved exactly outside the edited region and as faithfully as possible inside it.
A refactoring never refuses because a comment or documentation (a doc comment or a docstring) would be lost: it succeeds, drops it, and reports the warning `comment-lost`.
Any other case where trivia cannot be preserved is reported as a warning on the result, and documented as a limitation.

## Language versions

Each tool targets the **latest** stable version of its language first, and then supports older versions as far back as is practical, including those past their end of life.

A project that is stuck on an old version needs tests before it can upgrade safely, and often needs refactoring before it can have tests.
That is when a refactoring that can be trusted without tests matters most.

- An older version gets the same guarantees as the latest one.
  Where its own compiler or parser gives less information, or wrong information, the tool works out what it needs or refuses.
- CI tests every supported version.
- Each language repo's README names the oldest supported version; see [limitations.md](limitations.md) for how far this is.
