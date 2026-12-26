# RiktigRefactor

**Safe refactoring, built for AI agents.**

*Riktig* (Swedish/Norwegian): correct, right, proper.

RiktigRefactor is a family of refactoring tools that always preserve behavior, including in weird edge cases, in untested code, and in very large and complicated code.<!-- include: https://raw.githubusercontent.com/RiktigRefactor/.github/main/profile/about.include.md -->
The bar: select an arbitrary chunk in the middle of a 10,000-line method, extract a new method, and ship to production without worry.

When Riktig cannot prove a transformation is safe, it refuses with a clear reason instead of guessing.<!-- endInclude -->

A conservative tool that is always right beats a clever one that is right 99.9% of the time.

This repo holds the cross-language specification, with a page for each [refactoring](refactorings/README.md) and guidance on [when and why](refactorings/when-and-why.md) to use it.
The [recipes](refactorings/recipes.md) show how to combine refactorings, by the problem in the code.
To learn by doing, follow the [Gilded Rose tutorial](https://github.com/RiktigRefactor/RiktigRefactor.Tutorial.GildedRose).
A refactoring earns its ✅ in a language by [hardening](hardening.md).
This repo also says [how to evaluate AI refactoring with katas](evaluating-ai-refactoring-with-katas.md).
Each language has its own implementation repo.

## Performance

Wall-clock time of Rename, the median of several runs, in projects of three sizes.
The table is rewritten every night from the results that each language repo's nightly workflow publishes; see [perf/README.md](perf/README.md).

<!-- perf:start -->

| Language | 1 line | About 10,000 lines | About 100,000 lines | Run |
| --- | --- | --- | --- | --- |
| [Python](https://github.com/RiktigRefactor/RiktigRefactor.Python) | 0.17 s | 4 s | pending | [2026-12-25](https://github.com/RiktigRefactor/RiktigRefactor.Python/actions/runs/51758683340) |
| [C#](https://github.com/RiktigRefactor/RiktigRefactor.CSharp) | 3.61 s | 34 s | 48 s | [2026-12-25](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/actions/runs/51759329298) |
| [Java](https://github.com/RiktigRefactor/RiktigRefactor.Java) | 0.48 s | 3 s | 16 s | [2026-12-24](https://github.com/RiktigRefactor/RiktigRefactor.Java/actions/runs/51550878723) |
| [TypeScript](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript) | 2.54 s | 13 s | 19 s | [2026-12-24](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript/actions/runs/51551375021) |
| [C++](https://github.com/RiktigRefactor/RiktigRefactor.CPP) | 0.03 s | 16 s | 113 s | [2026-12-25](https://github.com/RiktigRefactor/RiktigRefactor.CPP/actions/runs/51762547115) |

<!-- perf:end -->

## License

MIT.
