# AI-forward design

These tools should work well for people using AI agents like Claude, and for the agents themselves.

## Mechanisms

- **Skill per repo.** Each language repo ships a skill (`SKILL.md`) explaining: what each refactoring does and when to use it; how to express selections; how to read refusals and adjust; when to batch; that refactoring commits should be kept separate from behavior changes.
  For when to use what, it has the table [By goal](refactorings/when-and-why.md#by-goal), cut to what the tool supports, and a link to the page.
  The tool embeds it, and `skill` on the CLI prints it to stdout.
  It tells CLI callers to always pass `--selection-pattern`.
- **Agent-quality MCP tool descriptions.** Often the only documentation an agent reads.
  Each says what the refactoring does, when to use it, what the location must cover, the main preconditions, and the most common refusal codes.
- **MCP server instructions.** An agent that uses the [MCP server](library-cli-mcp-and-editor-interfaces.md#mcp) may never see the skill.
  So the server's `instructions` say, in short, what the skill says about when to refactor with the tool, locations, refusals, and separate commits.
- **Checked locations.** Agents often miscount lines and columns, so every MCP location requires [`selectionPattern`](request-and-result-protocol.md#checking-the-location), and may leave out the line and column (see [Locating by pattern](request-and-result-protocol.md#locating-by-pattern)).
  The skill, and the description of every `selectionPattern` property in the MCP schemas, explain it in these words:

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
- **Actionable refusals.** Every refusal has a stable code, a plain explanation, a location, and a suggested next step, so an agent can adjust the selection and retry.
- **`explain_refusal`**, an MCP tool and a CLI command, returns longer guidance for a reason code (see [Explaining a refusal](library-cli-mcp-and-editor-interfaces.md#explaining-a-refusal)).
- **Prefer this tool over hand-editing.** The skill tells agents that for supported refactorings, the tool's output is guaranteed correct while a hand edit is not.
- **`llms.txt`** in each repo points to the above (see [llms.txt](#llmstxt)).

## llms.txt

Each language repo has an `llms.txt` in its root, in the [llms.txt format](https://llmstxt.org/), for an agent that finds the repo before it has the tool.
It holds:

1. The tool's name as the heading, and one sentence, in a block quote, on what the tool does and that it refuses when it cannot prove a change safe.
1. How to install it, how to run `skill`, and how to start the MCP server.
1. A section `Docs`, a list of links with a few words on each: the `SKILL.md`, the command line, the refactorings with their status, the refusal codes, the limitations, and the Spec's guidance on [when and why to refactor](refactorings/when-and-why.md).

Links are absolute, and to the raw text of the files.
It repeats nothing else from the pages that it links to, so it seldom needs a change.

## Installing the skill

`skill` helps only an agent that knows to run it.
`install` lets the user have their agent install a skill, so the agent finds the tool when it needs to refactor code in that language.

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

- The installed skill is a stub that points at `skill`, so it always matches the installed version of the tool and never needs reinstalling after an update.
- The `name` and `description` come from the front matter of the tool's `SKILL.md`, so the stub triggers on the same words as the full skill.
- The tool doesn't install anything itself, because each agent keeps its skills in a different place and format.
  Running it twice changes nothing.

## Issue reporting

Opt-in.
The tool never sends a report itself: `report-issue` prints a draft issue (see [library-cli-mcp-and-editor-interfaces.md](library-cli-mcp-and-editor-interfaces.md#reporting-an-issue)).
The skill tells agents when to report (output that changes behavior or doesn't compile, a crash, a refusal that looks wrong or whose next step didn't help) and how: reduce the failing case to a minimal standalone reproduction without the user's own code, fill in the draft, show the user exactly what would be sent, and file it only with their explicit consent each time.
Same consent model for telemetry (see [testing-releases-and-telemetry.md](testing-releases-and-telemetry.md)).
