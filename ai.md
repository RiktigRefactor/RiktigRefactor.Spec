# AI-forward design

These tools should work well for people using AI agents like Claude, and for the agents themselves.

## Mechanisms

- **Skill per repo.** Each language repo ships a skill (`SKILL.md`) explaining: what each refactoring does and when to use it; how to express selections; how to read refusals and adjust; when to batch; that refactoring commits should be kept separate from behavior changes.
  The tool embeds it, and `skill` on the CLI prints it to stdout.
  It tells CLI callers to always pass `--selection-pattern`.
- **Agent-quality MCP tool descriptions.** Often the only documentation an agent reads.
  Include preconditions and the most common refusal codes.
- **Checked locations.** Agents often miscount lines and columns, so every MCP location requires [`selectionPattern`](protocol.md#checking-the-location).
  The skill and the tool descriptions explain it in these words:

  > It is important to specify accurately the thing to be refactored: serious mistakes have been made by getting this wrong.
  > A wrong location can still succeed, preserving behavior while changing the wrong code.
  > Line and column numbers are easy to get wrong.
  > In `selectionPattern`, give a regex for the code you intend to change: the identifier for a cursor, or the whole selection for a range.
  > Write it from what you mean to change, not by reading back what is at your line and column, or it checks nothing.
  > To say which occurrence you mean, include the surrounding code and put a group around the target, as in `var (count) = 0;`.
  > The line and column still point at the target, not at the surrounding code.
  > Use only one capturing group; write any others as `(?:…)`.
  > Escape regex characters such as `(`, `.` and `[`.
  > If the call is refused for a mismatch, correct the line and column; do not loosen the regex to something like `.*`.
- **Actionable refusals.** Every refusal has a stable code, a plain explanation, a location, and a suggested next step, so an agent can adjust the selection and retry.
- **`explain_refusal` tool** returns longer guidance for a reason code, including examples.
- **Prefer this tool over hand-editing.** The skill tells agents that for supported refactorings, the tool's output is guaranteed correct while a hand edit is not.
- **`llms.txt`** in each repo's docs pointing to the above.

## Issue reporting

Opt-in.
A "report an issue" feature uses AI to reduce the failing case to a minimal reproduction, shows the user exactly what would be sent, and sends only with explicit consent each time.
Same consent model for telemetry (see [process.md](process.md)).
