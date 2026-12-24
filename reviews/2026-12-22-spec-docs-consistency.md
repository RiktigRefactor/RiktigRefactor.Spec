# Review of the Spec docs: duplication and disagreement

Date: 2026-12-22.
Scope: every spec document in this repo at commit `8973b97`; see [Coverage](#coverage).
Goal: find places where the docs say incompatible things, and rules that are stated in more than one place.

## How to read this

- Line numbers refer to commit `8973b97`.
  Paths are relative to the root of the repo, and `R/` means `refactorings/`.
- Every finding was resolved in the spec and removed from here; the commits that did it name the finding.
- A script checked every relative link and `#anchor` and found none broken, so the link problems were about content only.

## Harmless restatement

Leave these as they are.

- `selectionPattern` in the protocol, the interfaces doc and the agent guidance: different audiences, and linked.
- `report-issue` and consent in the interfaces doc and `ai-agent-support.md:59-64`.
- The `--commit` refusal codes in the protocol and commit docs: they match.
- The adversarial pass in `correctness-and-refusal-principles.md:48` and `testing-releases-and-telemetry.md:20-25`: a summary and the detail.
- Language versions in `correctness-and-refusal-principles.md:113-123` and `limitations.md:124-127`: linked and consistent.
- "Independent" expressions: defined once and linked, which is the model to copy.
- Extract Method referring to Extract IIFE instead of copying it.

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
