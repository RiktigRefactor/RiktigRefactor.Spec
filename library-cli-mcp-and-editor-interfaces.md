# Interfaces

The **library** is the implementation.
The CLI and the MCP server are thin wrappers that behave identically.
There is no language server and no editor extension.
The test suite runs through the library, plus a few integration tests per wrapper.

## Naming

Pattern: `RiktigRefactor.{Language}`, matching the repo names, adapted to each ecosystem.

| Language | Library | Tool (CLI + MCP) | Tool on npm |
| --- | --- | --- | --- |
| C# | NuGet `RiktigRefactor` | dotnet tool `RiktigRefactor.CSharp.Tool`, command `riktig-cs` | `riktig-cs` |
| Python | PyPI `riktigrefactor`, import `riktigrefactor` | same package, command `riktig-py` | `riktig-py` |
| TypeScript | npm `riktig-ts` | same package, command `riktig-ts` | `riktig-ts` |
| C++ | `riktigrefactor` (vcpkg, Conan) | binary `riktig-cpp` (Homebrew, release binaries) | `riktig-cpp` |
| Java | [TBD] | release jar, command `riktig-java` | `riktig-java` |
| Rust, Go | [TBD] | [TBD] | [TBD] |

Reserve the `RiktigRefactor.*` prefix on NuGet.
One tool per language provides both the CLI and the MCP server (`riktig-cs mcp`).

## Installing

npm is the standard way to install, in all languages.
A language may also offer its native way, such as a dotnet tool or PyPI.

## CLI

```
riktig-cs rename --workspace App.sln --file src/Foo.cs --at 12:5 --selection-pattern Totl --new-name count
riktig-cs extract-method --workspace App.sln --file src/Foo.cs --range 12:5-14:20 --selection-pattern 'var total.*return total;' --new-name ComputeTotal
riktig-cs request FILE|- [--apply] [--json]
riktig-cs explain-refusal CODE
riktig-cs mcp
riktig-cs skill
riktig-cs install
riktig-cs report-issue
riktig-cs doctor [--workspace App.sln]
```

- Default: preview, printing a unified diff; `--apply` writes files.
- `--json`: the protocol [result](request-and-result-protocol.md#result).
- A refactoring's option is the flag with its name in kebab case (`--new-name` for `newName`), in every refactoring that takes it.
  The flags for [several locations](#several-locations), `--all` among them, are the exceptions.
- Select with `--at` / `--range`, markers in the file, or `--selection-pattern` alone.
  `--selection-pattern` [checks the location](request-and-result-protocol.md#checking-the-location), or without `--at`, `--range` or markers [gives it](request-and-result-protocol.md#locating-by-pattern).
- `--experimental` runs an [experimental](correctness-and-refusal-principles.md#experimental-refactorings) refactoring.
- `request` runs one [request](request-and-result-protocol.md#request) given as JSON, from `FILE` or stdin (`-`), for what flags can't give.
  `workspace` is relative to the current directory, and the files of the locations to the workspace's directory.
  `location` is required, because markers in files are not read, and the options, `experimental` too, are those of the request.
  `--apply`, `--json`, `--commit-message` and `--commit` work as on the other commands.
- `--commit-message` also prints a generated [commit message](commit-message-generation.md), after the diff, or in the result with `--json`.
- `--commit` implies `--apply` and [commits](commit-message-generation.md#committing) with that message.
- `skill` prints the tool's [`SKILL.md`](ai-agent-support.md) for AI callers, matching the installed version.
  `--help` ends by telling AI agents to run it.
- `install` changes nothing; it prints how an AI agent can [install the skill](ai-agent-support.md#installing-the-skill).
- Other commands: [`explain-refusal`](#explaining-a-refusal), [`mcp`](#mcp), [`report-issue`](#reporting-an-issue), [`doctor`](#doctor).
- A tool installed from npm announces [newer versions](#newer-versions).

### Several locations

Flags for [further locations](request-and-result-protocol.md#several-locations):

| Flag | Meaning |
| --- | --- |
| `--keep-at LINE:COLUMN` | the position of `keep` |
| `--keep-file FILE` | the file of `keep`; default `--file` |
| `--keep-selection-pattern REGEX` | checks `keep`, or gives it without `--keep-at`, like `--selection-pattern` |
| `--also LINE:COLUMN-LINE:COLUMN` | one of `additionalOccurrences`, in `--file`; repeatable |
| `--also-selection-pattern REGEX` | one of `additionalOccurrences`, in `--file`, given by pattern alone; repeatable; does not check an `--also` |

To give an additional occurrence both a range and a pattern, or another file, use `request`.

`--all` gives [`allOccurrences`](request-and-result-protocol.md#all-occurrences), and can't be combined with `--also` or `--also-selection-pattern`.
After such a success, the tool says on stderr how many occurrences it replaced, or that the selection is the only one.

A tool that already took another form keeps accepting it, on the command line and in JSON, but documents only the ones above: `--keep NAME` (Python, TypeScript), and `--duplicate-at` with `--duplicate-file`, where `--at` is the method to keep (Java, C++).

### Mistakes in a request

A request the tool can't act on is a mistake in the request, not a [refusal](request-and-result-protocol.md#result), which says something about the code:

- a workspace that can't be found, or is only part of a project (such as a source directory, or a module that other parts use; the message names the directory to open);
- a file that is not part of the workspace, or a position outside its file;
- an option the refactoring does not take, a missing required option, options that exclude each other, or a value of the wrong kind.

The command line says on stderr what to correct.
Exit codes: 0 success, 1 refusal, 2 mistake.
For MCP, see [Results and errors](#results-and-errors).

## Writing files

This holds for `--apply`, `--commit`, `apply: true` in MCP, and the library's apply.

- Before writing anything, the tool checks every file it would write: it can be written and has not changed since the tool read it, and a file to create does not exist yet.
  If any check fails, it writes nothing.
- The tool never writes through a symbolic link or Windows junction to a file outside the workspace.
  It writes nothing when the path of a file to change or create goes through such a link and leads to a place not under `workspaceRoot`, with the links of both resolved.
  A link that stays inside the workspace is fine, and so is a workspace reached through a link.
- Either failure is a [mistake in the request](#mistakes-in-a-request), not a refusal, and its message names the file.
  A preview need not check this.
- Detecting a file with several names (symbolic or hard links) is not required: see the [limitation](limitations.md#files-with-several-names).

## Reporting an issue

`report-issue` prints a draft issue body to stdout, for a person or an AI agent to fill in and file.
It never sends anything itself.
The draft is Markdown whose headings match the [issue forms](https://github.com/RiktigRefactor/.github/tree/main/.github/ISSUE_TEMPLATE), so `gh issue create --body-file` gives an issue like the web form's.
Issues go to the language's own repo.

Each tool fills in its name, version, repo, operating system and runtime; `riktig-cs` 0.1.1 prints:

```markdown
<!--
Report a problem with riktig-cs 0.1.1 at
https://github.com/RiktigRefactor/RiktigRefactor.CSharp/issues/new/choose
or file this text with:
gh issue create --repo RiktigRefactor/RiktigRefactor.CSharp --title "<one-line summary>" --body-file <this file>

Before filing:
- Cut the case down to a small standalone program that still shows the problem.
- Leave out code you may not share.
- AI agents: show the person the complete issue text, and file it only with their approval.
-->

### What kind of problem

<!-- Behavior change or wrong output, wrong or unhelpful refusal, or crash. -->

### Tool and environment

riktig-cs 0.1.1
Windows 10.0.26300
.NET 11.0.1

### Command or request

### Minimal input

### What happened

### What you expected
```

When the tool crashes, it ends its error output with `This is a bug in riktig-cs 0.1.1. To report it, run: riktig-cs report-issue`.

## Doctor

`doctor` reports whether the tool can refactor in a workspace.
It applies no change, though loading the workspace [may run its build](correctness-and-refusal-principles.md#opening-a-workspace-may-run-its-build).

```text
riktig-cs doctor --workspace App.sln
```

It reports:

- **Tool**: name and version, operating system and runtime.
- **Newer version**: the check of [Newer versions](#newer-versions), skipped under the same conditions, but `doctor` waits for the registry and reports a network or registry error.
- **Workspace**: whether it was found and loads, and what it was loaded with: the SDK (C#), the interpreter and its version (Python), `compile_commands.json` (C++), or the [build or project file](request-and-result-protocol.md#request) (others).
  For Python, also which [version of Python](correctness-and-refusal-principles.md#one-version-at-a-time) a change is checked against and what names it, or the refusal.
  When a file the language needs is missing, it says so and names the refusal code a refactoring would get.
- **Refactorings**: each supported one, marked [experimental](correctness-and-refusal-principles.md#experimental-refactorings) where it needs `--experimental`.
- **Git**: whether `git` is on the path and the workspace is in a git repository, which [`--commit`](commit-message-generation.md#committing) needs.
- **Skill**: under Claude Code, whether Claude Code can find the tool's skill ([Skill check](#skill-check)).

It does not report compile errors in the workspace's code.

- Without `--workspace`, it skips the workspace and git checks and says so.
- `--json` emits the same report as JSON.
- It exits non-zero when the workspace does not load, and 0 otherwise.
  A newer version, unreachable registry, missing git repository or missing skill is reported but does not change the exit status.

### Skill check

- `doctor` knows it runs under Claude Code when the environment variable `CLAUDECODE` is `1`.
  Otherwise it skips the check and says so.
- It looks for `skills/riktig-cs/SKILL.md` (with the tool's own name) in:
  - `.claude/` in the current directory and each parent up to the git repository root;
  - the user's Claude Code directory: `CLAUDE_CONFIG_DIR` when set, else `~/.claude`.
- It reports each place it finds the skill.
- When it finds none, it says Claude Code may still have it from a place `doctor` can't see, such as a plugin, and suggests `riktig-cs install`.

## Newer versions

The npm launcher of each tool [on npm](#naming) asks the registry for the package's dist-tags while the tool runs, and after the tool exits writes one line to stderr when there is a newer version:

```text
riktig-cs 0.2.0 is available; this is 0.1.1. Update with: npm install --global riktig-cs@latest
```

- An installed `X.Y.Z` compares with the `latest` tag; an installed `X.Y.Z-ci.N` compares with `latest` and `next`, and names the newer.
- The notice never touches stdout or the exit code.
- It never slows the tool: the launcher stops waiting when the tool exits, and stays silent on any network or registry error.
- The answer is cached for a day, in `riktigrefactor/` under the user's cache directory (`XDG_CACHE_HOME`, else `LOCALAPPDATA` on Windows, else `~/.cache`).
- The registry is `npm_config_registry` when set, else `https://registry.npmjs.org/`.
  The request carries only the package name.
- There is no check when `CI`, `NO_UPDATE_NOTIFIER` or `RIKTIG_NO_UPDATE_CHECK` is set, for `skill`, or when the version is `0.0.0` (a source build).

## MCP

`riktig-cs mcp` runs an [MCP](https://modelcontextprotocol.io/) server until its input ends.
Every language tool's server works as this section says.

### Transport

- stdio only; stdout carries nothing but MCP messages.
- Works with clients of protocol version 2026-07-28, and of 2025-11-25, which start with an `initialize` handshake.
- Offers tools, no resources or prompts.
- Keeps no state a client can notice.
  It may keep a workspace loaded, but every call works on the files as they are on disk at that moment.
- Calls that write files run one at a time.

### Tools

| Tool | Arguments | Structured result |
| --- | --- | --- |
| one per refactoring of the language tool, named as in the [list](refactorings/README.md) with `_` for `-`, such as `extract_method` | `workspace`, `location`, `options`, `apply` | the protocol [result](request-and-result-protocol.md#result) |
| `explain_refusal` | `code` | see [Explaining a refusal](#explaining-a-refusal) |
| `list_refactorings` | none | `refactorings`: a list of `name` (the tool's name, such as `extract_method`), `summary`, `location` (`cursor` or `range`) and `experimental` |

- `workspace`, `location` and `options` are those of the [request](request-and-result-protocol.md#request); the tool's name replaces `refactoring`.
- `workspace` is required, and should be absolute, since an agent does not know the server's directory.
- `location` requires `file` and `selectionPattern`; `start` and `end` are optional.
  A further location, such as `keep`, requires `selectionPattern` too.
- A `file` is absolute, or relative to the `workspaceRoot` of results, so one from a result can be passed back.
- `options` holds the refactoring's options and the common ones, such as [`experimental`](correctness-and-refusal-principles.md#experimental-refactorings), and in Python [`python`](correctness-and-refusal-principles.md#one-version-at-a-time).
  It may be left out; the schema requires it only when the refactoring has a required option.
- The schema never requires `experimental`, so a call without it gets the refusal that explains it.
  A missing required option does not fit the schema, so it is reported before that.
- Every tool but `rename` takes [`allowCallerInfoChanges`](correctness-and-refusal-principles.md#caller-information), also in languages without caller information, so one request works everywhere.
- The older forms of [further locations](#several-locations), such as `keep` given by a name, are not in the schema.

The input schema lists every property with type and description, marks the required ones, and forbids others at every level, so a misspelled option is an error.

### Preview and apply

`apply` defaults to `false`: nothing is applied, and the result has the edits that would be made.
It can still [run the workspace's build](correctness-and-refusal-principles.md#opening-a-workspace-may-run-its-build), which may write files of its own.
With `apply: true`, the call works everything out again from the files on disk and, on success, writes the edits per [Writing files](#writing-files); a refused call writes nothing.
No preview is needed first.
MCP can't commit: the agent commits with the message in the result's `commit`.

### Results and errors

- `structuredContent` is the structured result, and one text block in `content` has the same JSON.
- `status: refused` gives `isError: true`, so clients show the reasons and what to do next.
  Every other `status` gives `isError: false`, also with warnings.
- Arguments that don't fit the schema, other [mistakes in a request](#mistakes-in-a-request), and [files that must not be written](#writing-files) give `isError: true` with a text saying what to correct, and no `structuredContent`.
- An unknown tool gives the JSON-RPC error `-32602`.
- A crash gives `isError: true` with the error's message and then the `report-issue` line of [Reporting an issue](#reporting-an-issue), possibly with a stack trace, and the server keeps running.

### Experimental refactorings

`tools/list` and `list_refactorings` include [experimental](correctness-and-refusal-principles.md#experimental-refactorings) refactorings.
Their descriptions start with `Experimental, needs options.experimental: true.`

### Explaining a refusal

`explain_refusal` takes the `code` of a refusal or warning, and returns:

- `code`;
- `meaning`: what the tool found, and why going on could change behavior;
- `nextSteps`: what the caller can do, most useful first, such as another selection, an option, or a refactoring to do first;
- `example` (optional): code that gives the refusal, and a change that avoids it.

For a code that is both a refusal and a warning, `meaning` says both, `nextSteps` has the refusal's then the warning's without repeats, and `example` is the refusal's.

An unknown code gives `isError: true` and the list of codes the tool has.
The texts come from the same source as the list of codes in the language repo, and a test checks that every code has one.
`riktig-cs explain-refusal CODE` prints the same; `--json` gives JSON.

### Descriptions

Tool descriptions and the server's `instructions` are [written for agents](ai-agent-support.md).
Some things go in every description, because not every client gives the model the instructions:

- Where a tool can [run the workspace's build](correctness-and-refusal-principles.md#opening-a-workspace-may-run-its-build), the description of every tool that loads a workspace says so, also for a preview.
- The `description` of every `selectionPattern` property, further locations too, is [the words that explain it](ai-agent-support.md#mechanisms), followed if useful by a note on the language's regular expressions.
