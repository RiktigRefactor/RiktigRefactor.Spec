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
| Hand edits | Must be zero, or the run doesn't count |
| Commands applied and refused | How much the tool gets in the way |
| Refusals judged over-cautious | Where the tool can safely accept more |
| Steps kept and undone | How well the agent plans |
| Tokens and time | Cost |
| Readability of the final code | Whether the work was worth doing |

Check the claims yourself: rerun the tests, and look through the commits for changes that no command made.
Passing tests don't prove that behavior was kept, only that the tests saw no difference.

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

Riktig kept its promise in both runs, and Fable's code read slightly better than Sonnet's.
Each model did versions 1 to 3 of the kata once, at `a8ecc94`, with riktig-py at `c478e2b`.

| Measure | Sonnet | Fable |
| --- | --- | --- |
| Tests at the end | All 231 pass | All 231 pass |
| Hand edits | None reported | None reported |
| Commands | 116 | 109 |
| Applied | 75 | 70 |
| Refused | 41 | 31 |
| Previews | Not counted | 8 |
| Commits kept | 57 | 61 |
| Time | About 6 minutes | About 9 minutes |
| Tokens | About 187,000 | About 176,000 |
| Blind rank for readability | 2nd | 1st, narrowly |

Two Opus judges ranked the code blind, in different orders, and agreed.
Both put the original last with high confidence.
Both put Fable ahead of Sonnet, with low or low-to-medium confidence: version 1 was a tie, and versions 2 and 3 were narrow.

Findings from both runs:

- Inline Variable leaves needless parentheses, as in `POINT_NAMES[(self.player1_points)]`.
- Extract Method returns variables that nothing reads, and no refactoring removes them.
- Methods could not be renamed.
  That has since been added.
- The repeated `if` blocks in version 2 stayed in both results.

Findings from one run:

- Convert to Instance Method wrongly refuses a call with a parenthesized argument (Sonnet).
- Inline Function refuses code that Extract Method just wrote (Fable).
- A compound condition can't be given a name (Fable).

Treat the ranking as a hint, since each model ran only once.
Sonnet's run also began before the rule about running tests only at the end, so it ran them after its early steps.
