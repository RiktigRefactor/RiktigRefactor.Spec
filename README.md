# RiktigRefactor

**Safe refactoring, built for AI agents.**

*Riktig* (Swedish/Norwegian): correct, right, proper.

RiktigRefactor is a family of refactoring tools that always preserve behavior, including in weird edge cases, in untested code, and in very large and complicated code.<!-- include: https://raw.githubusercontent.com/RiktigRefactor/.github/main/profile/about.include.md -->
The bar: select an arbitrary chunk in the middle of a 10,000-line method, extract a new method, and ship to production without worry.

When a tool cannot prove a transformation is safe, it refuses with a clear reason instead of guessing.<!-- endInclude -->

A conservative tool that is always right beats a clever one that is right 99.9% of the time.

This repo holds the cross-language specification.
Each language has its own implementation repo.

## Repositories

| Repo | Contents | Implementation language |
| --- | --- | --- |
| `RiktigRefactor.Spec` | This specification, shared schemas, shared test-format docs | — |
| `RiktigRefactor.CSharp` | C# library, CLI, MCP server, language server | C# on Roslyn |
| `RiktigRefactor.Python` | Python library, CLI, MCP server, language server | Python |
| `RiktigRefactor.Cpp` | C++ library, CLI, MCP server, language server | C++ on clang LibTooling |

Initial languages: C#, Python, C++.
The refactoring specs also cover Java, TypeScript, Rust and Go, ahead of their implementations.
The goal is to cover every language people care about.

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
| [Python](https://github.com/RiktigRefactor/RiktigRefactor.Python) | 0.13 s (1 line, 5 runs) | 3.81 s (12,333 lines, [Pendulum](https://github.com/python-pendulum/pendulum/tree/74e7b19cba01de22b8cc44612143243aff4d0813), 5 runs, 5 files edited) | pending | [2026-12-12](https://github.com/RiktigRefactor/RiktigRefactor.Python/actions/runs/49001623337) |
| [C#](https://github.com/RiktigRefactor/RiktigRefactor.CSharp) | 2.67 s (1 line, 5 runs) | 25.9 s (11,752 lines, [MediatR](https://github.com/jbogard/MediatR/tree/1fad4c7a35c8dd4e733a0f8d43e28eddc1aa5f5b), 5 runs, 31 files edited) | 37.1 s (97,714 lines, [Radarr core](https://github.com/Radarr/Radarr/tree/277246931d0aafd5142db4c25652f2b2b1ddcac4), 5 runs, 37 files edited) | [2026-12-12](https://github.com/RiktigRefactor/RiktigRefactor.CSharp/actions/runs/48997147757) |
| [Java](https://github.com/RiktigRefactor/RiktigRefactor.Java) | 0.48 s (1 line, 5 runs) | 2.00 s (9,171 lines, [Hamcrest](https://github.com/hamcrest/JavaHamcrest/tree/3d58e993a5d12e65ec1309497cf8fab4bf5f3645), 5 runs, 54 files edited) | 12.9 s (119,660 lines, [Lucene 4.0.0 core](https://github.com/apache/lucene-solr/tree/30b22298bacb5238437864128bc9005d49d0d3ed), 5 runs, 31 files edited) | [2026-12-12](https://github.com/RiktigRefactor/RiktigRefactor.Java/actions/runs/49000508761) |
| [TypeScript](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript) | 2.00 s (1 line, 5 runs) | 10.2 s (13,012 lines, [cheerio](https://github.com/cheeriojs/cheerio/tree/46fb8606efbbc6a64b45277835785113b98e41f2), 5 runs, 5 files edited) | 14.3 s (91,431 lines, [date-fns](https://github.com/date-fns/date-fns/tree/a9739fb3e5384a810e90d7376446f6d84ecc5029), 5 runs, 117 files edited) | [2026-12-12](https://github.com/RiktigRefactor/RiktigRefactor.TypeScript/actions/runs/48995084007) |
| [C++](https://github.com/RiktigRefactor/RiktigRefactor.CPP) | 0.02 s (1 line, 5 runs) | 40.2 s (14,342 lines, [yaml-cpp](https://github.com/jbeder/yaml-cpp/tree/eccc4b1075e26f92df7d43cb585988867e65fbb5), 5 runs, 8 files edited) | 436.8 s (140,524 lines, [abseil-cpp](https://github.com/abseil/abseil-cpp/tree/eff33cfb3b55efb344cd6f82cbebde6335c0175c), 3 runs, 8 files edited) | [2026-12-12](https://github.com/RiktigRefactor/RiktigRefactor.CPP/actions/runs/49006133576) |

<!-- perf:end -->

## License

MIT.
