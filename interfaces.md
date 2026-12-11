# Interfaces

The **library** is the implementation.
The CLI, MCP server, and language server are thin wrappers that behave identically.
The test suite runs through the library; a small set of integration tests covers each wrapper.

## Naming

Pattern: `RiktigRefactor.{Language}`, matching the repo names, adapted to each ecosystem's conventions.

| Language | Library | Tool (CLI + MCP) |
| --- | --- | --- |
| C# | NuGet `RiktigRefactor` | dotnet tool `RiktigRefactor.CSharp.Tool`, command `riktig-cs` |
| Python | PyPI `riktigrefactor`, import `riktigrefactor` | same package, command `riktig-py` |
| C++ | `riktigrefactor` (vcpkg, Conan) | binary `riktig-cpp` (Homebrew, release binaries) |
| Java | [TBD] | riktig-java |

Reserve the `RiktigRefactor.*` prefix on NuGet.

One tool per language provides both the CLI and the MCP server (`riktig-cs mcp`), so one install gives both.

## CLI

```
riktig-cs rename --workspace App.sln --file src/Foo.cs --at 12:5 --selection-pattern Totl --new-name count
riktig-cs extract-iife --workspace App.sln --file src/Foo.cs --range 12:5-14:20 --selection-pattern 'var total.*return total;'
riktig-cs batch --workspace App.sln actions.jsonl [--best-effort]
riktig-cs mcp
riktig-cs skill
riktig-cs install
```

- Default is preview: prints a unified diff.
  `--apply` writes files.
- `--json` emits the protocol result.
- Selection via `--at` / `--range` or markers in the file.
- `--experimental` is needed to run a refactoring that is [experimental](principles.md#experimental-refactorings) in that tool; without it the command refuses with `experimental-refactoring`.
- `--selection-pattern` checks the location (see [protocol.md](protocol.md#checking-the-location)).
- `--commit-message` prints a generated commit message (see [commits.md](commits.md)).
- `--commit` implies `--apply` and commits the result with that same generated message (see [Committing](commits.md#committing)).
  It is not supported with `batch`.
- `skill` prints the tool's `SKILL.md` for AI callers, matching the installed version (see [ai.md](ai.md)).
  `--help` ends by telling AI agents to run it.
- `install` prints instructions that let an AI agent install a `riktig-cs` skill its own way (see [ai.md](ai.md#installing-the-skill)).
  It changes nothing itself.

## MCP

- One MCP server per language tool.
  Tools: one per refactoring (`rename`, `extract_iife`, `move_static_member`, `make_method_static`, `convert_to_instance_method`, `extract_object_from_arguments`, `replace_duplicate_method`), `batch`, `explain_refusal`, `list_refactorings`.
- Every location requires `selectionPattern`.
- Returns edits by default; writing files requires an explicit `apply: true`.
- Tool descriptions are written for agents (see [ai.md](ai.md)).

## Language server and VS Code

- Each language tool runs as a long-lived language server so the workspace stays loaded.
- A VS Code extension (`RiktigRefactor.VSCode`, a thin client) is not planned for now; the rest of this section describes its intended design.
- Refactorings appear as code actions (lightbulb, Ctrl+.).
  Refactorings that would refuse appear **disabled with the reason**, so the user sees why without trying.
- Edits go through VS Code's refactor preview.
  Warnings appear there.
- Each refactoring is one workspace edit, undone with one Ctrl+Z.
- Rename is a separate command, "Riktig Rename".
  A setting lets it take over F2; off by default.
