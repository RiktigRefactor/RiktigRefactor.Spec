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
| [Python](https://github.com/RiktigRefactor/RiktigRefactor.Python) | 1.22 s | 3 s | pending | [2026-12-28](https://github.com/RiktigRefactor/RiktigRefactor.Python/actions/runs/52268298415) |
| [C#](https://github.com/RiktigRefactor/RiktigRefactor.CSharp) | 4.50 s | 38 s | 59 s | [2026-12-28](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/actions/runs/52269596661) |
| [Java](https://github.com/RiktigRefactor/RiktigRefactor.Java) | 0.63 s | 3 s | 16 s | [2026-12-27](https://github.com/RiktigRefactor/RiktigRefactor.Java/actions/runs/52085060938) |
| [TypeScript](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript) | 2.86 s | 20 s | 41 s | [2026-12-28](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript/actions/runs/52271596109) |
| [C++](https://github.com/RiktigRefactor/RiktigRefactor.CPP) | 0.02 s | 21 s | 156 s | [2026-12-28](https://github.com/RiktigRefactor/RiktigRefactor.CPP/actions/runs/52273726988) |

<!-- perf:end -->

## License

MIT.
