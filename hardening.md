# Hardening

How a refactoring is hardened until it earns its ✅ in a language.
Until then it is [experimental](correctness-and-refusal-principles.md#experimental-refactorings) there.
Each language earns its own ✅, by the steps below.
"The author" is the model that wrote the refactoring in that language.

## Before building: 10 real places

Before anyone builds a new refactoring, or a large extension of one, the author does its job by hand in 10 places of real code.

1. Take the 10 places from real projects, large and messy ones too, and choose them at random and not because they look easy.
1. Make each change by hand, and write down every decision it took: what had to be found out, and where the answer was.
1. Say which of these decisions the tool will make and which it leaves to the user, and in how many of the 10 the tool would then have done the job.

If the tool would leave the hard part to the user, design that part first, or don't build the refactoring.

- Recorded in: the pull request that adds the refactoring, and the reason for its scope on the refactoring's [page](refactorings/README.md).

## Steps

### 1. Write the safety argument

The author writes down what changes, why that preserves behavior, and what the argument assumes.

- Recorded in: the *Safety argument* of the refactoring's [page](refactorings/README.md).
- Passed when: the page has [a safety argument with its assumptions](correctness-and-refusal-principles.md#safety-arguments).

### 2. Make the preconditions allow-lists

The author makes the tool refuse everything that the refactoring has no argument for.

- Recorded in: the code, with a reason and a test for each construct that is accepted.
- Passed when: every precondition is an [allow-list](correctness-and-refusal-principles.md#allow-lists).

### 3. Answer the hazards

The author answers every entry of the [hazard catalogue](behavior-change-hazards.md#how-to-use-it) for the refactoring.

- Recorded in: the language repo's `docs/hazards.md`, or a page that it links.
- Passed when: every hazard has one of the answers that the catalogue allows, with the check and the test case that it asks for.

### 4. Make the tests able to fail

The author writes test cases, guided by a [review of the language specification](testing-releases-and-telemetry.md#language-specification-review).
CI runs them, and checks that each edge case fails under a naive implementation.

- Recorded in: the language repo's test cases, in the [test format](test-case-format.md).
- Passed when: CI is green, and each test [asserts on the code being refactored](test-case-format.md#assertions), so that it fails if the refactoring changes that code's behavior.

### 5. Adversarial pass

The attacker, a different model than the author and the strongest one available, tries to break the refactoring: it writes small programs, applies the refactoring, and compares the output before and after.
It gets the spec page, the hazard catalogue and the built tool, and not the tests or the author's reasoning.
How to run a pass, with the attacker's brief: [Python](https://github.com/RiktigRefactor/RiktigRefactor.Python/blob/main/docs/adversarial-pass.md), [C#](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/blob/main/docs/adversarial-pass.md).

After each pass:

1. Every behavior change becomes a test case, and is refused or done differently.
1. It is traced to the assumption of the design that let it happen, and fixed for the whole class in the shared check of the effect, not as a special case for the reported shape.
   Python's [effects](https://github.com/RiktigRefactor/RiktigRefactor.Python/blob/3110ebef592457a13cf322e36275bdd58c142856/docs/effects.md) is an example.
1. Its hazard is [re-checked for every refactoring](behavior-change-hazards.md#how-to-use-it).
1. It is tried in every other language that has the refactoring, starting with those that have the ✅; what breaks there is fixed or put in that repo's to-do list.
1. Its cause gets a [process change](#safeguarding-after-each-surprise).
1. All attacks, also those that found nothing, go into the language's corpus, which runs every night.
1. The result, including what held, is recorded.
1. The pass is repeated until one is clean.

- Recorded in: *Adversarial passes* in the language repo's `docs/hazards.md`, and in C# also the [corpus](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/blob/main/docs/corpus.md).
- Passed when: one pass is clean.
  A pass is clean when it finds no behavior change, or only limitations that are already [documented](limitations.md).

### 6. Award the ✅

An agent shows the owner that every step is done, and the owner awards the ✅.
Then the agent goes through the rest of the [checklist](#checklist-for-the-award).

Fuzzing is not a condition for the ✅, but a release has a [fuzzing threshold](testing-releases-and-telemetry.md#releases) for every refactoring that is not experimental.

## Checklist for the award

- [ ] Steps 1 to 5 have passed for this refactoring in this language.
- [ ] The clean pass is recorded in the language repo's `docs/hazards.md`, including what held.
- [ ] The owner has awarded the ✅.
- [ ] The tool no longer requires `--experimental` for it, in any interface, and the help, `doctor`, the MCP descriptions and the docs no longer say that it does.
- [ ] Together with that change, not before it, the mark becomes ✅ in the language repo's README and in the [org profile](https://github.com/RiktigRefactor/.github/blob/main/profile/README.md).
- [ ] The to-do lists no longer have this work.

## Safeguarding after each surprise

A surprise is a behavior change that a hardening pass or a user finds, or a nightly/weekly build failure that a check quick build_and_test could have shown, or a claim in the docs that turns out to be wrong.
While fixing it removes one bug, this step removes what let it through or made it easy to create in the first place.
Take about 10 minutes, right after the fix:

1. Ask what let it happen, and what let it go unnoticed.
1. Choose one change that makes the whole kind less likely, and that fits in the time: a check, a generator, a rule in a brief, or a step here.
1. Make it, or put it in the to-do list with who does it if it takes longer.
1. Say in the commit which surprise it is for.

Do this for each surprise. If a similar surprise arises in the future, repeat the process.

## When a behavior change turns up later

A ✅ refactoring that turns out to change behavior keeps its ✅ if the bug is fixed right away and a new adversarial pass is clean.
Otherwise it loses the ✅ until both are done.

The fix follows the list in [step 5](#5-adversarial-pass): a test case, the hazard re-checked for every refactoring, the other languages tried, a [process change](#safeguarding-after-each-surprise), and a record of the pass.
