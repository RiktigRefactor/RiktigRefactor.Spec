# RiktigRefactor

**Safe refactoring, built for AI agents.**

*Riktig* (Swedish/Norwegian): correct, right, proper.

RiktigRefactor is a family of refactoring tools that always preserve behavior, including in weird edge cases, in untested code, and in very large and complicated code.<!-- include: https://raw.githubusercontent.com/RiktigRefactor/.github/main/profile/about.include.md -->
The bar: select an arbitrary chunk in the middle of a 10,000-line method, extract a new method, and ship to production without worry.

When a tool cannot prove a transformation is safe, it refuses with a clear reason instead of guessing.<!-- endInclude -->

A conservative tool that is always right beats a clever one that is right 99.9% of the time.

This repo holds the cross-language specification.
Each language has its own implementation repo.

## Contents

- [principles.md](principles.md) — correctness model, refusal policy
- [hazards.md](hazards.md) — the ways a refactoring can change behavior, which every refactoring answers
- [refactorings/rename.md](refactorings/rename.md)
- [refactorings/extract-iife.md](refactorings/extract-iife.md)
- [refactorings/extract-method.md](refactorings/extract-method.md)
- [refactorings/move-static-member.md](refactorings/move-static-member.md)
- [refactorings/make-method-static.md](refactorings/make-method-static.md)
- [refactorings/convert-to-instance-method.md](refactorings/convert-to-instance-method.md)
- [refactorings/extract-object-from-arguments.md](refactorings/extract-object-from-arguments.md)
- [refactorings/replace-duplicate-method.md](refactorings/replace-duplicate-method.md)
- [refactorings/return-from-each-branch.md](refactorings/return-from-each-branch.md)
- [refactorings/replace-parameter-with-value.md](refactorings/replace-parameter-with-value.md)
- [refactorings/unroll-loop.md](refactorings/unroll-loop.md)
- [refactorings/extract-constant.md](refactorings/extract-constant.md)
- [refactorings/extract-variable.md](refactorings/extract-variable.md)
- [refactorings/inline-function.md](refactorings/inline-function.md)
- [refactorings/consolidate-duplicate-conditional-fragments.md](refactorings/consolidate-duplicate-conditional-fragments.md) (draft)
- [refactorings/move-statement-into-branches.md](refactorings/move-statement-into-branches.md) (draft)
- [test-format.md](test-format.md) — executable input/expected test cases
- [protocol.md](protocol.md) — request/result schema, batch mode
- [interfaces.md](interfaces.md) — library, CLI, MCP, VS Code
- [ai.md](ai.md) — making the tools work well for AI agents
- [commits.md](commits.md) — commit message generation
- [limitations.md](limitations.md) — what is out of scope
- [process.md](process.md) — testing, fuzzing, releases, packaging, telemetry
- [perf/README.md](perf/README.md) — the performance benchmark
- [CONTRIBUTING.md](CONTRIBUTING.md) — commit conventions

## Performance

Wall-clock time of Rename, the median of several runs, in projects of three sizes.
The table is rewritten every night from the results that each language repo's nightly workflow publishes; see [perf/README.md](perf/README.md).

<!-- perf:start -->

| Language | 1 line | About 10,000 lines | About 100,000 lines | Run |
| --- | --- | --- | --- | --- |
| [Python](https://github.com/RiktigRefactor/RiktigRefactor.Python) | 0.15 s | 3 s | pending | [2026-12-15](https://github.com/RiktigRefactor/RiktigRefactor.Python/actions/runs/49652816368) |
| [C#](https://github.com/RiktigRefactor/RiktigRefactor.CSharp) | 2.73 s | 27 s | 38 s | [2026-12-15](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/actions/runs/49654430338) |
| [Java](https://github.com/RiktigRefactor/RiktigRefactor.Java) | 0.36 s | 2 s | 11 s | [2026-12-14](https://github.com/RiktigRefactor/RiktigRefactor.Java/actions/runs/49351300857) |
| [TypeScript](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript) | 2.03 s | 10 s | 15 s | [2026-12-15](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript/actions/runs/49657016694) |
| [C++](https://github.com/RiktigRefactor/RiktigRefactor.CPP) | 0.02 s | 29 s | 315 s | [2026-12-15](https://github.com/RiktigRefactor/RiktigRefactor.CPP/actions/runs/49658485524) |

<!-- perf:end -->

## License

MIT.
