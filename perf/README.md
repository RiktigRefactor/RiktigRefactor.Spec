# Performance benchmark

Every language tool is timed on one refactoring, Rename, in three projects: a one-line project, one of about 10,000 lines and one of about 100,000 lines.
The only metric is wall-clock time, from starting the tool's command line until it exits, including process start-up, loading the workspace and the verification that follows the edit.
The result is the median of several runs.
Each table cell holds only that time, in whole seconds for the two larger projects; the project, line count, files edited and number of runs are in `perf/results.json`.

The table is in the [README](../README.md#performance).

## How it works

- Each language repo has `perf/config.json`, `perf/run` and a nightly [`perf` workflow](#workflow).
  `perf/run` builds the tool, then calls `benchmark.py` from this directory.
- `benchmark.py` prepares every project in the config, runs `rename` on it (a preview, which writes nothing, so every run does the same work), checks that it succeeded, and writes `perf/results.json`.
  A refusal or a crash fails the project: a refused rename would only time the refusal.
- `collect.py` reads the `perf/results.json` of every language repo from its `main` branch and rewrites the table in the README between `<!-- perf:start -->` and `<!-- perf:end -->`.
  Running it again gives the same text.
- The [Performance table](../.github/workflows/perf-table.yml) workflow runs `collect.py` every night, after the language workflows, and commits the README when it changed.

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
| `projects[].rename` | The symbol: `file`, `line`, `column`, `newName` and a `description`, and `options` for further command-line options, such as `["--allow-dynamic-access"]`. |

Lines are non-blank lines of files with one of the language's extensions, comments included, and the count is recorded as it is.
`.git`, `node_modules`, `bin`, `obj`, `build`, `dist` and virtual environments are skipped.

The symbol is a declaration that many files refer to, which the tool accepts.
Choose it by trying candidates, because the tools refuse a rename whenever they cannot prove it safe.

## Projects

The one-line project lives in the config.
The larger ones are open-source projects at a pinned commit.
The corpus convention of [FuzzTesting](https://github.com/RiktigRefactor/RiktigRefactor.FuzzTesting) is a fork in the `RiktigRefactor-Corpus` organization, so `repo` should name the fork; a project whose fork is not made yet names the upstream repository, and [TODO.md](../TODO.md) lists it.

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

A project that failed has `"status": "failed"` and an `error`, and no timings.
A project missing from the file shows as `pending` in the table.

## Workflow

Each language repo has `.github/workflows/perf.yml`: nightly on a schedule and on `workflow_dispatch`.
It runs `perf/run`, uploads `perf/results.json` as an artifact, and commits it to `main` when it changed.
The job runs on `ubuntu-latest`, because a job on `ubuntu-slim` is cancelled after 15 minutes and the largest projects take longer.

## Running it locally

```shell
RIKTIG_SPEC=/path/to/RiktigRefactor.Spec ./perf/run
```

in a language repo, with that language's toolchain installed.
`--only 10k` runs one project, and `--runs 1` shortens a trial.
