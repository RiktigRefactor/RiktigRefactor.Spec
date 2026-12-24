# RiktigRefactor

**Safe refactoring, built for AI agents.**

*Riktig* (Swedish/Norwegian): correct, right, proper.

RiktigRefactor is a family of refactoring tools that always preserve behavior, including in weird edge cases, in untested code, and in very large and complicated code.<!-- include: https://raw.githubusercontent.com/RiktigRefactor/.github/main/profile/about.include.md -->
The bar: select an arbitrary chunk in the middle of a 10,000-line method, extract a new method, and ship to production without worry.

When Riktig cannot prove a transformation is safe, it refuses with a clear reason instead of guessing.<!-- endInclude -->

A conservative tool that is always right beats a clever one that is right 99.9% of the time.

This repo holds the cross-language specification, with a page for each [refactoring](refactorings/README.md) and guidance on [when and why](refactorings/when-and-why.md) to use it.
Each language has its own implementation repo.

## Performance

Wall-clock time of Rename, the median of several runs, in projects of three sizes.
The table is rewritten every night from the results that each language repo's nightly workflow publishes; see [perf/README.md](perf/README.md).

<!-- perf:start -->

| Language | 1 line | About 10,000 lines | About 100,000 lines | Run |
| --- | --- | --- | --- | --- |
| [Python](https://github.com/RiktigRefactor/RiktigRefactor.Python) | 0.20 s | 4 s | pending | [2026-12-23](https://github.com/RiktigRefactor/RiktigRefactor.Python/actions/runs/51289231722) |
| [C#](https://github.com/RiktigRefactor/RiktigRefactor.CSharp) | 3.35 s | 30 s | 42 s | [2026-12-23](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/actions/runs/51290325100) |
| [Java](https://github.com/RiktigRefactor/RiktigRefactor.Java) | 0.45 s | 2 s | 14 s | [2026-12-23](https://github.com/RiktigRefactor/RiktigRefactor.Java/actions/runs/51291665252) |
| [TypeScript](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript) | 1.76 s | 9 s | 12 s | [2026-12-23](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript/actions/runs/51291864356) |
| [C++](https://github.com/RiktigRefactor/RiktigRefactor.CPP) | 0.02 s | 19 s | 214 s | [2026-12-23](https://github.com/RiktigRefactor/RiktigRefactor.CPP/actions/runs/51292619843) |

<!-- perf:end -->

## License

MIT.
