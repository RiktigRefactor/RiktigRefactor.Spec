# To do

The only cross-repo to-do list: open decisions and remaining work, across all repos.
Each repo's own `TODO.md` holds that repo's remaining work.

## Decisions needed

- [ ] Rust and Go repos: create `RiktigRefactor.Rust` and `RiktigRefactor.Go` in the org (cloud sessions can't create repos), then attach them.
- [ ] Spec design choices to review: a move destination is a qualified name in the language's own syntax (not a cursor location); the tool warns, not refuses, when a changed method is public.
- [ ] Java Extract IIFE: the Java repo captures effectively-final locals, but the spec says to pass them as parameters.
  Spec wins; it was asked to switch and was stopped before doing it.
- [ ] Usage limit: parallel opus agents hit the 5-hour limit once (resets 4:30am PT).
  Decide how many to run at once.
- [ ] Brand images: review them, then upload `avatar.png` as the org profile picture and `social-preview.png` as repo social previews; decide where to commit the files and `banner.png`.
- [ ] Subagent push/PR was denied by the permission check on 2026-12-02 ("Undermining Oversight"); a draft-only subagent was allowed.
  Pushing to main from subagents worked on 2026-12-11 (C#, Python); find out what triggered the earlier denial.
- [ ] README 🟡 legend wording differs per repo ("experimental" in C# and Python, "prototype" in the others); decide whether to unify.
  The C# `docs/` pages and tool help still say "may change behavior" without "of your program".

## Consistency of the Spec docs

Findings, by ID, are in [reviews/2026-12-22-spec-docs-consistency.md](reviews/2026-12-22-spec-docs-consistency.md).

- [ ] Correctness, first: D2, D5, D6, D7, D8, and F1 (`unroll-loop.md` is wrong about closures in a C# `for`); D1, D3 and D4 once decided below.
- [ ] Other rules on the refactoring pages: D12, D13, D14, D16, D17, D24, F2, F3, F4.
- [ ] Protocol, interfaces and wording: D18, D20, D21, D22, D23, D25, D28, D29.
- [ ] Give each duplicated rule one home: U1 to U10.

Needs the owner's decision:

- [ ] D1: refuse or warn when a comment would be lost.
- [ ] D3: refuse or ignore reflection that lists members or parameters.
- [ ] D4: refuse or warn on access by name without `allowDynamicAccess`, and which refactorings have the option.
- [ ] D9, D10: whether literal identity and delayed finalizers are limitations everywhere.
- [ ] D11: warn or refuse for a function visible outside the workspace (also under "Decisions needed").
- [ ] D15: whether the experimental gate covers MCP and the library, and whether the core set covers every language.
- [ ] D19: prerelease versions as `-ci.N` or `-main.N`.
- [ ] D26: limit the Make Static round trip, or widen Convert to Instance Method.
- [ ] D27: whether the VS Code extension is planned.

## `--commit` follow-ups (Spec `commit-message-generation.md`; done in C# and Python on 2026-12-11)

- [ ] Python: `--commit` must refuse when another source or build file of the workspace has uncommitted changes, as `commit-message-generation.md` says now and C# does.
- [ ] Exit status for `commit-failed`: the spec says only non-zero.
  C# uses 3, Python uses 2.
  Pick one and spec it (also how it sits with `status: success` in the JSON).
- [ ] Spec the `Refactor:` trailer grammar for every refactoring (only rename has an example) and whether it uses qualified names; settle together with `verify-commit`.
  Decide whether `commit.trailer` holds only `Refactor:` (C# and Python currently put both trailers in it).
- [ ] Add subject templates to `commit-message-generation.md` for the refactorings it doesn't list, such as Inline Variable, Remove Dead Assignment, Remove Unused Import / Using and Introduce Guard Clause.
  Python, Java and TypeScript name the variable or import (``Inline Variable `Order.total.x` ``); C# names only the member (``Inline Variable in `Order.Total` ``).
  Also say whether names include the namespace or package: C# includes it, Java leaves it out.
  Consider a descriptor field so new refactorings must supply one.
- [ ] Spec: whether the prefix on/off setting needs a mechanism (neither tool has one).
- [ ] Spec says every successful result includes `commit`; Python only emits it with `--commit-message` or `--commit`.
  Decide and align.
- [ ] Decide the commit prefix for doc-only commits: the Spec commits used `. D`, and the guidance draft used `@ D` for guidance.md and `. d` for the README link.
  The skill suggests `.`.
- [ ] Python leaves the edited files staged after a failed commit; decide whether to unstage.
- [ ] Python: names in subjects aren't module-qualified.
- [ ] C#: `MoveStaticMemberCommandTests.CreateTargetWritesNothingWhenAFileIsReadOnly` failed locally as root (probably root ignoring read-only; passes on CI).
  Confirm.
  C# link-check fails with 403 from npmjs.com in README (was failing before).
- [ ] `Refactor-Tool` version reads `0.0.0-ci.N` on untagged C# builds (MinVer).
- [ ] C# command classes take a `describe` delegate across 17 commands; consider a table-driven registry.

## Guidance on when and why (Spec `guidance.md`)

- [ ] Review branch `guidance-when-and-why` (2 commits, local only in the cloud session's Spec clone, not pushed), then push and open the PR with `gh api` (`gh pr create` is blocked).
- [ ] Decide whether guidance assumes the CLI or the MCP tools (the draft assumes the CLI).
- [ ] Run the lychee link check on the PR (lychee isn't installed in cloud sessions; only the relative links and fragments were checked by script).
- [ ] Map the habit-hooks smell catalog to refactorings by name once the catalog is known; the draft tells the reader to pick from the smell.
- [ ] Spec gaps the guidance exposed, for the roadmap:
  - Inline Variable and Remove Dead Assignment (named in specs as follow-ups, but without a page in `refactorings/`).
  - Globals and mocks: extract interface, dependency injection, replace global with parameter.
  - Modularity: moving types and instance state, extract class or module, forwarding stub for gradual migration, narrowing visibility; the tool edits every file in the workspace, including other teams' files.
  - Near-duplicates and fragments (Replace Duplicate Method handles only whole identical methods).
  - Large class, switch statements, primitive obsession, shotgun surgery.

## Agents stopped 2026-11-23 with uncommitted work (resume from saved transcripts)

All commits so far are on `main`.
Unpushed, uncommitted work:

- [ ] C#: Move Static Member and Extract Object from Arguments unfinished (edits in `DeclarationMove.cs`, `RefusalCodes.cs`, `CaseCoverageTests.cs`).
  Done and pushed: Make Method Static, Move Static Method to Instance Method.
- [ ] C++: check that Make Method Static and Move Static Member are done.
  Done and pushed: Move Static Method to Instance Method, Extract Object from Arguments.
- [ ] Java: Extract Object from Arguments is uncommitted (`extractobject/`).
  Done and pushed: Make Method Static, Move Static Member, Move Static Method to Instance Method.
- [ ] TypeScript: Move Static Method to Instance Method and Extract Object from Arguments unfinished (edits in `methodSupport.ts`, `protocol.ts`, `tests/cases.test.ts`).
  Done and pushed: Make Method Static, Move Static Member.
- [ ] Check CI is green on `main` in every repo; the new refactorings were not yet confirmed to pass CI.
  The README legend commits were pushed straight to `main` in CSharp, Python, TypeScript, Java and CPP without a CI run on the final commit.

## Pending pull requests and branches

- [ ] Lychee link checking: VSCode has no CI yet.
  The template repo isn't in the org (no repo has `is_template`): ask where it lives.
  JayBazuzi/RiktigRefactor.* repos (C-, VSCode) are outside the org and unchecked.

## Per-language gaps

C# Extract IIFE:

- [ ] Refuses any captured outer variable, including by the lambda containing the selection.
  Relax when never written.
- [ ] Selections in switch sections and top-level statements; struct `this`; trivia warnings.
- [ ] `extract-iife` needs a restored workspace, otherwise types are unknown and it refuses.
  Consider restoring automatically.

C++:

- [ ] Extract IIFE refuses anything inside a template, and statements declaring variables used afterwards.
  The spec doesn't say how C++ returns them; decide and spec it.
- [ ] Windows CI, packaging, spec-coverage report.
- [ ] `__func__` names change silently on rename; confirm that matches the spec's intent.

Java:

- [ ] Spec's parameter-passing IIFE form with local interfaces and records (see decisions).
- [ ] Read the classpath from Maven/Gradle (workspace is currently a directory of `.java` files compiled against the JDK).
- [ ] Renaming records together, labels.
  Move to the latest JDK (currently 21).

TypeScript:

- [ ] TypeScript is pinned to 6.0.3 because 7.x has no classic compiler API; Dependabot ignores majors.
  Revisit when a 7.x API exists.
- [ ] No case reaches the `type-would-change` refusal yet.
  Decorator-metadata selections; `using` untested; `.node-version` 22 vs 24 LTS.
  Values reaching a renamed property through `any` or `as` aren't detected (documented limitation).

## New refactorings on `if` statements

Consolidate Duplicate Conditional Fragments, Move Statement into Branches, Split And-Condition, Join Nested Ifs, and Chain Exclusive Ifs.

- [ ] Spec fixes found while implementing C#:
  - Join Nested Ifs: the required case with a later `if` declaring the same name does not compile (CS0136) unless that `if` is one block deeper.
  - Chain Exclusive Ifs: `#if` can give two enumeration members the same value in another configuration; C# refuses.
  - Split, Join and Chain: C# also refuses when code left out by `#if` elsewhere in scope mentions the variable.
  - Chain Exclusive Ifs: the `out` argument rule should also cover the call that declares `out var v`.
- [ ] Python (later): review and merge the open Python PRs [29](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/29) (Consolidate and Move Statement), [27](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/27) (Split and Join), and [33](https://github.com/RiktigRefactor/RiktigRefactor.Python/pull/33) (Chain), after checking them against the pages.

## New refactoring: Reorder Parameters

Changes the order of a function's parameters, and updates every call in the workspace.
Decided: each call site takes the first of these that applies, and either every edit is made or none is.

1. Reorder the arguments, when every pair whose relative order flips is [independent](correctness-and-refusal-principles.md#evaluation-order).
   Moving one argument past others flips it with each of them, not only with the one it swaps places with.
1. Keep the arguments in their written order and name them, in languages where named arguments are evaluated in written order (C#, Python).
   `M(A(), B())` becomes `M(a: A(), b: B())`.
1. Reorder anyway, when the caller passes `allowEvaluationOrderChanges` (default `false`), with a warning at each call whose order may change.
1. Refuse, reporting every blocking call, and suggest Extract Variable and `allowEvaluationOrderChanges`.

C++ gets no exemption for its unspecified argument order: real programs depend by accident on the order their compiler chose.
Dependent arguments are refused there without the option.

For now, two expressions that can both throw are never independent, even if they would throw the same type and message.
So `M(x.Name, y.Name)` is not reordered unless the tool proves that at least one of the reads cannot throw.

- [ ] Spec: say in the evaluation-order principle that an order the language leaves unspecified (C++ arguments, Go operands that are not calls) is still treated as something the program may depend on, so changing the written order needs independence or the option.
  Its present wording permits any reordering that keeps the set of allowed orders the same.
- [ ] Spec: write `refactorings/reorder-parameters.md`, with a safety argument, allow-list preconditions, and required edge cases.
  Cover at least:
  - when named arguments can't be used: expanded C# `params`, Python `*args` and positional-only parameters, overrides whose parameter names differ, C# expression trees;
  - implicit conversions, which run with their argument;
  - overloads and signature clashes, including parameters of the same type, where a missed call would still compile;
  - overrides and interface implementations, which must change together;
  - uses of the function as a value (method groups, delegates, function pointers, callbacks), which can't be reordered at the call;
  - optional and variadic parameters that must stay last, and Python defaults, which are evaluated in parameter order at `def` time;
  - caller information, and a warning when the function is public.
- [ ] Implement in C# and Python first, then C++, Java and TypeScript, which have no named arguments; Rust and Go once their repos exist.
  Tests record the evaluation trace of every call shape, with and without the option.
- [ ] Later, if refusals turn out to be common: extract blocking arguments to locals automatically, as an opt-in.

## C#: correctness review

- [ ] Generated code and source generators (beyond the existing refusals and the test that a rename changing generated output is refused).
- [ ] Whether every existing edge-case assertion really depends on its edge case.
- [ ] The scripts and workflows.

## C#: finding non-obvious cases systematically

The wrong-output bugs had the same shape: a name's spelling matters to the program, not just what it binds to.
The verifier only checks what names bind to, so it can't see these.

- [ ] Build a catalog of every construct where a name's text affects behavior, from the C# spec (search for "inferred", "name of", "simple name", string-valued attributes) and Roslyn's compiler (where lowering and emit read `Symbol.Name`).
  Each entry gets a case or a documented limitation.
  Keep the catalog in the repo.
- [ ] Widen the verifier from names to meaning: compare the `IOperation` trees of every changed member before and after, treating only the intended renames as equal.
  This would also replace the ad-hoc checks in the Rename and Extract IIFE verifiers.
- [ ] Add mutation checks: disable each verifier rule and precondition in turn and confirm some case fails.
- [ ] Prioritize fuzzing (below).

## C#: test harness

- [ ] A naive-rename program that overflows the stack kills the whole test host.
  Run case programs in a separate process, or with a thread of bounded stack size.

## C#: known false refusals and precision

- [ ] The implicit-name check still refuses spread, query, indexing, `await using`/`await foreach`, deconstruction, interpolation and `fixed` anywhere in the workspace.
  A precise version compares `GetForEachStatementInfo`, `GetAwaitExpressionInfo`, deconstruction and query info before and after, in `BindingVerifier`.

## Performance dashboard (Spec `perf/`)

- [ ] Fork these projects into `RiktigRefactor-Corpus` (cloud sessions can't fork) and change `repo` in each `perf/config.json`: `jbogard/MediatR` and `Radarr/Radarr` (C#), `cheeriojs/cheerio` and `date-fns/date-fns` (TypeScript), `jbeder/yaml-cpp` and `abseil/abseil-cpp` (C++), `hamcrest/JavaHamcrest` and `apache/lucene-solr` (Java), `python-pendulum/pendulum` (Python).
- [ ] Missing project: Python 100k (every large project tried has a name refusal in the workspace; see the Python `TODO.md`).
- [ ] Java: support Unicode escapes in Rename (a single escape anywhere in the workspace refuses every rename) and `module-info.java` (it crashes the analysis), or the Java benchmark has few projects to choose from.
- [ ] C++: Rename refuses a name that appears in a region that conditional compilation skips (`absl::Duration`), and abseil-cpp needs the 16 GB runner; reduce the memory use.
- [ ] Decide whether `testing-releases-and-telemetry.md` should say that FuzzTesting's corpus also holds the performance projects; today they are pinned in each language repo's `perf/config.json`.

## Not yet implemented (every language unless noted)

- [ ] Batch mode (`batch`, JSONL, snapshot semantics, conflict detection, combined re-binding check).
- [ ] MCP server (`riktig-cs mcp`, and the same per language).
- [ ] Language server, for the VS Code extension.
- [ ] `--commit-message` and `--commit` in C++, Java and TypeScript (done in C# and Python); `verify-commit` in every language; batch commits.
- [ ] `--range` selection and JSON request input in the C# CLI.
- [ ] `explain_refusal`.
- [ ] Skill (`SKILL.md`) and `llms.txt` for AI agents, per repo; they should carry the content of the Spec's `guidance.md`.
- [ ] NuGet publishing workflow (needs an API key secret), reserving the `RiktigRefactor.*` prefix on NuGet; equivalent publishing for the other languages.
- [ ] Release automation: an AI reads the commit history and creates a draft release whose notes list new refusal codes; a person approves or edits it.
  Documented in the Spec's `testing-releases-and-telemetry.md`, not built.
- [ ] Opt-in telemetry and AI-assisted issue reporting.

## Testing infrastructure

- [ ] Fuzzing: pick open-source corpus projects, random selections and names, nightly job, reduce failures to test cases.
  Fuzz every refactoring; round-trip Make Method Static and its inverse (Spec `testing-releases-and-telemetry.md`).
- [ ] Differential execution against corpus projects' own test suites.
- [ ] Spec-coverage report: which language-spec sections have no tests.
- [ ] Batch-mode test cases (overlap, collision, swap, nested selection, order independence).
- [ ] Define the fuzzing threshold for promoting a release.
- [ ] Shared per-language list of spec section numbers, so citations can be checked mechanically.
- [ ] Fast test tier: the full suites take about 3.5 minutes (C#) and 7 minutes (Python) and `build-and-test` needs `mise`, which cloud sessions lack.
  Document filtered runs and a no-mise recipe in each AGENTS.md.

## Other languages and repos

- [ ] RiktigRefactor.Python (org repo now attaches fine): choose libraries (e.g. LibCST plus a scope analyzer); implement the remaining refactorings.
- [ ] RiktigRefactor.Rust and .Go: create repos (see decisions); implement Rename, Extract IIFE, Make Method Static, Move Static Member, Move Static Method to Instance Method, and Extract Object from Arguments.
- [ ] RiktigRefactor.VSCode: thin client over each language server; code actions, disabled actions with reasons, refactor preview, "Riktig Rename" command.
- [ ] Add the Dependabot auto-merge workflow (already in CSharp, Spec and TypeScript) to VSCode and Python once each has CI.
  It must merge only after the required checks pass.
- [ ] Cloud-session network access: `github.com` file downloads through the proxy are untested.

## Planned features (documented as limitations)

- [ ] Support older language versions, for recovering legacy code: Python before 3.5, and older versions of the languages other than Python.
- [ ] Conditional compilation (`#if`, C++ preprocessor), on request.
- [ ] Refactorings that remove `return`/`break`/`continue`/`await` from a selection, so Extract IIFE can proceed.

## Process and tooling

- [ ] Brief agents with the spec as the source of truth over the brief, and have the spec sections for a language exist before starting its implementation (TypeScript needed about 5 rework commits for this).
  For a new cross-language flag, settle exit statuses, trailer grammar and per-refactoring templates in the spec first (the `--commit` work left these open).
- [ ] Write a skill for the test-case format, including regenerating expected output with `RIKTIG_WRITE_EXPECTED=1`.
  Note that `./tidy-code` deletes unused private methods (IDE0051) and drops `this.` on methods.
- [ ] Write a "cloud .NET setup" skill (or add to the CSharp AGENTS.md): `dotnet-install.sh --channel 11.0`, then `--channel 10.0 --runtime dotnet`; run `dotnet build` and `dotnet test` directly when mise is absent.
- [ ] Skills to write: `cpp-libtooling` (relative file names, null-terminated lexer buffer, `-fno-rtti`), `maven-projects`, `node-projects`/`typescript`, `spec-authoring` (style and link check), `cloud-session-pr` (the `gh api` pull request recipe, one clone at a time with a generous timeout), a local lychee link-check recipe, testing code that shells out to git (temp repo, local config, hooks), adding a CLI flag across many refactorings.
- [ ] Put the link-check command and the CI-log reading trick (unauthenticated `curl` of the jobs logs API) in the AGENTS.md files.
- [ ] Project-level default license (MIT) so new-repo-setup doesn't ask.
- [ ] Java repo: `* -text` plus `*.cmd eol=crlf` causes dirty-file noise; set `mvnw.cmd text eol=crlf`.
  One leftover stash entry in the local clone holds only line endings.
- [ ] Keep the shared skills in sync across repos (submodule or sync script) instead of copies.
- [ ] Update the arlos-commit-notation skill to list this project's extension intentions and dependency-update prefixes.
- [ ] Template repo (location unknown): fix `- r` to `^ r` in its Dependabot config, and re-check its AGENTS.md for a repo `todo.md` pointer and a "Cloud sessions" section.
- [ ] Add an "adopt conventions" skill or script for setting up new repos.
- [ ] When RiktigRefactor.VSCode gets an AGENTS.md, add the "Cloud sessions" section and point it at this doc.
