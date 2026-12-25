# Interfaces

The **library** is the implementation.
The CLI and the MCP server are thin wrappers that behave identically.
There is no language server and no editor extension.
The test suite runs through the library; a small set of integration tests covers each wrapper.

## Naming

Pattern: `RiktigRefactor.{Language}`, matching the repo names, adapted to each ecosystem's conventions.

| Language | Library | Tool (CLI + MCP) | Tool on npm |
| --- | --- | --- | --- |
| C# | NuGet `RiktigRefactor` | dotnet tool `RiktigRefactor.CSharp.Tool`, command `riktig-cs` | `riktig-cs` |
| Python | PyPI `riktigrefactor`, import `riktigrefactor` | same package, command `riktig-py` | `riktig-py` |
| TypeScript | npm `riktig-ts` | same package, command `riktig-ts` | `riktig-ts` |
| C++ | `riktigrefactor` (vcpkg, Conan) | binary `riktig-cpp` (Homebrew, release binaries) | `riktig-cpp` |
| Java | [TBD] | release jar, command `riktig-java` | `riktig-java` |
| Rust, Go | [TBD] | [TBD] | [TBD] |

Reserve the `RiktigRefactor.*` prefix on NuGet.

One tool per language provides both the CLI and the MCP server (`riktig-cs mcp`), so one install gives both.

## Installing

npm is the standard way to install, across all languages.
Each language that has a native way to install tools can offer that way as well, such as a dotnet tool for C# and PyPI for Python.

## CLI

```
riktig-cs rename --workspace App.sln --file src/Foo.cs --at 12:5 --selection-pattern Totl --new-name count
riktig-cs extract-iife --workspace App.sln --file src/Foo.cs --range 12:5-14:20 --selection-pattern 'var total.*return total;'
riktig-cs extract-method --workspace App.sln --file src/Foo.cs --range 12:5-14:20 --selection-pattern 'var total.*return total;' --new-name ComputeTotal
riktig-cs batch --workspace App.sln actions.jsonl [--best-effort]
riktig-cs request FILE|- [--apply] [--json]
riktig-cs explain-refusal CODE
riktig-cs mcp
riktig-cs skill
riktig-cs install
riktig-cs report-issue
riktig-cs doctor [--workspace App.sln]
```

- Default is preview: prints a unified diff.
  `--apply` writes files.
- `--json` emits the protocol result.
- An option of a refactoring is the flag with its name in kebab case, such as `--new-name` for `newName`, in every refactoring that takes it.
  The flags for [several locations](#several-locations), `--all` among them, are the exceptions.
- `request` runs one [request](request-and-result-protocol.md#request) given as JSON, read from `FILE`, or from stdin for `-`, so a caller can give what flags can't.
  `workspace` is relative to the current directory, and the files of the locations to the workspace's directory.
  `location` is required, because markers in files are not read, and the options, `experimental` too, are those of the request.
  `--apply`, `--json`, `--commit-message` and `--commit` work as on the other commands.
- Selection via `--at` / `--range` or markers in the file, or `--selection-pattern` alone.
- `--experimental` is needed to run a refactoring that is [experimental](correctness-and-refusal-principles.md#experimental-refactorings) in that tool; without it the command refuses with `experimental-refactoring`.
- `--selection-pattern` checks the location (see [request-and-result-protocol.md](request-and-result-protocol.md#checking-the-location)); without `--at`, `--range`, or markers, it gives the location (see [Locating by pattern](request-and-result-protocol.md#locating-by-pattern)).
- Further locations have flags of their own (see [Several locations](#several-locations)).
- `--commit-message` also prints a generated commit message, after the diff, or in the result with `--json` (see [commit-message-generation.md](commit-message-generation.md)).
- `--commit` implies `--apply` and commits the result with that same generated message (see [Committing](commit-message-generation.md#committing)).
  It is not supported with `batch`.
- `explain-refusal` prints longer guidance for a refusal or warning code (see [Explaining a refusal](#explaining-a-refusal)).
- `mcp` runs the [MCP server](#mcp).
- `skill` prints the tool's `SKILL.md` for AI callers, matching the installed version (see [ai-agent-support.md](ai-agent-support.md)).
  `--help` ends by telling AI agents to run it.
- `install` prints instructions that let an AI agent install a `riktig-cs` skill its own way (see [ai-agent-support.md](ai-agent-support.md#installing-the-skill)).
  It changes nothing itself.
- `report-issue` prints a draft issue (see [Reporting an issue](#reporting-an-issue)).
- `doctor` checks whether the tool can work in a workspace (see [Doctor](#doctor)).
- When installed from npm, the tool says on stderr when a newer version exists (see [Newer versions](#newer-versions)).

### Several locations

These flags give the [further locations](request-and-result-protocol.md#several-locations) of a request:

```
riktig-cs replace-duplicate-method --workspace App.sln --file src/Order.cs --at 12:23 --keep-file src/Pricing.cs --keep-at 5:23
riktig-cs extract-constant --workspace App.sln --file src/Order.cs --range 12:19-12:22 --new-name TaxRate --also 20:30-20:33 --also 31:8-31:11
riktig-cs extract-constant --workspace App.sln --file src/Order.cs --selection-pattern 'price \* (0\.2);' --new-name TaxRate --also-selection-pattern 'shipping \* (0\.2);'
```

| Flag | Meaning |
| --- | --- |
| `--keep-at LINE:COLUMN` | the position of `keep` |
| `--keep-file FILE` | the file of `keep`; the default is `--file` |
| `--keep-selection-pattern REGEX` | checks `keep`, or gives it when `--keep-at` is left out, as `--selection-pattern` does for the main location |
| `--also LINE:COLUMN-LINE:COLUMN` | one of `additionalOccurrences`, in `--file`; may be repeated |
| `--also-selection-pattern REGEX` | one of `additionalOccurrences`, in `--file`, given by its pattern alone; may be repeated, and does not check an `--also` |

To give an additional occurrence both a range and a pattern, or another file, use `request`.

`--all` gives [`allOccurrences`](request-and-result-protocol.md#all-occurrences), and can't be combined with `--also` or `--also-selection-pattern`:

```
riktig-cs extract-variable --workspace App.sln --file src/Order.cs --selection-pattern 'total = (price \* qty);' --new-name subtotal --all
```

After such a success, the tool says on stderr how many occurrences it replaced, or that the selection is the only one.

A tool that already took another form for these keeps accepting it, on the command line and in JSON, but documents only the ones above: `--keep NAME` (Python, TypeScript), and `--duplicate-at` with `--duplicate-file`, where `--at` is the method to keep (Java, C++).

### Mistakes in a request

A request that the tool can't act on is a mistake in the request, not a [refusal](request-and-result-protocol.md#result), which says something about the code.
That is a workspace that cannot be found, a workspace that is only a part of a project (such as a source directory, or a module that other parts use; the message names the directory to open), a file that is not part of the workspace, a position outside its file, an option that the refactoring does not take, a missing required option, options that exclude each other, or a value of the wrong kind.
The command line says what to correct on stderr and exits with 2; it exits with 0 on success and 1 on a refusal.
For the MCP server, see [Results and errors](#results-and-errors).

## Writing files

This holds for `--apply`, `--commit`, `apply: true` in MCP, and the library's apply.

- Before it writes anything, the tool checks every file that it would write: that the file can be written and has not changed since the tool read it, and that a file to create does not exist yet.
  If any check fails, it writes nothing.
- The tool never writes through a symbolic link, or a Windows junction, to a file outside the workspace.
  When the path of a file to change or create goes through such a link, and the place it leads to is not under `workspaceRoot` with the links of both resolved, the tool writes nothing.
  A link that stays inside the workspace is fine, and so is a workspace that is itself reached through a link.
- Either failure is a [mistake in the request](#mistakes-in-a-request), not a refusal, and its message names the file.
  A preview writes nothing, so it need not check this.
- The tool need not detect a file that has several names, through symbolic or hard links inside or outside the workspace: that is a [limitation](limitations.md#files-with-several-names).

## Reporting an issue

`report-issue` prints a draft issue body to stdout, for a person or an AI agent to fill in and file.
It never sends anything itself, so the person decides each time what leaves their machine.
The draft is Markdown whose headings match the [issue forms](https://github.com/RiktigRefactor/.github/tree/main/.github/ISSUE_TEMPLATE), so an issue filed with `gh issue create --body-file` looks like one filed through the web form.
Issues go to the language's own repo.

For `riktig-cs` version 0.1.1 it prints this, with the tool name, version, repo, operating system and runtime filled in by each tool:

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
.NET 10.0.1

### Command or request

### Minimal input

### What happened

### What you expected
```

When the tool crashes, it ends its error output with `This is a bug in riktig-cs 0.1.1. To report it, run: riktig-cs report-issue`.

## Doctor

`doctor` reports whether the tool can refactor in a workspace, so a person or an AI agent can find a problem before a refactoring is refused for it.
It applies no change, though loading the workspace [may run its build](correctness-and-refusal-principles.md#opening-a-workspace-may-run-its-build).

```text
riktig-cs doctor --workspace App.sln
```

It reports:

- **Tool**: the tool's name and version, the operating system and the runtime, as in [Reporting an issue](#reporting-an-issue).
- **Newer version**: whether npm has a newer version, by the same check as [Newer versions](#newer-versions).
  Unlike that notice, `doctor` waits for the registry, and reports a network or registry error instead of staying silent.
  It skips the check under the same conditions.
- **Workspace**: whether the workspace was found and loads, and what the tool loaded it with:
  the SDK for C#, the interpreter and its version for Python, `compile_commands.json` for C++, and the build or project file for the other languages (see [request-and-result-protocol.md](request-and-result-protocol.md#request)).
  When a file the language needs is missing, it says so and names the refusal code a refactoring would get.
- **Refactorings**: each refactoring the tool supports, marked [experimental](correctness-and-refusal-principles.md#experimental-refactorings) where it needs `--experimental`.
- **Git**: whether `git` is on the path and the workspace is in a git repository, which `--commit` needs (see [Committing](commit-message-generation.md#committing)).
- **Skill**: when it runs under Claude Code, whether Claude Code can find the tool's skill (see [Skill check](#skill-check)).

It does not report compile errors in the workspace's code.

- Without `--workspace`, it skips the workspace and git checks and says so.
- `--json` emits the same report as JSON.
- It exits with a non-zero status when the workspace does not load, and with 0 otherwise.
  A newer version, an unreachable registry, a missing git repository, or a missing skill is reported but does not change the exit status.

### Skill check

An agent that has no skill for the tool may not know to use it, or to run `skill` first (see [ai-agent-support.md](ai-agent-support.md#installing-the-skill)).

- `doctor` knows it runs under Claude Code when the `CLAUDECODE` environment variable is `1`.
  Otherwise it skips the check and says so.
- It looks for `skills/riktig-cs/SKILL.md` (with the tool's own name) in:
  - `.claude/` in the current directory and each parent up to the root of the git repository;
  - the user's Claude Code directory: `CLAUDE_CONFIG_DIR` when set, else `~/.claude`.
- It reports each place it finds the skill.
- When it finds none, it says Claude Code may still have the skill from a place `doctor` cannot see, such as a plugin, and suggests running `riktig-cs install`.

## Newer versions

The npm launcher of each tool that is [on npm](#naming) tells the caller when npm has a newer version of it.
It asks the registry for the package's dist-tags while the tool runs, and after the tool exits it writes one line to stderr:

```text
riktig-cs 0.2.0 is available; this is 0.1.1. Update with: npm install --global riktig-cs@latest
```

- An installed `X.Y.Z` compares with the `latest` tag; an installed `X.Y.Z-ci.N` compares with `latest` and `next`, and names the newer.
- The notice never touches stdout or the exit code, so `--json` output and scripts that read it are unchanged.
- It never slows the tool: the launcher stops waiting for the registry when the tool exits, and stays silent on any network or registry error.
- The answer is cached for a day, in `riktigrefactor/` under the user's cache directory (`XDG_CACHE_HOME`, else `LOCALAPPDATA` on Windows, else `~/.cache`).
- The registry is `npm_config_registry` when set, else `https://registry.npmjs.org/`.
  The request carries no information beyond the package name.
- There is no check when `CI`, `NO_UPDATE_NOTIFIER`, or `RIKTIG_NO_UPDATE_CHECK` is set, for `skill`, or when the version is `0.0.0` (a build from source).

## MCP

`riktig-cs mcp` runs an [MCP](https://modelcontextprotocol.io/) server until its input ends.
Each language tool has its own server, and all of them work as this section says.

### Transport

- The server uses the stdio transport only, and writes nothing but MCP messages to stdout.
- It works with clients of protocol version 2026-07-28, and with those of 2025-11-25, which start with an `initialize` handshake.
- It offers tools, and no resources or prompts.
- It keeps no state that a client can notice.
  It may keep a workspace loaded between calls, but every call works on the files as they are on disk at that moment.
- Calls that write files run one at a time.

### Tools

| Tool | Arguments | Structured result |
| --- | --- | --- |
| one for each refactoring that the language tool has, named as in the [list](refactorings/README.md) with `_` for `-`, such as `extract_method` | `workspace`, `location`, `options`, `apply` | the protocol [result](request-and-result-protocol.md#result) |
| `batch` | `workspace`, `actions`, `bestEffort`, `apply` | the [batch output](request-and-result-protocol.md#output) |
| `explain_refusal` | `code` | see [Explaining a refusal](#explaining-a-refusal) |
| `list_refactorings` | none | `refactorings`: a list of `name` (the tool's name, such as `extract_method`), `summary`, `location` (`cursor` or `range`) and `experimental` |

`batch` is there once the language tool has [batch mode](request-and-result-protocol.md#batch-mode).

A call of `rename` has these arguments:

```json
{
  "workspace": "/home/ana/shop/Shop.sln",
  "location": { "file": "src/Order.cs", "selectionPattern": "decimal (Totl)\\(" },
  "options": { "newName": "Total" },
  "apply": true
}
```

- `workspace`, `location` and `options` are those of the [request](request-and-result-protocol.md#request).
  The tool's name takes the place of `refactoring`.
- `workspace` is required, and should be absolute, because an agent does not know the directory that the server runs in.
- `location` requires `file` and `selectionPattern`; `start` and `end` may be left out.
  A further location, such as `keep`, requires `selectionPattern` too.
- A `file` is relative to the `workspaceRoot` that results give, so one from a result can be passed back; an absolute path works too.
- `options` holds the refactoring's own options and the ones that every refactoring takes, such as [`experimental`](correctness-and-refusal-principles.md#experimental-refactorings).
  It may be left out, and the schema requires it only when the refactoring has a required option.
- The schema never requires `experimental`, so that a call without it gets the refusal that explains it.
  A missing required option does not fit the schema, so it is reported before that.
- Every tool but `rename` takes [`allowCallerInfoChanges`](correctness-and-refusal-principles.md#caller-information), also in a language that has no caller information, so that one request works everywhere.
- The older forms of [further locations](#several-locations), such as `keep` given by a name, are not in the schema, not even for `batch`.
- `actions` is a list of objects with `refactoring`, `location` and `options`, in place of the JSON Lines of the CLI, and the `line` of a result is the 1-based position in it.
- `bestEffort` (default `false`) is the CLI's `--best-effort`.

The input schema lists every property with its type and a description, marks the required ones, and forbids others at every level, so a misspelled option is an error instead of being ignored.

### Preview and apply

`apply` is `false` by default: the call applies nothing, and the result has the edits that it would make.
It can still [run the workspace's build](correctness-and-refusal-principles.md#opening-a-workspace-may-run-its-build), which may write files of its own.
With `apply: true`, the call works everything out again from the files on disk and writes the edits if it succeeds, as [Writing files](#writing-files) says; a refused call writes nothing.
An agent does not have to preview first.
There is no way to commit through MCP: the result's `commit` has the message for a commit that the agent makes.

### Results and errors

- `structuredContent` is the structured result, and one text block in `content` has the same JSON.
- A result whose `status` is `refused` has `isError: true`, so that clients show the agent the reasons and what to do next.
  Every other `status` has `isError: false`, also when there are warnings.
- Arguments that do not fit the schema, other [mistakes in a request](#mistakes-in-a-request), and [files that must not be written](#writing-files) give `isError: true` with a text that says what to correct, and no `structuredContent`.
- A tool that the server does not have gives the JSON-RPC error `-32602`.
- A crash gives `isError: true` with the error's message and then the line that points to `report-issue`, as the CLI prints (see [Reporting an issue](#reporting-an-issue)), and the server keeps running.
  A stack trace may come with them.

### Experimental refactorings

`tools/list` and `list_refactorings` include [experimental](correctness-and-refusal-principles.md#experimental-refactorings) refactorings.
Their descriptions start with `Experimental, needs options.experimental: true.`, and without that option the call is refused with `experimental-refactoring`.

### Explaining a refusal

`explain_refusal` takes the `code` of a refusal or a warning, and returns:

- `code`;
- `meaning`: what the tool found, and why going on could change behavior;
- `nextSteps`: a list of what the caller can do, most useful first, such as another selection, an option, or a refactoring to do before this one;
- `example` (optional): code that gives the refusal, and a change that avoids it.

When a code is both a refusal and a warning, `meaning` says both, `nextSteps` has the refusal's and then the warning's without repeats, and `example` is the refusal's.

A code that the tool does not have gives `isError: true` and a list of the codes that it has.
The texts come from the same source as the list of codes in the language repo, and a test checks that every code has one.
On the command line, `riktig-cs explain-refusal CODE` prints the same, and `--json` gives it as JSON.

### Descriptions

Tool descriptions and the server's `instructions` are written for agents (see [ai-agent-support.md](ai-agent-support.md)).
Where a tool can [run the workspace's build](correctness-and-refusal-principles.md#opening-a-workspace-may-run-its-build), the description of every tool that loads a workspace says so, also for a preview.
Saying it once in `instructions` is not enough, for the same reason as below.
The words there that explain [`selectionPattern`](ai-agent-support.md#mechanisms) are the `description` of every `selectionPattern` property, those of further locations too, followed if useful by a note on the language's regular expressions.
Saying them once in `instructions` is not enough, because not every client gives the instructions to the model, and a wrong location changes the wrong code.
