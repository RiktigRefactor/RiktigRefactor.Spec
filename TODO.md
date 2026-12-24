# To do

The only cross-repo to-do list: open decisions and remaining work, across all repos.
Each repo's own `TODO.md` holds that repo's remaining work.

## Decisions needed

- [ ] Rust and Go repos: create `RiktigRefactor.Rust` and `RiktigRefactor.Go` in the org (cloud sessions can't create repos), then attach them.
- [ ] Spec design choices to review: a move destination is a qualified name in the language's own syntax (not a cursor location); the tool warns, not refuses, when a changed method is public.
- [ ] Usage limit: parallel opus agents hit the 5-hour limit once (resets 4:30am PT).
  Decide how many to run at once.
- [ ] Brand images: review them, then upload `avatar.png` as the org profile picture and `social-preview.png` as repo social previews; decide where to commit the files and `banner.png`.
- [ ] Subagent push/PR was denied by the permission check on 2026-12-02 ("Undermining Oversight"); a draft-only subagent was allowed.
  Pushing to main from subagents worked on 2026-12-11 (C#, Python); find out what triggered the earlier denial.
  On 2026-12-23 it denied spawning the C# and Python agents with push rights, while C++, TypeScript, Java and Spec agents started.
- [ ] Java: static initialization that only creates empty JDK collections or small arrays is treated as free of effects; confirm, or require a constant as Move Static Member's safety argument says.
- [ ] TypeScript: types are trusted for primitives even when a value passes through `any` (documented limitation); confirm.
- [ ] README 🟡 legend wording differs per repo ("experimental" in C# and Python, "prototype" in the others); decide whether to unify.
  The C# `docs/` pages and tool help still say "may change behavior" without "of your program".

## Review of 2026-12-03

- [ ] Check which of the unticked findings in [reviews/2026-12-03.md](reviews/2026-12-03.md) are still open, such as PY-1, PY-2, PY-4, PY-6, CS-3, CS-4, CS-12 and the C++ ones.
- [ ] `make-method-static.md` counts `this` as provably non-null, which is false in TypeScript when the enclosing method is used detached (TS2-9).

## Consistency of the Spec docs

Findings, by ID, are in [reviews/2026-12-22-spec-docs-consistency.md](reviews/2026-12-22-spec-docs-consistency.md).

Needs the owner's decision:

- [ ] D9, D10: whether literal identity and delayed finalizers are limitations everywhere.
- [ ] D11: warn or refuse for a function visible outside the workspace (also under "Decisions needed").
- [ ] D15: whether the experimental gate covers MCP and the library, and whether the core set covers every language.
- [ ] D19: prerelease versions as `-ci.N` or `-main.N`.
- [ ] D22: how a request gives several locations, in JSON, on the command line and as test markers.
  The tools differ: Python has `--also` and `--keep NAME`, C# `--also` and `--keep-at`, TypeScript `--keep NAME`, Java and C++ `--duplicate-at`.
- [ ] D23: rename Extract Constant's `name` to `newName`, which breaks callers of all five tools, or keep it.
- [ ] D26: limit the Make Static round trip, or widen Convert to Instance Method.
- [ ] D27: whether the VS Code extension is planned.

## Dependabot auto-merge

- [ ] Check that the first Dependabot pull request in Spec, Python, Python2, FuzzTesting and `.github` since auto-merge was added or changed merges by itself.
- [ ] Owner: decide whether to give auto-merge a GitHub App or personal token with the `workflows` permission.
  `GITHUB_TOKEN` cannot merge a pull request that changes a workflow file that `main` has changed since the branch was made.
- [ ] Auto-merge skips a Dependabot branch that someone else has pushed to, or had rebased by comment, because the checks then run as that person.
  Merge such a pull request by hand, or comment `@dependabot recreate`.
- [ ] A Dependabot update of the .NET SDK in `global.json` fails in CI until `.mise.toml` and `mise.lock` have the same version (C#, C++, FuzzTesting); update both by hand, or stop Dependabot from proposing it.

## `--commit` follow-ups (Spec `commit-message-generation.md`; done in C# and Python on 2026-12-11)

- [ ] Exit status for `commit-failed`: the spec says only non-zero.
  C# uses 3, Python uses 2.
  Pick one and spec it (also how it sits with `status: success` in the JSON).
- [ ] Spec the `Refactor:` trailer grammar for every refactoring (only rename has an example) and whether it uses qualified names; settle together with `verify-commit`.
  Decide whether `commit.trailer` holds only `Refactor:` (C# and Python currently put both trailers in it).
- [ ] Add subject templates to `commit-message-generation.md` for the refactorings it doesn't list, such as Remove Unused Import / Using and Introduce Guard Clause, and one for a batch.
  Consider a descriptor field so new refactorings must supply one.
- [ ] Spec: whether the prefix on/off setting needs a mechanism (neither tool has one).
- [ ] Spec says every successful result includes `commit`; Python only emits it with `--commit-message` or `--commit`.
  Decide and align.
- [ ] Decide the commit prefix for doc-only commits: the Spec commits used `. D`, and the guidance draft used `@ D` for the guidance page and `. d` for the README link.
  The skill suggests `.`.
- [ ] Python leaves the edited files staged after a failed commit; decide whether to unstage.
- [ ] Python: names in subjects aren't module-qualified.
- [ ] `Refactor-Tool` version reads `0.0.0-ci.N` on untagged C# builds (MinVer).
- [ ] C# command classes take a `describe` delegate across 17 commands; consider a table-driven registry.

## Guidance on when and why

- [ ] Write guidance for people and agents on when and why to use each refactoring, and open a pull request for it (with `gh api`; `gh pr create` is blocked).
  A draft was on the branch `guidance-when-and-why`, which isn't on the remote; recover it or rewrite it.
- [ ] Decide whether the guidance assumes the CLI or the MCP tools.
- [ ] Map the habit-hooks smell catalog to refactorings by name once the catalog is known.
- [ ] Spec gaps that drafting the guidance exposed, for the roadmap:
  - Inline Variable and Remove Dead Assignment (named in specs as follow-ups, but without a page in `refactorings/`).
  - Globals and mocks: extract interface, dependency injection, replace global with parameter.
  - Modularity: moving types and instance state, extract class or module, forwarding stub for gradual migration, narrowing visibility; the tool edits every file in the workspace, including other teams' files.
  - Near-duplicates and fragments (Replace Duplicate Method handles only whole identical methods).
  - Large class, switch statements, primitive obsession, shotgun surgery.

## Pending pull requests and branches

- [ ] Lychee link checking: the template repo isn't in the org (no repo has `is_template`): ask where it lives.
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
  The spec refuses the latter in C++, Rust and Go for now; decide how to return them, and spec it.
- [ ] Spec-coverage report.

Java:

- [ ] Read the classpath from Maven/Gradle (workspace is currently a directory of `.java` files compiled against the JDK).
- [ ] Renaming records together, labels.
  Move from JDK 25 to JDK 27: it raises the Java that users need, and Microsoft, whose build `.mise.toml` uses, ships no JDK 27.

TypeScript:

- [ ] TypeScript is pinned to 6.0.3 because 7.x has no classic compiler API; Dependabot ignores majors.
  Revisit when a 7.x API exists.
- [ ] Decorator-metadata selections; `using` untested; Node 22 vs 24 LTS.
  Values reaching a renamed property through `any` or `as` aren't detected (documented limitation).

## New refactorings on `if` statements

Consolidate Duplicate Conditional Fragments, Move Statement into Branches, Split And-Condition, Join Nested Ifs, and Chain Exclusive Ifs.

- [ ] Spec points found while implementing Python:
  - Consolidate, Move, Split and Join: refusing recorded source text that spans lines is unnecessary in Python, where lines inside a string are never re-indented.
  - Move Statement into Branches: refusing a one-line branch that gets no copy, such as `if a: return None`, is unnecessary in Python.
  - Split And-Condition: the safety argument about truth tests holds from CPython 3.7; 3.5 and 3.6 may test an operand twice, and the Python tool refuses there.

## New refactoring: Reorder Parameters

- [ ] Implement Reorder Parameters in C++, Java and TypeScript; Rust and Go once their repos exist.
- [ ] Spec, Reorder Parameters: say that a read of a local that may be unbound is not independent, that `*args` and `**kwargs` are listed in `parameters` without stars, that a type comment for the signature is refused, and that the order in which Python frees arguments is a limitation.
- [ ] Spec: say what happens to arguments that are already named (C# leaves them in place when the call stays valid), and to by-reference arguments beside an `await` (C# does not name them, and refuses without `allowEvaluationOrderChanges`).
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
- [ ] Java: support several `module-info.java` files in one workspace (they give `input-has-errors`), or the Java benchmark has fewer projects to choose from.
- [ ] C++: Rename refuses a name that appears in a region that conditional compilation skips (`absl::Duration`), and abseil-cpp needs the 16 GB runner; reduce the memory use.
- [ ] Decide whether `testing-releases-and-telemetry.md` should say that FuzzTesting's corpus also holds the performance projects; today they are pinned in each language repo's `perf/config.json`.

## Not yet implemented (every language unless noted)

- [ ] Language repos: refuse a conflict a page predicts with a code of the language's own, not `internal-verification-failed` (audit every refactoring).
- [ ] Language repos but C#: succeed with the warning `comment-lost`, instead of refusing, when a comment or documentation would be lost.
- [ ] Language repos: refuse detected access by name, and warn instead only in Rename with `allowDynamicAccess`.
- [ ] Language repos: follow the shared rules on [caller information](correctness-and-refusal-principles.md#caller-information), [moving and copying statements](correctness-and-refusal-principles.md#moving-and-copying-statements), [members with a role](correctness-and-refusal-principles.md#members-with-a-role) and [new names](correctness-and-refusal-principles.md#new-names), which refuse more than some pages did (audit every refactoring).
- [ ] Python: stop refusing code that only lists members (`dir`, `vars`, `globals()`, `inspect.getmembers`) in Extract Constant and Extract Object from Arguments, and `dir` in Convert to Instance Method.
- [ ] Python and TypeScript: stop refusing `inspect.signature(f)` and `f.length` in Replace Parameter with Value and Extract Object from Arguments.
- [ ] Move Static Member: refuse a member's own initializer that is not a constant.
  Python accepts list, set and dict displays.
- [ ] C++ Unroll Loop: refuse a body with a lambda.
- [ ] C++ Inline Function: check that a `noexcept` function whose expression can throw is refused; the code has no check for it.
- [ ] C++ Move Static Member: refuse a value built through a user-defined conversion, or a constructor run as a conversion, even at compile time.
  The tool accepts any `constexpr`.
- [ ] Language repos: Extract Constant accepts a slice of a mutable literal only in the forms that copy.
- [ ] Batch mode, in every language but Python (`batch`, JSONL, snapshot semantics, conflict detection, combined re-binding check).
- [ ] MCP server (`riktig-cs mcp`, and the same per language).
- [ ] Language server, for the VS Code extension.
- [ ] `--commit-message` in C++ and TypeScript (done in C#, Python and Java); `--commit` in C++, Java and TypeScript; `verify-commit` in every language; batch commits.
- [ ] `--range` selection and JSON request input in the C# CLI.
- [ ] `explain_refusal`.
- [ ] `llms.txt` for AI agents, per repo; it and each `SKILL.md` should carry the [guidance on when and why](#guidance-on-when-and-why).
- [ ] Publishing: reserve the `RiktigRefactor.*` prefix on NuGet; turn on PyPI publishing for Python; publish Java to Maven Central.
- [ ] Release automation: an AI reads the commit history and creates a draft release whose notes list new refusal codes; a person approves or edits it.
  Documented in the Spec's `testing-releases-and-telemetry.md`, not built.
- [ ] Opt-in telemetry and AI-assisted issue reporting.

## Testing infrastructure

- [ ] Check CI is green on `main` in every language repo.
- [ ] Fuzzing: pick open-source corpus projects, random selections and names, nightly job, reduce failures to test cases.
  Fuzz every refactoring; round-trip Make Method Static and its inverse (Spec `testing-releases-and-telemetry.md`).
- [ ] Differential execution against corpus projects' own test suites.
- [ ] Spec-coverage report: which language-spec sections have no tests.
- [ ] Batch-mode test cases (overlap, collision, swap, nested selection, order independence).
- [ ] Define the fuzzing threshold for promoting a release.
- [ ] Shared per-language list of spec section numbers, so citations can be checked mechanically.
- [ ] Fast test tier: the full suites take about 5 minutes (C#) and 12 minutes (Python) and `build-and-test` needs `mise`, which cloud sessions lack.
  Document filtered runs in the TypeScript, Java and C++ AGENTS.md (C# and Python have it), and a no-mise recipe in each.

## Other languages and repos

- [ ] RiktigRefactor.Rust and .Go: create repos (see decisions); implement Rename, Extract IIFE, Make Method Static, Move Static Member, Convert Static Method to Instance Method, and Extract Object from Arguments.
- [ ] RiktigRefactor.VSCode: thin client over each language server; code actions, disabled actions with reasons, refactor preview, "Riktig Rename" command.
- [ ] Cloud-session network access: `github.com` file downloads through the proxy are untested.

## Planned features (documented as limitations)

- [ ] Support older language versions, for recovering legacy code: Python before 3.5, and older versions of the languages other than Python.
- [ ] Conditional compilation (`#if`, C++ preprocessor), on request.
- [ ] Refactorings that remove `return`/`break`/`continue`/`await` from a selection, so Extract IIFE can proceed (`return` only when the selection is not the function's tail).

## Process and tooling

- [ ] Brief agents with the spec as the source of truth over the brief, and have the spec sections for a language exist before starting its implementation (TypeScript needed about 5 rework commits for this).
  For a new cross-language flag, settle exit statuses, trailer grammar and per-refactoring templates in the spec first (the `--commit` work left these open).
- [ ] Write a skill for the test-case format, including regenerating expected output with `RIKTIG_WRITE_EXPECTED=1`.
  Note that `./tidy-code` deletes unused private methods (IDE0051) and drops `this.` on methods.
- [ ] Write a "cloud .NET setup" skill (or add to the CSharp AGENTS.md): `dotnet-install.sh --channel 11.0`, then `--channel 10.0 --runtime dotnet`; run `dotnet build` and `dotnet test` directly when mise is absent.
- [ ] Skills to write: `cpp-libtooling` (relative file names, null-terminated lexer buffer, `-fno-rtti`), `maven-projects`, `node-projects`/`typescript`, `spec-authoring` (style and link check), `cloud-session-pr` (the `gh api` pull request recipe, one clone at a time with a generous timeout), a local lychee link-check recipe, testing code that shells out to git (temp repo, local config, hooks), adding a CLI flag across many refactorings.
- [ ] Put the link-check command and the CI-log reading trick (unauthenticated `curl` of the jobs logs API) in the AGENTS.md files.
- [ ] Project-level default license (MIT) so new-repo-setup doesn't ask.
- [ ] Keep the shared skills in sync across repos (submodule or sync script) instead of copies.
- [ ] Update the arlos-commit-notation skill to list this project's extension intentions and dependency-update prefixes.
- [ ] Template repo (location unknown): fix `- r` to `^ r` in its Dependabot config, and re-check its AGENTS.md for a repo `todo.md` pointer and a "Cloud sessions" section.
- [ ] Add an "adopt conventions" skill or script for setting up new repos.
- [ ] Add the "Cloud sessions" section to the RiktigRefactor.VSCode AGENTS.md and point it at this doc.
