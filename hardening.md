# Hardening

How a refactoring earns its ✅ in a language; until then it is [experimental](correctness-and-refusal-principles.md#experimental-refactorings) there.
Each language earns its own.
"The author" is the model that wrote the refactoring in that language.

## Before building: 10 real places

Before building a new refactoring, or a large extension of one, the author does its job by hand in 10 places of real code.

1. Take them from real projects, large and messy ones too, at random and not because they look easy.
1. Make each change by hand, and write down every decision: what had to be found out, and where the answer was.
1. Say which decisions the tool will make and which it leaves to the user, and in how many of the 10 the tool would then have done the job.

If the tool would leave the hard part to the user, design that part first, or don't build it.

- Recorded in: the pull request that adds the refactoring, and the reason for its scope on its [page](refactorings/README.md).

## Steps

### 1. Write the safety argument

The author writes down what changes, why that preserves behavior, and what it assumes.

- Recorded in: the *Safety argument* of the refactoring's [page](refactorings/README.md).
- Passed when: the page has [a safety argument with its assumptions](correctness-and-refusal-principles.md#safety-arguments).

### 2. Make the preconditions allow-lists

The tool refuses everything the refactoring has no argument for.

- Recorded in: the code, with a reason and a test for each accepted construct.
- Passed when: every precondition is an [allow-list](correctness-and-refusal-principles.md#allow-lists).

### 3. Answer the hazards

The author answers every entry of the [hazard catalogue](behavior-change-hazards.md#how-to-use-it) for the refactoring.

- Recorded in: the language repo's `docs/hazards.md`, or a page it links.
- Passed when: every hazard has an answer the catalogue allows, with the check and test case it asks for.

### 4. Make the tests able to fail

The author writes test cases, guided by a [specification review](testing-releases-and-telemetry.md#language-specification-review).

- Recorded in: the language repo's test cases, in the [test format](test-case-format.md).
- Passed when: CI is green, including that each edge case fails under a naive implementation, and each test [asserts on the code being refactored](test-case-format.md#assertions).

### 5. Adversarial pass

The attacker, a different model than the author and the strongest available, tries to break the refactoring: small programs, output compared before and after.
It gets the spec page, the hazard catalogue and the built tool, not the tests or the author's reasoning.
How to run a pass, with the attacker's brief: [Python](https://github.com/RiktigRefactor/RiktigRefactor.Python/blob/main/docs/adversarial-pass.md), [C#](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/blob/main/docs/adversarial-pass.md).

After each pass:

1. Every behavior change becomes a test case, and is refused or done differently.
1. Trace it to the design assumption that let it happen, and fix the whole class in the shared check of the effect, not the reported shape only (as in Python's [effects](https://github.com/RiktigRefactor/RiktigRefactor.Python/blob/08f3667e189abf194a54ae24cf0fba2e8364e863/docs/effects.md)).
1. [Re-check its hazard for every refactoring](behavior-change-hazards.md#how-to-use-it).
1. Try it in every other language with the refactoring, ✅ ones first; fix what breaks or put it in that repo's to-do list.
1. Make a [process change](#safeguarding-after-each-surprise) for its cause.
1. Add all attacks, unsuccessful ones too, to the language's corpus, which runs nightly.
1. Record the result, including what held.
1. Repeat until a pass is clean.

- Recorded in: *Adversarial passes* in the language repo's `docs/hazards.md`, and in C# also the [corpus](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/blob/main/docs/corpus.md).
- Passed when: one pass is clean: no behavior change, or only [documented limitations](limitations.md).

### 6. Award the ✅

An agent shows the owner that every step is done, the owner awards the ✅, and the agent finishes the [checklist](#checklist-for-the-award).

Fuzzing is not a condition for the ✅, but [releases](testing-releases-and-telemetry.md#releases) have a fuzzing threshold for every non-experimental refactoring.

## Checklist for the award

- [ ] Steps 1 to 5 have passed for this refactoring in this language.
- [ ] The clean pass is recorded in the language repo's `docs/hazards.md`, including what held.
- [ ] The owner has awarded the ✅.
- [ ] No interface requires `--experimental` for it, and help, `doctor`, MCP descriptions and docs no longer say so.
- [ ] With that change, not before, the mark becomes ✅ in the language repo's README and the [org profile](https://github.com/RiktigRefactor/.github/blob/main/profile/README.md).
- [ ] The to-do lists no longer have this work.

## Safeguarding after each surprise

A surprise is a behavior change found by a hardening pass or user, a nightly/weekly build failure that a check quick build_and_test could have shown, or a wrong claim in the docs.
Right after the fix, take about 10 minutes, for each surprise, also a repeat of a similar one:

1. Ask what let it happen, and what let it go unnoticed.
1. Choose one change that makes the whole kind less likely and fits the time: a check, a generator, a rule in a brief, or a step here.
1. Make it, or if it takes longer, put it in the to-do list with who does it.
1. Say in the commit which surprise it is for.

## When a behavior change turns up later

A ✅ refactoring that changes behavior keeps its ✅ if the bug is fixed right away and a new adversarial pass is clean; otherwise it loses the ✅ until both are done.
The fix follows the list in [step 5](#5-adversarial-pass).
