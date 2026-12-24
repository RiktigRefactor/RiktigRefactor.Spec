# Review of the Spec docs: duplication and disagreement

Date: 2026-12-22.
Scope: every spec document in this repo at commit `8973b97`; see [Coverage](#coverage).
Goal: find places where the docs say incompatible things, and rules that are stated in more than one place.

## How to read this

- Line numbers refer to commit `8973b97`.
  Paths are relative to the root of the repo, and `R/` means `refactorings/`.
- **Real**: the two texts can't both be followed.
- **Likely**: they conflict on a natural reading.
- **Possible**: an ambiguity, or a gap between docs.
- **Raised**: already in another file in `reviews/`, and still unfixed in the spec.
- D is a disagreement, and F a factual error about a language.
- Both sides of each finding were read again before it was recorded.
- A script checked every relative link and `#anchor` and found none broken, so the link problems below are about content only.

## Disagreements: unsafe, or implementations would differ

## Disagreements: protocol, interfaces and process

### D19. Prerelease version format (Real)

- `testing-releases-and-telemetry.md:37`: `<next version>-ci.<run number>`.
  `TODO.md:40` also uses `-ci.N`.
- `library-cli-mcp-and-editor-interfaces.md:146`: `X.Y.Z-main.N`.

Why it matters: the update check wouldn't recognize a `-ci` build.

Suggested fix: choose one format, and use it in both.

### D26. Make method static and Convert to instance method as inverses (Likely)

- `testing-releases-and-telemetry.md:13` fuzzes the round trip, and "the round trip must pass".
- Make method static produces a Python `@staticmethod` inside the class (`R/make-method-static.md:55-57`) and a C# `ref` or `in` struct parameter (`:31`).
- Convert refuses both: Python functions must be "at module level" (`R/convert-to-instance-method.md:185`), and the receiver can't be `ref`, `out` or `in` (`:175`).
- For the same reason, Convert's advice to use Move static member first (`:7`) fails in Python when the target is a class.

Suggested fix: limit the round trip to supported forms, or widen Convert.

### D27. VS Code extension (Real, minor)

- `library-cli-mcp-and-editor-interfaces.md:165`: "not planned for now".
- `TODO.md:194,220` lists it as remaining work, and `testing-releases-and-telemetry.md:46` packages it for the Marketplace.

Suggested fix: decide whether it is planned, and make all three say so.

## Harmless restatement

Leave these as they are.

- `selectionPattern` in the protocol, the interfaces doc and the agent guidance: different audiences, and linked.
- `report-issue` and consent in the interfaces doc and `ai-agent-support.md:59-64`.
- The `--commit` refusal codes in the protocol and commit docs: they match.
- The adversarial pass in `correctness-and-refusal-principles.md:48` and `testing-releases-and-telemetry.md:20-25`: a summary and the detail.
- Language versions in `correctness-and-refusal-principles.md:113-123` and `limitations.md:124-127`: linked and consistent.
- "Independent" expressions: defined once and linked, which is the model to copy.
- Extract Method referring to Extract IIFE instead of copying it.

## Factual errors noticed on the way

These are not one doc against another.
They come from knowledge of the languages; no code was run.

## Coverage

Read in full:

- `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `TODO.md` and `perf/README.md`.
- The other nine top-level docs: principles, protocol, interfaces, limitations, hazards, test-case format, testing, releases and telemetry, agent support, and commit messages.
- All 21 files in `refactorings/`.
- Both earlier files in `reviews/`.

Also looked at: most of `perf/benchmark.py`, the link-check, perf-table and tidy-code workflows, `.mise.toml` and `tidy-code`.

Not checked:

- The language repos, so what `TODO.md` says about an implementation is unverified.
- External links.
- `perf/collect.py` (searched only), `dependabot-auto-merge.yml`, and `.claude/skills` (out of scope).
- Whether every finding in `2026-12-03.md` is now covered by the spec.
  "Raised" marks only the overlaps that were noticed.
