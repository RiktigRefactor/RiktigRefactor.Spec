# To do

The only cross-repo to-do list: open decisions and remaining work, across all repos.
Each repo's own `TODO.md` holds that repo's remaining work.

## Decisions needed

Specification:

- [ ] Exit status when `--commit` applies the edits but makes no commit (`commit-failed`): the spec says only non-zero; C# uses 3, Python 2.
- [ ] The grammar of the `Refactor:` trailer for every refactoring, whether it uses qualified names, and whether `commit.trailer` holds only that trailer (C# and Python put both in it).
  Settle it together with `verify-commit`.
- [ ] Whether turning off the commit prefix needs a setting (no tool has one).
- [ ] Whether Python must include `commit` in every successful result, as the spec says, or only with `--commit-message` or `--commit`, as it does.
- [ ] Whether to unstage the edited files after a failed commit (Python leaves them staged).
- [ ] How C++ Extract IIFE returns variables that are declared in the selection and used after it, which the spec refuses for now in C++, Rust and Go.
- [ ] Whether [testing-releases-and-telemetry.md](testing-releases-and-telemetry.md) should say that FuzzTesting's corpus also holds the performance projects, which each language repo's `perf/config.json` pins today.
- [ ] A move destination is a qualified name in the language's own syntax, not a location: confirm.

Language repos:

- [ ] Python: whether to keep assuming that a name computed at run time does not reach a module global through a module object ([its limitations](https://github.com/RiktigRefactor/RiktigRefactor.Python/blob/main/docs/limitations.md#module-objects-from-strings)).
- [ ] TypeScript: whether `visible-outside-workspace` stays as broad as anything that outside code reaches by type from an export; recommended: yes, it only warns.
- [ ] Java: whether changing a computed `serialVersionUID` stays a refusal or becomes a documented limitation; recommended: stay a refusal, since it changes what can be deserialized.
- [ ] Python 2: whether to support selections at module level; `execfile` with separate locals is the obstacle.
- [ ] Python 2: whether `sys.exc_info` should refuse Extract Method and Extract Variable in the whole workspace, as in the Python tool; Python 2.7 code uses it much more.
- [ ] C#: whether the *Mutations* workflow runs on a schedule or stays manual.
- [ ] C#: how a standalone tool loads a solution: `MSBuildLocator` with the repo's SDK, or `dotnet msbuild` for sources, references and defines.
- [ ] Java: move from JDK 25 to JDK 27, which raises the Java that users need; Microsoft, whose build `.mise.toml` uses, ships no JDK 27.

Organization:

- [ ] Create `RiktigRefactor.Rust` and `RiktigRefactor.Go` in the org (cloud sessions can't create repos).
- [ ] Brand images: review them, upload `avatar.png` as the org's picture and `social-preview.png` as the repos' social previews, and decide where the files and `banner.png` go.
- [ ] The 🟡 legend differs per repo ("experimental" in C# and Python, "prototype" in the others); whether to unify it.
  The C# `docs/` pages and tool help say "may change behavior" without "of your program".
- [ ] Whether to give auto-merge a GitHub App or personal token with the `workflows` permission.
  `GITHUB_TOKEN` cannot merge a pull request that changes a workflow file that `main` has changed since the branch was made.
- [ ] Where the template repo is; it isn't in the org, and its Dependabot config, AGENTS.md and link checking need updates.

## Spec work

- [ ] Commit subject templates for the refactorings without a page, such as Remove Unused Import / Using and Introduce Guard Clause, and one for a batch.
- [ ] Pages for the refactorings that tools have and the spec does not: Inline Variable, Remove Dead Assignment, Introduce Guard Clause, Remove Unused Import / Using / Include, Move to Module, Move to Module Level, Extract Generator.
- [ ] Map the habit-hooks smells to refactorings in [when-and-why.md](refactorings/when-and-why.md), once their catalog is known.
- [ ] Check which blind spots, cheating-audit and safety-net items (BS, CH, FZ, MA) in [reviews/2026-12-03.md](reviews/2026-12-03.md) are still open.

## Implement in the language repos

Every language unless noted.
What is named is what is missing on `main`.

Writing files, requests and the MCP server:

- [ ] [Writing files](library-cli-mcp-and-editor-interfaces.md#writing-files), Python 2: never write through a link out of the workspace, and check every file before writing any.
- [ ] [Writing files](library-cli-mcp-and-editor-interfaces.md#writing-files): refuse to edit a file with several names on disk (hard links): Java, TypeScript, C++, Python, Python 2.
- [ ] Projects that [share a file through links](library-cli-mcp-and-editor-interfaces.md#writing-files): check that Java, C++, Python and Python 2 treat it as one file.
- [ ] [MCP server](library-cli-mcp-and-editor-interfaces.md#mcp), with `explain_refusal`, and `explain-refusal` on the command line: Python 2.
- [ ] Say in the MCP tool descriptions that a call [may run the workspace's build](library-cli-mcp-and-editor-interfaces.md#descriptions): C#, Java.
- [ ] The [`request` command](library-cli-mcp-and-editor-interfaces.md#cli), which takes a JSON request: Java, TypeScript, C++, Python, Python 2.
- [ ] Report a file outside the workspace, or a position outside its file, as a [mistake in the request](library-cli-mcp-and-editor-interfaces.md#mistakes-in-a-request): C++ (positions, `invalid-location`), Python 2.

From the decisions:

- [ ] Python: refuse [names that frameworks look up](correctness-and-refusal-principles.md#members-with-a-role), such as `setup`, `upgrade` and `includeme`, and names in `setup.cfg` entry points and Poetry's script table.
- [ ] The [`experimental` option](correctness-and-refusal-principles.md#experimental-refactorings), checked in the library, and the warning [`visible-outside-workspace`](correctness-and-refusal-principles.md#visible-outside-the-workspace): Python 2.
  The opt-in covers every refactoring there, Rename too.
  Set `"experimental": true` in `perf/config.json` in the same commit, or the nightly benchmark fails.
- [ ] Java: warn `visible-outside-workspace` for a package-private declaration when [files of its package are outside the workspace](correctness-and-refusal-principles.md#visible-outside-the-workspace).
- [ ] [`additionalOccurrences`](request-and-result-protocol.md#several-locations), with its [flags](library-cli-mcp-and-editor-interfaces.md#several-locations) and [labeled markers](test-case-format.md#labeled-markers): TypeScript, C++, Python 2 (Extract Variable); C# for Extract Variable, and for occurrences in other files in Extract Constant.
- [ ] [`llms.txt`](ai-agent-support.md#llmstxt), and the table of [when-and-why.md](refactorings/when-and-why.md#by-goal) in `SKILL.md`: Python 2.
- [ ] Prereleases as `-ci.N` in the npm packages, tags and update checks that still use `-main.N` (C#, Python, TypeScript, C++).
  Switch right after a version bump, because `-ci.9` sorts before `-main.8` of the same version.
- [ ] Python: stop refusing for the [identity of equal literals](limitations.md#object-identity-of-equal-literals) or for [when the runtime frees an object](limitations.md#when-the-runtime-frees-an-object): integers outside -5 to 256 in Unroll Loop and Inline Function, and a literal inside an expression of literals in Extract Constant.
- [ ] Python: accept recorded text that spans lines inside a string (Consolidate, Move Statement into Branches, Split, Join), and a one-line branch that gets no copy (Move Statement into Branches).

Shared rules, to audit in every refactoring:

- [ ] [`input-has-errors`](correctness-and-refusal-principles.md#a-workspace-that-compiles): C++ uses `workspace-does-not-compile`; check that TypeScript refuses a file that does not parse.
- [ ] C++: an edit must be right in [every translation unit](correctness-and-refusal-principles.md#code-that-is-compiled-more-than-once) that includes a header.
- [ ] C++: Rename edits a header that says `DO NOT EDIT`; refuse, as [the limitations](limitations.md#files-that-the-build-writes) say.
- [ ] Refuse a conflict that a page predicts with a code of the language's own, not `internal-verification-failed`: C++, Python 2.
- [ ] Succeed with the warning `comment-lost`, instead of refusing, when a comment or documentation would be lost: Python 2.
- [ ] Refuse detected access by name, and warn instead only in Rename with `allowDynamicAccess`: C++, Python 2.
- [ ] Follow the rules on [caller information](correctness-and-refusal-principles.md#caller-information), [moving and copying statements](correctness-and-refusal-principles.md#moving-and-copying-statements), [members with a role](correctness-and-refusal-principles.md#members-with-a-role) and [new names](correctness-and-refusal-principles.md#new-names): C++, Python 2.
- [ ] C++: proceed with [`allowCallerInfoChanges`](correctness-and-refusal-principles.md#caller-information), with a warning; `__PRETTY_FUNCTION__` and `std::source_location` are still refused.
- [ ] Python: stop refusing code that only lists members (`dir`, `vars`, `globals()`, `inspect.getmembers`) in Extract Constant and Extract Object from Arguments, and `dir` in Convert to Instance Method.
- [ ] Python: stop refusing `inspect.signature(f)` in Replace Parameter with Value and Extract Object from Arguments.

Features:

- [ ] Batch mode, and with it the MCP `batch` tool, in every language but Python.
- [ ] `--commit-message` in C++ and TypeScript; `--commit` in C++, Java and TypeScript; `verify-commit` everywhere; batch commits.
- [ ] Reorder Parameters in C++, Java and TypeScript.
- [ ] Consolidate Duplicate Conditional Fragments, Move Statement into Branches, Split And-Condition, Join Nested Ifs and Chain Exclusive Ifs in C++, Java and TypeScript.
- [ ] Python: module-qualified names in commit subjects.
- [ ] Opt-in telemetry and AI-assisted issue reporting.
- [ ] Rust and Go, once their repos exist: Rename, Extract IIFE, Make Method Static, Move Static Member, Convert Static Method to Instance Method, Extract Object from Arguments, and Reorder Parameters.

## Per-language gaps

C#:

- [ ] Extract IIFE: accept a captured outer variable that is never written, selections in switch sections and top-level statements, and struct `this`; warn about trivia.
- [ ] A workspace that is not restored is refused; consider restoring it automatically.
- [ ] The implicit-name check refuses spread, query, indexing, `await using`, `await foreach`, deconstruction, interpolation and `fixed` anywhere in the workspace.
  A precise one compares `GetForEachStatementInfo`, `GetAwaitExpressionInfo`, deconstruction and query info before and after, in `BindingVerifier`.
- [ ] `Refactor-Tool` reads `0.0.0-ci.N` on untagged builds (MinVer).
- [ ] The command classes take a `describe` delegate across 17 commands; consider a table-driven registry.

C++:

- [ ] Check that the Release workflow passes with LLVM 23.1.7 (`50de6d0` or later); until it has cached LLVM, the macOS pull request and Build and Test jobs skip the build and tests.
  If a macOS arm64 job gets no runner, re-run the failed jobs.
- [ ] Extract IIFE refuses anything inside a template.
- [ ] Rename refuses a name that appears in a region that conditional compilation skips (`absl::Duration`), and abseil-cpp needs the 16 GB runner; reduce the memory use.

Java:

- [ ] Learn the class path by [running the project's Maven or Gradle build](correctness-and-refusal-principles.md#opening-a-workspace-may-run-its-build) (in progress on `agent/java-build`).
  Until it lands, the workspace is a directory of `.java` files compiled against the JDK, and code that imports any library, even JUnit, is refused.
- [ ] Support several `module-info.java` files in one workspace, which give `input-has-errors`.
- [ ] Support the option `allowFewerEvaluations` of Extract Variable.
- [ ] Rename records together, and labels.

TypeScript:

- [ ] TypeScript is pinned to 6.0.3 because 7.x has no classic compiler API, and Dependabot ignores majors; revisit when 7.x has one.
- [ ] `workspaceRoot` in a result uses `/` on Windows; the protocol asks for the OS's native form.
- [ ] Rename, moves and changed signatures miss uses in files that the given tsconfig does not list, such as tests with a tsconfig of their own; only `visible-outside-workspace` warns.
- [ ] Decorator-metadata selections; `using` is untested; Node 22 or 26 LTS (`engines` says 22 or later).

## C#: correctness review

- [ ] Generated code and source generators, beyond the existing refusals and the test that a rename changing generated output is refused.
- [ ] Whether every edge-case assertion really depends on its edge case.
- [ ] The scripts and workflows.
- [ ] A catalog, in the repo, of every construct where the text of a name affects behavior, from the C# spec ("inferred", "name of", "simple name", string-valued attributes) and from where Roslyn's lowering and emit read `Symbol.Name`.
  Each entry gets a case or a documented limitation.
- [ ] Compare the `IOperation` trees of every changed member before and after, treating only the intended renames as equal, in place of the ad-hoc checks in the Rename and Extract IIFE verifiers.
- [ ] Disable each verifier rule and precondition in turn, and confirm that some case fails.
- [ ] Run case programs in a separate process or on a thread of bounded stack size: one that overflows the stack kills the test host.

## Testing infrastructure

- [ ] VSCode: run the extension in VS Code against a real server (not done since `vscode-languageclient` 12), add `npm run package` to CI, and add the LICENSE file that `package.json` implies.
- [ ] C#: give `npm-publish.yml` a `concurrency` group; overlapping runs can leave the npm `next` tag on an older prerelease.
- [ ] Check that CI is green on `main` in every language repo.
- [ ] Fuzzing: the nightly run covers riktig-py over the Python corpus, and local runs cover C# and Python.
  Check that the nightly run passes; it needs the `CORPUS_TOKEN` secret.
  Add the other languages, with TypeScript and Java local runs and C# corpus entries, and reduce failures to test cases.
  Count, for each refactoring on a release commit, the applications, projects and breakages that the [threshold](testing-releases-and-telemetry.md#releases) needs.
  Round-trip Make Method Static and its inverse for [the forms that the inverse accepts](testing-releases-and-telemetry.md#fuzzing).
- [ ] Differential execution against the corpus projects' own test suites.
- [ ] Spec-coverage report: which sections of the language specification have no tests, from a shared list of section numbers per language so that citations can be checked.
- [ ] Batch-mode test cases (overlap, collision, swap, nested selection, order independence).
- [ ] Document filtered test runs in the TypeScript, Java and C++ AGENTS.md, and a recipe without `mise` in each repo.

## Performance dashboard (`perf/`)

- [ ] Fork these projects into `RiktigRefactor-Corpus` (cloud sessions can't fork) and change `repo` in each `perf/config.json`: `jbogard/MediatR` and `Radarr/Radarr` (C#), `cheeriojs/cheerio` and `date-fns/date-fns` (TypeScript), `jbeder/yaml-cpp` and `abseil/abseil-cpp` (C++), `hamcrest/JavaHamcrest` and `apache/lucene-solr` (Java), `python-pendulum/pendulum` (Python).
- [ ] Python: a project of 100,000 lines; every one tried refuses the rename (see the Python `TODO.md`).

## CI performance

Measured 2026-12-24.

- [ ] TypeScript: move Build and Test from `ubuntu-slim` to `ubuntu-latest`; on one commit `./build-and-test` took 547 s on slim and 232 s in Publish on `ubuntu-latest`, and slim has hit its 15-minute limit.
- [ ] Python: run pytest in parallel with `pytest-xdist` (locally, `-n 4` took 245 s instead of 467 s).
- [ ] Every repo: stop running Build and Test twice for one commit (`push` and `pull_request`), and cancel superseded runs on branches other than `main`.
  A cancelled check does not count as passed in Dependabot auto-merge.
- [ ] C++: key the static LLVM cache on the LLVM version and fetch script, not all of `.mise.toml`.
- [ ] C++: run `clang-tidy` in parallel (`run-clang-tidy`), and try a compiler cache.
- [ ] Every repo: set `timeout-minutes` on the jobs that lack it.
- [ ] C#, Java and TypeScript: publish without running `build-and-test` again after Build and Test passed on the same commit.
- [ ] Fix the flaky TypeScript update-check tests.

## Releases

- [ ] Publishing: reserve the `RiktigRefactor.*` prefix on NuGet; turn on PyPI publishing for Python; publish Java to Maven Central.
- [ ] Release automation as [the spec describes](testing-releases-and-telemetry.md#releases): an AI drafts the release and its notes, and a person approves it.

## Dependabot auto-merge

- [ ] Check that a Dependabot pull request in Spec, Python, Python2, FuzzTesting and `.github` merges by itself.
- [ ] A Dependabot pull request that someone else pushed to, or had rebased by comment, is not merged automatically, because the checks run as that person: merge it by hand, or comment `@dependabot recreate`.
- [ ] An update of the .NET SDK in `global.json` fails in CI until `.mise.toml` and `mise.lock` have the same version (C#, C++, FuzzTesting); update them by hand, or stop Dependabot from proposing it.

## Planned features (documented as limitations)

- [ ] Older language versions, for recovering legacy code: Python before 3.5, and older versions of the other languages.
- [ ] Conditional compilation (`#if`, C++ preprocessor), on request.
- [ ] Refactorings that remove `return`, `break`, `continue` or `await` from a selection, so that Extract IIFE can proceed.
- [ ] Reorder Parameters: extract blocking arguments to locals, as an opt-in, if refusals turn out to be common.
- [ ] Refactorings that [when-and-why.md](refactorings/when-and-why.md#what-the-tools-cannot-do-yet) says are missing:
  - Extract Interface, dependency injection, and replacing a global with a parameter.
  - Moving types and instance state, extracting a class or module, a forwarding stub for gradual migration, and narrowing visibility.
  - Near-duplicates and fragments; Replace Duplicate Method handles only whole identical methods.
  - Large classes, switch statements, primitive obsession and shotgun surgery.

## Process and tooling

- [ ] Delete the leftover branch `tmp-dotnet-windows` in RiktigRefactor.Python (cloud sessions get HTTP 403).
- [ ] Skills to write: the test-case format, with `RIKTIG_WRITE_EXPECTED=1` and what `./tidy-code` deletes; cloud .NET setup without `mise`; `cpp-libtooling`; `maven-projects`; `node-projects`; `spec-authoring`, with a link check; `cloud-session-pr`; testing code that calls git; adding a CLI flag to many refactorings; adopting the conventions in a new repo.
- [ ] Put the link-check command, and how to read CI logs without signing in, in the AGENTS.md files.
- [ ] A default license (MIT) for the project, so that new-repo-setup doesn't ask.
- [ ] Keep the shared skills in sync across repos with a submodule or a script, instead of copies.
- [ ] Add this project's extension intentions, dependency-update prefixes and a prefix for doc-only commits to the arlos-commit-notation skill.
