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
- [CONTRIBUTING.md](CONTRIBUTING.md) — commit conventions

## License

MIT.
