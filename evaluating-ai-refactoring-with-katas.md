# How to evaluate AI refactoring with katas

Give an AI agent a refactoring kata and let it change code only through RiktigRefactor.
This shows how well the agent refactors, and what the tool gets wrong or lacks.

## What to compare

Change one thing at a time.

| Question | Vary | Keep the same |
| --- | --- | --- |
| Which model refactors best? | Model | Kata, tool version, brief |
| Is the tool improving? | Tool version | Kata, model, brief |
| Does the tool help at all? | With Riktig, or free editing | Kata, model |
| Which language is behind? | Language | Kata, model, brief |

- Use at least three runs before claiming one setup beats another.
- In a comparison, include a run by hand (same kata, model and tests, free editing) to show what the tool costs and protects.

## Prepare

1. Pick a kata that is only about refactoring, with good tests and no new feature, such as Emily Bache's [Tennis kata](https://github.com/emilybache/Tennis-Refactoring-Kata) (many languages).
1. Write down the commits of the kata and the tool.
1. Give each run its own folder and copy of the tool; an agent must not see another run's code or report.

Models have probably seen well-known katas, so now and then check the results on an unfamiliar codebase.

## Brief to give the agent

For runs with Riktig.
Fill in the parts in capitals.

```text
Work through KATA (REPO at COMMIT, folder LANGUAGE), changing production code
only with TOOL (at COMMIT). The goal is to learn what the tool can and can't do.
An honest account of where you got stuck is worth more than pretty code.

Rules
- Every change to production code is made by a TOOL command. No hand edits,
  scripts or formatters. Don't change the tests.
- Learn the tool from its README, docs and help, not from its source code.
- Experimental and --allow options are fine. Log each use and why.
- Run the tests once before starting, then only at the end. If they fail at the
  end, that is a bug in the tool: repair nothing, find the step with git bisect,
  and report it with a minimal reproduction.
- Commit each step locally with the tool's own commit message. Push nothing.
- When stuck, log what you wanted, what you tried and the exact refusal, then go
  another way. Stop when no further step makes the code more readable.
- Don't read other runs in OTHER FOLDERS.

Write a report with: before and after code; each command and its result; every
refusal, judged right, over-cautious or unclear; hand edits you wished for and
the refactoring that is missing; bugs with minimal reproductions; and trouble
with docs or messages. Mark what the tool's issues and TODO.md already list.
```

## Measure

- Tests pass at the end: did the tool keep its promise? A failure is the top finding.
- Hand edits: must be zero in a Riktig run, or the run doesn't count.
- Behavior the tests don't see.
- Commands applied and refused; refusals judged over-cautious (where the tool can safely accept more).
- Steps kept and undone (planning), tokens and time (cost), readability of the final code.

Check claims yourself: rerun the tests, and look through the commits for changes no command made.

## Look for behavior that the tests don't see

Run every version, the hand one too, against the original on inputs no test covers, and compare:

- states set directly, even unreachable ones (negative points in Tennis);
- odd arguments (unknown player name, `None`, two players with one name).

Also compare public names (classes, functions, methods, attributes, parameters) with the original: a removed or renamed one can break an untested caller.

## Judge readability blind

1. Give the final versions, and the original, neutral names (A, B).
1. Ask a model that did none of the runs to rank them with reasons, without saying which model or tool made which.
1. Swap the order and ask again; if the ranking changes, call it a tie.
1. Read the code yourself before accepting the verdict.

## Turn findings into work

Reproduce each finding, then record it in the language repo's `TODO.md`, or the Spec's if it concerns several languages.
In this order:

1. Behavior changed: fix now, and add the reproduction as a test case.
1. Safe code refused, or ugly output.
1. A missing refactoring that several runs wished for.
1. Documentation and messages that misled the agent.

## When to repeat

- A new model.
- A release that adds or changes refactorings.
- After fixing what an earlier run found (same kata and model).

## Example: Tennis in Python

Riktig kept behavior where hand edits didn't; hand edits were faster and much more readable.
Versions 1 to 3 of the kata at `a8ecc94`, one run per setup, 2026-12-25; riktig-py "before" is `c478e2b`, "after" `4d6486b9`.
All 231 tests passed for every version.

| Run | Time | Commands applied / refused | Different results in 117 negative-point states | Blind readability score |
| --- | --- | --- | --- | --- |
| By hand, Fable | 66 s | - | 72 | 8.5 |
| By hand, Sonnet | 48 s | - | 69 | 7.5 |
| Riktig after, Sonnet | 7 min | 99 / 30 | 0 | 4.5 |
| Riktig after, Fable | 8 min | 80 / 28 | 0 | 4 |
| Riktig before, Sonnet | 6 min | 75 / 41 | 0 | 3.5 |
| Riktig before, Fable | 9 min | 70 / 31 | 0 | 3 |
| Original | - | - | - | 1.5 to 2 |

- The negative-point states were set directly.
- Every Riktig run and Fable by hand renamed public names (Riktig with a warning, and with an option where it could not prove safety); Sonnet by hand removed none.
- Two Opus judges, blind and in different orders, gave the same ranking.
