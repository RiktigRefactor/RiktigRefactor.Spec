Don't bother touching line endings and BOMs.

# The four core rules

- Think before coding. State assumptions, surface tradeoffs, push back when warranted.
- Simplicity first. Minimum code that solves the problem. Nothing speculative.
- Surgical changes. Touch only what you must. Clean up only your own mess.
- Goal-driven execution. Define success criteria. Loop until verified.

## Committing

If the change has more than one thing going on, split it into multiple commits, each with a clear purpose.
Especially separate refactoring from behavior changes.
See [CONTRIBUTING.md](CONTRIBUTING.md) for the commit notation convention.

Push a working branch as progress is made, after each commit or small group of commits that passes its tests; don't wait until the whole task is done.

## After every task

At the end of every task, report which skills were used.
  
Never use Claude Code's persistent memory system for this project.
Durable guidance (conventions, process corrections, preferences) belongs in-repo instead — this file or a skill — so it's visible in version control and to every contributor.

## Decisions

When you need input on a decision:

- First, pick the option you think is best and propose it. Start that message with `⭐ O1:`
- Also list the alternatives you rejected, each with a brief reason why. Start each with `❌ On:`

If you need to ask me more than one question at the same time, be sure to use unique values for all the proposals.

Then have a discussion with me.
This formatting applies every time you present a decision, even a quick one.

## To-do list

[TODO.md](TODO.md) holds the only cross-repo to-do list.
It is the source of truth for open decisions and remaining work, across all repos.
Update it as items are decided or done, and delete what is done.
Each repo's own `TODO.md` holds that repo's remaining work.
Don't use the claude.ai project's to-do doc.

