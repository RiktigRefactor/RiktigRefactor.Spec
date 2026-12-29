# Contributing

## Commit messages

Commits use [Arlo's Commit Notation](https://github.com/RefactoringCombos/ArlosCommitNotation).

Uppercase intentions mean a user-facing change; lowercase means the change is not user-facing.
For example, `^ F` adds a feature users can see, and `. r` is a refactoring.

### Extension intentions

This project uses these [extension intentions](https://github.com/RefactoringCombos/ArlosCommitNotation/blob/main/Extension%20Intentions.md):

| Prefix | Name | Intention |
| --- | --- | --- |
| `t` | Test-only | Change automated tests without changing product code, such as adding an edge-case test. |
| `a` | Auto | Automatic formatting, code generation, or similar tasks. |
| `e` | Environment | Development setup and tooling changes that don't affect program behavior, such as CI, linting, and dependency-update configuration. |
| `c` | Comment | Change only comments, not code. `. c` is for a change that a tool proved safe, as [Change Comment and Remove Comment](refactorings/change-comment.md) do. |

Dependency updates use `^ r` for packages and SDKs, and `. e` for CI actions.

## Code examples in documents

Give each part of an example, such as Before and After, its own heading followed by a code block that holds only the code, not a comment that names the part.
Use a bold label such as `**Before:**` instead of a heading inside a list item or a table, or where a heading would break the page's structure.
