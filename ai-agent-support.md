# AI-forward design

These tools should work well for AI agents and the people using them.

## Mechanisms

- **Skill per repo.** Each language repo ships a `SKILL.md`: what each refactoring does and when to use it, how to express selections, how to read refusals and adjust, and to commit refactorings separately from behavior changes.
  For when to use what, it has the table [By goal](refactorings/when-and-why.md#by-goal), cut to what the tool supports, and a link to the page.
  The tool embeds it; `skill` prints it to stdout.
  It tells CLI callers to always pass `--selection-pattern`.
- **MCP tool descriptions**, often the only documentation an agent reads: what the refactoring does, when to use it, what the location must cover, main preconditions, and most common refusal codes.
- **MCP server instructions.** An [MCP](library-cli-mcp-and-editor-interfaces.md#mcp) user may never see the skill, so `instructions` briefly say what it says about when to refactor with the tool, locations, refusals, and separate commits.
- **Checked locations.** Every MCP location requires [`selectionPattern`](request-and-result-protocol.md#checking-the-location), and may [leave out line and column](request-and-result-protocol.md#locating-by-pattern).
  The skill, and every `selectionPattern` property description in the MCP schemas, explain it in these words:

  > It is important to specify accurately the thing to be refactored: serious mistakes have been made by getting this wrong.
  > A wrong location can still succeed, preserving behavior while changing the wrong code.
  > Line and column numbers are easy to get wrong.
  > In `selectionPattern`, give a regex for the code you intend to change: the whole identifier or keyword for a cursor, or the whole selection for a range.
  > Write it from what you mean to change, not by reading back what is at your line and column, or it checks nothing.
  > To say which occurrence you mean, include the surrounding code and put a group around the target, as in `var (count) = 0;`.
  > Prefer to leave out the line and column: with a group around the target, the tool finds it, and refuses unless the regex matches exactly one place in the file.
  > If you do give the line and column, they point at the target, not at the surrounding code.
  > Use only one capturing group; write any others as `(?:...)`.
  > Escape regex characters such as `(`, `.` and `[`.
  > If the call is refused for a mismatch, correct the line and column or leave them out; do not loosen the regex to something like `.*`.
- **Actionable refusals:** a stable code, plain explanation, location and suggested next step.
- **`explain_refusal`** (MCP tool and CLI command) gives [longer guidance](library-cli-mcp-and-editor-interfaces.md#explaining-a-refusal) for a code.
- **Prefer this tool over hand-editing:** the skill says that for supported refactorings the tool's output is guaranteed correct, while a hand edit is not.
- **[`llms.txt`](#llmstxt)** in each repo.

## llms.txt

Each language repo has a root `llms.txt` ([format](https://llmstxt.org/)), for an agent that finds the repo before it has the tool.
It holds:

1. The tool's name as heading, and one block-quoted sentence on what it does and that it refuses when it can't prove a change safe.
1. How to install it, run `skill`, and start the MCP server.
1. A section `Docs`: links, with a few words each, to `SKILL.md`, the command line, the refactorings with status, refusal codes, limitations, and the Spec's [when and why to refactor](refactorings/when-and-why.md).

Links are absolute, to raw text.
It repeats nothing else from the linked pages.

## Installing the skill

`install` lets the user have their agent install a skill, so the agent finds the tool when it needs to refactor that language.

`riktig-cs install` takes no arguments, writes nothing, and prints:

```markdown
# Install the riktig-cs skill

1. Ask the user: install it for this directory only, or globally?
1. Install a skill named `riktig-cs`, the way you (the AI agent) do it.
   Use everything below the line as its contents.

---

---
name: riktig-cs
description: Use when renaming, extracting, inlining, or moving C# code. riktig-cs makes behavior-preserving refactorings, or refuses.
---

Run `riktig-cs skill` and follow what it prints.
```

- The installed stub points at `skill`, so it matches the installed tool version and never needs reinstalling.
- `name` and `description` come from the front matter of the tool's `SKILL.md`, so it triggers on the same words.
- The tool installs nothing itself, since each agent keeps skills differently; running `install` twice changes nothing.

## Issue reporting

Opt-in: [`report-issue`](library-cli-mcp-and-editor-interfaces.md#reporting-an-issue) only prints a draft.
The skill tells agents:

- When: output that changes behavior or doesn't compile, a crash, or a refusal that looks wrong or whose next step didn't help.
- How: reduce to a minimal standalone reproduction without the user's code, fill in the draft, show the user exactly what would be sent, and file only with their explicit consent each time.

[Telemetry](testing-releases-and-telemetry.md#telemetry) has the same consent model.
