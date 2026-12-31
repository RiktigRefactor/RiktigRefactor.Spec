# Process

## Language specification review

Each language repo keeps a checklist of spec sections relevant to each refactoring.
Models review the spec section by section for edge cases and correctness.
Tests [cite sections](test-case-format.md#citations); CI reports sections with no tests.

## Fuzzing

- Corpus: open-source GitHub code, license recorded per project.
  It is one list, in RiktigRefactor.FuzzTesting, which also holds the performance test projects; each language repo's `perf/config.json` names a project in it instead of pinning its own commit.
- Random inputs over the corpus for each [refactoring](refactorings/README.md): locations and other values (new names, destinations, parameter groups); for Replace Duplicate Method with Call, pairs of identical methods.
- Signature-changing refactorings are also checked by applying their inverse after (Make Method Static, then Convert Static Method to Instance Method).
  This covers only forms the inverse [accepts](refactorings/convert-to-instance-method.md#preconditions-refuse-otherwise), so not a Python `@staticmethod` or a C# receiver passed by `ref` or `in`.
  For those forms, the round trip must pass the same oracle and, where the inverse can restore the original text, reproduce it.
  A refusal by the inverse is not a failure.
- Oracle: compile, re-binding check, and the project's tests, where it has them, before and after.
- Runs nightly, not per commit.
- A failure is reduced to a minimal test case and added to the suite.
- A failing corpus entry is never replaced by a passing one.
  It stays until the tool refuses or is fixed, or it is marked an expected failure linking the [limitation](limitations.md) it shows.

## Adversarial review

See [step 5 of hardening](hardening.md#5-adversarial-pass).

## CI

GitHub Actions on every commit: build, full test suite, naive-implementation mutation check, spec coverage report.

## Releases

- [Semantic Versioning](https://semver.org/): breaking change = major, additive feature = minor, fix = patch.
- A new refusal code is not breaking (clients must handle unknown codes); it is usually a patch, and release notes list each new code with a one-line meaning.
- Every commit to `main` builds packages as workflow artifacts and publishes nothing.
- A prerelease is made on request, by running the publishing workflow by hand, and is versioned `<next version>-ci.<run number>` everywhere (`--version`, git tags, registries); PyPI disallows that, so there `<next version>a<run number>`.
  On npm it gets the dist-tag `next`.
- `<next version>` comes from the [commit notation](CONTRIBUTING.md) since the last release: a breaking change means major, an uppercase `F` commit (additive feature) minor, any other uppercase commit patch, lowercase alone no release.
  The AI proposes major only when it sees a breaking change; the draft's approver confirms or changes it.
- The AI creates the release only as a draft: it reads the history since the last release, works out the version, writes release notes, and flags commits whose prefix doesn't match the change and anything that looks like an incompatible protocol change.
  A person reviews, edits if needed, and approves; only then is it published.
- A release is promoted when it passes the full edge-case suite and the fuzzing threshold: on the release commit, each non-[experimental](correctness-and-refusal-principles.md#experimental-refactorings) refactoring has been applied at least 100 times over at least 5 corpus projects, with no behavior change, broken build or crash.
  The threshold is per language, and may accumulate over several nights.
- Every tool is [installed with npm](library-cli-mcp-and-editor-interfaces.md#installing), and also packaged natively (NuGet/dotnet tool, PyPI, vcpkg/Conan/Homebrew) under [these names](library-cli-mcp-and-editor-interfaces.md#naming).

## Telemetry

Opt-in only.
Refusal codes (not code) are the most useful signal for prioritizing refactorings.
