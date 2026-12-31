# Performance benchmark

Every language tool is timed on Rename in projects of 1 line, about 10,000 and about 100,000 lines.
The only metric is wall-clock time from starting the tool's command line until it exits (start-up, workspace loading and verification included), as the median of several runs.
The [README table](../README.md#performance) shows only that time, in whole seconds for the two larger projects; project, line count, files edited and run count are in `perf/results.json`.

## How it works

- Each language repo has `perf/config.json`, `perf/run` and a nightly [`perf` workflow](#workflow).
  `perf/run` builds the tool, then calls `benchmark.py` from this directory.
- `benchmark.py` prepares every project in the config, runs `rename` on it (a preview, so every run does the same work), checks success, and writes `perf/results.json`.
  A refusal or crash fails the project.
- `collect.py` reads each language repo's `perf/results.json` from `main` and rewrites the README table between `<!-- perf:start -->` and `<!-- perf:end -->`; it is idempotent.
- The [Performance table](../.github/workflows/perf-table.yml) workflow runs it nightly, after the language workflows, and commits a changed README.

## Config

`perf/config.json` of a language repo:

| Field | Meaning |
| --- | --- |
| `language`, `toolName`, `repository` | Names for the results. |
| `extensions` | File extensions that count as source in this language. |
| `experimental` | `true` where Rename is still [experimental](../correctness-and-refusal-principles.md#experimental-refactorings), so it needs `--experimental`. |
| `runs` | Timed runs per project; a project may set its own. |
| `projects[].id` | `1-line`, `10k` or `100k`, which is the table column. |
| `projects[].files` | The files of a project that lives in the config, such as the one-line project. |
| `projects[].repo`, `commit` | A project from GitHub, pinned to a commit so results stay comparable. |
| `projects[].sparse` | Directories to check out, for a project that is a part of a repo. |
| `projects[].setup` | Shell commands that run once in the checkout, untimed: restore, install, configure. |
| `projects[].directory` | Where the tool runs, relative to the checkout; the default is the checkout root. |
| `projects[].countPaths` | Where to count source lines, relative to the checkout; the default is the whole checkout. |
| `projects[].countExclude` | A regular expression for file names that do not count, such as test files that the workspace does not build. |
| `projects[].workspace` | The `--workspace` argument. |
| `projects[].rename` | The symbol: `file`, `line`, `column`, `newName` and a `description`. |

Lines are non-blank lines, comments included, of files with the language's extensions.
`.git`, `node_modules`, `bin`, `obj`, `build`, `dist` and virtual environments are skipped.

The symbol is a declaration that many files refer to and the tool accepts; try candidates.

## Projects

The one-line project lives in the config; the larger ones are open-source projects at a pinned commit.
Following [FuzzTesting](https://github.com/RiktigRefactor/RiktigRefactor.FuzzTesting)'s corpus convention, `repo` should name the fork in the `RiktigRefactor-Corpus` organization; until the fork is made it names the upstream, and [TODO.md](../TODO.md) lists it.

## Results

`perf/results.json`:

```json
{
  "schemaVersion": 1,
  "language": "typescript",
  "refactoring": "rename",
  "generatedAt": "2026-12-12T03:00:00Z",
  "tool": { "name": "riktig-ts", "repository": "RiktigRefactor/RiktigRefactor.TypeScript", "commit": "<sha>", "version": null },
  "environment": { "os": "Linux", "cpu": "…", "cores": 4, "runner": "GitHub Actions", "runUrl": "https://github.com/…/actions/runs/1" },
  "projects": [
    {
      "id": "10k", "name": "cheerio", "repository": "cheeriojs/cheerio", "commit": "<sha>",
      "lines": 12829, "symbol": "function isCheerio", "filesEdited": 5,
      "status": "ok", "runs": 5, "seconds": [18.1, 18.3, 18.0, 18.2, 18.4], "medianSeconds": 18.2
    }
  ]
}
```

A failed project has `"status": "failed"` and an `error`, and no timings.
A project missing from the file shows as `pending`.

## Workflow

Each language repo's `.github/workflows/perf.yml` runs nightly and on `workflow_dispatch`: it runs `perf/run`, uploads `perf/results.json` as an artifact, and commits it to `main` if changed.
It uses `ubuntu-latest`, since `ubuntu-slim` cancels jobs after 15 minutes.

## Running it locally

In a language repo, with its toolchain installed:

```shell
RIKTIG_SPEC=/path/to/RiktigRefactor.Spec ./perf/run
```

`--only 10k` runs one project, and `--runs 1` shortens a trial.
