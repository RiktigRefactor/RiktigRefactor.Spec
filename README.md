# RiktigRefactor

**Safe refactoring, built for AI agents.**

*Riktig* (Swedish/Norwegian): correct, right, proper.

RiktigRefactor is a family of refactoring tools that always preserve behavior, including in weird edge cases, in untested code, and in very large and complicated code.<!-- include: https://raw.githubusercontent.com/RiktigRefactor/.github/main/profile/about.include.md -->
The bar: select an arbitrary chunk in the middle of a 10,000-line method, extract a new method, and ship to production without worry.

When Riktig cannot prove a transformation is safe, it refuses with a clear reason instead of guessing.<!-- endInclude -->

A conservative tool that is always right beats a clever one that is right 99.9% of the time.

This repo is the cross-language specification: a page for each [refactoring](refactorings/README.md) and guidance on [when and why](refactorings/when-and-why.md) to use it.
[Recipes](refactorings/recipes.md) combine refactorings, by the problem in the code.
To learn by doing, follow the [Gilded Rose tutorial](https://github.com/RiktigRefactor/RiktigRefactor.Tutorial.GildedRose).
A refactoring earns its ✅ in a language by [hardening](hardening.md).
Also: [how to evaluate AI refactoring with katas](evaluating-ai-refactoring-with-katas.md).
Each language has its own implementation repo.

## Performance

Wall-clock time of Rename, the median of several runs, in projects of three sizes.
Rewritten nightly; see [perf/README.md](perf/README.md).

<!-- perf:start -->

| Language | 1 line | About 10,000 lines | About 100,000 lines | Run |
| --- | --- | --- | --- | --- |
| [Python](https://github.com/RiktigRefactor/RiktigRefactor.Python) | 1.27 s | 3 s | pending | [2026-12-31](https://github.com/RiktigRefactor/RiktigRefactor.Python/actions/runs/52938274267) |
| [C#](https://github.com/RiktigRefactor/RiktigRefactor.CSharp) | 4.04 s | 39 s | 58 s | [2027-01-02](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/actions/runs/53276445610) |
| [Java](https://github.com/RiktigRefactor/RiktigRefactor.Java) | 0.59 s | 3 s | 19 s | [2027-01-02](https://github.com/RiktigRefactor/RiktigRefactor.Java/actions/runs/53277817508) |
| [TypeScript](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript) | 2.38 s | 18 s | 35 s | [2027-01-02](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript/actions/runs/53278132821) |
| [C++](https://github.com/RiktigRefactor/RiktigRefactor.CPP) | 0.02 s | 21 s | 155 s | [2027-01-02](https://github.com/RiktigRefactor/RiktigRefactor.CPP/actions/runs/53278771890) |

<!-- perf:end -->

## License

MIT.
