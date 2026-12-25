# Process

## Language specification review

Each language repo maintains a checklist of language-spec sections relevant to each refactoring.
Tests cite sections (see [test-case-format.md](test-case-format.md)); CI reports sections with no tests.
Models systematically review the spec for edge cases and correctness, section by section.

## Fuzzing

- Corpus: open-source code from GitHub, with license recorded per project.
  It is one list, in RiktigRefactor.FuzzTesting, and also holds the projects that the performance tests use.
  Each language repo's `perf/config.json` names a project in that list instead of pinning its own commit.
- Random inputs over the corpus for each [refactoring](refactorings/README.md): locations, and values for its other inputs, such as new names, destinations and groups of parameters; for Replace Duplicate Method with Call, pairs of identical methods.
- Signature-changing refactorings are also checked by applying them followed by their inverse (Make Method Static, then Convert Static Method to Instance Method).
  This covers only the forms that the inverse [accepts](refactorings/convert-to-instance-method.md#preconditions-refuse-otherwise), so not a Python `@staticmethod` or a C# receiver passed by `ref` or `in`.
  For those forms, the round trip must pass the same oracle and, where the inverse can restore the original text, reproduce it.
  A refusal by the inverse is not a failure.
- Oracle: compile, re-binding check, and where the project has tests, run them before and after.
- Runs nightly, not on every commit.
- Any failure is reduced to a minimal test case and added to the suite.
- A corpus entry that fails is never replaced by another that passes.
  It stays until the tool refuses or is fixed, or the entry is marked as an expected failure that links the [limitation](limitations.md) it shows.

## Adversarial review

Before a refactoring earns its ✅ in a language, a different model than the one that wrote it tries to break it: it writes small programs, applies the refactoring, and compares the output before and after.
It gets the spec page, the hazard catalogue and the built tool, and not the tests or the author's reasoning.
Every behavior change becomes a test case, its hazard is re-checked for every refactoring, and the pass is repeated until it finds nothing.
The result of each pass, including what held, is recorded in the language repo's `docs/hazards.md`.

## CI

GitHub Actions on every commit: build, full test suite, naive-implementation mutation check, spec coverage report.

## Releases

- Versions follow [Semantic Versioning](https://semver.org/).
  A breaking change is a major version; an additive feature is a minor version; a fix is a patch.
- A new refusal code is not a breaking change: clients must handle codes they don't recognize.
  It is usually a patch version, and the release notes list each new code with a one-line meaning.
- Every commit to `main` builds the packages and keeps them as workflow artifacts, but publishes nothing.
- A prerelease is made on request, by running the publishing workflow by hand, and is versioned `<next version>-ci.<run number>` everywhere: the tool's own `--version`, git tags, and package registries.
  PyPI does not allow that form, so there it is `<next version>a<run number>`.
  On npm it gets the dist-tag `next`.
- `<next version>` is worked out from the [commit notation](CONTRIBUTING.md) since the last release:
  a breaking change means a major version, an additive feature (an uppercase `F` commit) means a minor version, any other uppercase commit means a patch, and lowercase commits alone mean no release.
  The AI proposes a major version only when it sees a breaking change, and the person approving the draft confirms or changes it.
- The AI creates the release, but only as a draft.
  It reads the commit history since the last release, works out the version, and writes the release notes.
  It flags commits whose prefix doesn't match the change, and anything that looks like an incompatible protocol change.
  A person reviews the draft, edits it if needed, and approves it; only then is it published.
- A release is promoted when it passes the full edge-case suite and the fuzzing threshold: on the release commit, each refactoring that is not [experimental](correctness-and-refusal-principles.md#experimental-refactorings) has been applied at least 100 times over at least 5 corpus projects, with no behavior change, broken build or crash.
  The threshold is for each language, and the applications can accumulate over several nights.
- Every tool is [installed with npm](library-cli-mcp-and-editor-interfaces.md#installing), and packaged as well with its ecosystem's native tooling (NuGet/dotnet tool, PyPI, vcpkg/Conan/Homebrew); [Naming](library-cli-mcp-and-editor-interfaces.md#naming) has the package names.

## Telemetry

Opt-in only.
Refusal codes (not code) are the most useful signal for prioritizing future refactorings.
