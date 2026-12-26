# How to evaluate AI refactoring with katas

Give an AI agent a refactoring kata and let it change the code only through RiktigRefactor.
The result shows two things: how well the agent refactors, and what the tool gets wrong or lacks.

## What to compare

Change one thing at a time and keep the rest fixed.

| Question | Vary | Keep the same |
| --- | --- | --- |
| Which model refactors best? | Model | Kata, tool version, brief |
| Is the tool improving? | Tool version | Kata, model, brief |
| Does the tool help at all? | With Riktig, or free editing | Kata, model |
| Which language is behind? | Language | Kata, model, brief |

One run per setup is an anecdote.
Use at least three before claiming that one setup beats another.

Include a run by hand, without Riktig, in a comparison.
It shows what the tool costs and what it protects.
Give it the same kata, model and tests, and let it edit freely.

## Prepare

1. **Pick a kata that is only about refactoring.**
   It needs good tests and no new feature.
   Emily Bache's [Tennis kata](https://github.com/emilybache/Tennis-Refactoring-Kata) fits, and it comes in many languages.
1. **Pin the versions.**
   Write down the commit of the kata and of the tool.
1. **Give each run its own folder** and its own copy of the tool.
1. **Keep runs independent.**
   An agent must not see another run's code or report.

Models have probably seen well-known katas in training.
Add an unfamiliar codebase now and then to check that the results carry over.

## Rules for the agent

These rules are for runs with Riktig.

- Every change to production code is a Riktig command.
  No hand edits, scripts or formatters, and no changes to tests.
- Learn the tool as a user would: from its documentation and help, not its source.
- Commit each step with the tool's own commit message.
- When the tool refuses, log what was wanted and the exact refusal, then try another way.
- Run the tests once before starting and once at the end.
  Not in between.

If the tests fail at the end, that is a bug in Riktig, not a mistake by the agent.
Leave the code as it is and use `git bisect` to find the step that broke it.

## Brief to give the agent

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

| Measure | What it tells you |
| --- | --- |
| Tests pass at the end | Whether the tool kept its promise. Any failure is the top finding |
| Hand edits | Must be zero in a run with Riktig, or the run doesn't count |
| Behavior that the tests don't see | Whether behavior was kept where no test looks |
| Commands applied and refused | How much the tool gets in the way |
| Refusals judged over-cautious | Where the tool can safely accept more |
| Steps kept and undone | How well the agent plans |
| Tokens and time | Cost |
| Readability of the final code | Whether the work was worth doing |

Check the claims yourself: rerun the tests, and look through the commits for changes that no command made.
Passing tests don't prove that behavior was kept, only that the tests saw no difference.

## Look for behavior that the tests don't see

Run every version, including the one by hand, against the original on inputs that no test covers, and compare the results:

- states that you set directly, even ones that normal use can't reach, such as negative points in Tennis
- odd arguments, such as an unknown player name, `None`, or two players with the same name

Also compare the public names of each version with the original: classes, functions, methods, attributes and parameters.
A removed or renamed one can break a caller that the tests don't have.

## Judge readability blind

1. Give the final versions neutral names, such as A and B, and include the original.
1. Ask a model that did none of the runs to rank them and give reasons.
   Don't say which model or tool made which.
1. Swap the order and ask again.
   If the ranking changes, call it a tie.
1. Read the code yourself before accepting the verdict.

## Turn findings into work

Take them in this order:

1. Behavior changed: fix now, and add the reproduction as a test case.
1. Safe code refused, or output that is ugly.
1. A missing refactoring that several runs wished for.
1. Documentation and messages that misled the agent.

Reproduce each finding before recording it.
It then goes into the `TODO.md` of the language's repo, or of the Spec repo if it concerns several languages.

## When to repeat

- When a new model comes out.
- After a release that adds or changes refactorings.
- After fixing what an earlier run found, with the same kata and model.

## Example: Tennis in Python

Riktig kept behavior where hand edits didn't, and hand edits were faster and much more readable.
Versions 1 to 3 of the kata at `a8ecc94`, one run for each setup, on 2026-12-25.
"Before" is riktig-py at `c478e2b`, and "after" is riktig-py at `4d6486b9`.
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

- The negative-point states were set directly, since playing can't reach them.
- Every Riktig run and Fable by hand renamed public names, which Riktig did with a warning, and with an option where it could not prove the rename safe.
  Sonnet by hand removed none.
- Two Opus judges ranked the code blind, in different orders, and gave the same ranking.

Riktig also improved during the day.
This is a small, well-tested kata that models have likely seen, and each setup ran once.
Next: an unfamiliar codebase with few tests.
