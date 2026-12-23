# Commit messages

Every successful result includes a suggested commit message in [Arlo's Commit Notation](https://github.com/RefactoringCombos/ArlosCommitNotation).

A refactoring done by a trusted automated tool is a provable refactoring, so the risk level is `.` and the intention is `r`:

```text
. r rename `Order.Totl` -> `Order.Total`

Behavior-preserving rename across 7 files (14 references).

Refactor: rename csharp src/Order.cs:12:17 Totl -> Total
Refactor-Tool: riktig-cs 1.4.0
```

## Subject

The subject is terse: the refactoring's name, then the names involved in backticks, with `->` between a before and an after.
Names are qualified (`Type.member`, a namespace, and so on, in the language's own syntax), so they are unambiguous.

| Refactoring | Subject template |
| --- | --- |
| [Rename](refactorings/rename.md) | ``rename `Order.Totl` -> `Order.Total` `` |
| [Chain Exclusive Ifs](refactorings/chain-exclusive-ifs.md) | ``chain exclusive ifs in `Order.Total` `` |
| [Consolidate Duplicate Conditional Fragments](refactorings/consolidate-duplicate-conditional-fragments.md) | ``consolidate duplicate conditional fragments in `Order.Total` `` |
| [Extract Constant](refactorings/extract-constant.md) | ``extract constant `Pricing.TaxRate` `` |
| [Extract Variable](refactorings/extract-variable.md) | ``extract variable `subtotal` in `Order.Total` `` |
| [Extract Non-capturing Lambda / IIFE](refactorings/extract-iife.md) | ``extract iife in `Order.Total` `` |
| [Extract Method](refactorings/extract-method.md) | ``extract method `Order.ComputeTax` from `Order.Total` `` |
| [Extract Object from Arguments](refactorings/extract-object-from-arguments.md) | ``extract object `Money` from arguments of `Order.Add` `` |
| [Inline Function](refactorings/inline-function.md) | ``inline function `Order.Total` `` |
| [Join Nested Ifs](refactorings/join-nested-ifs.md) | ``join nested ifs in `Order.Total` `` |
| [Make Method Static](refactorings/make-method-static.md) | ``make static `Order.Total` `` |
| [Convert Static Method to Instance Method](refactorings/convert-to-instance-method.md) | ``make instance `Pricing.Total` on `Order` `` |
| [Move Statement into Branches](refactorings/move-statement-into-branches.md) | ``move statement into branches in `Order.Total` `` |
| [Move Static Member](refactorings/move-static-member.md) | ``move `Order.Tax` -> `Pricing.Tax` `` |
| [Replace Duplicate Method with Call](refactorings/replace-duplicate-method.md) | ``replace `Order.Sum` with `Order.Total` `` |
| [Replace Parameter with Value](refactorings/replace-parameter-with-value.md) | ``replace parameter `rate` of `Order.Total` with value`` |
| [Return from Each Branch](refactorings/return-from-each-branch.md) | ``return from each branch in `Order.Total` `` |
| [Simplify Constant Condition](refactorings/simplify-constant-condition.md) | ``simplify constant condition in `Order.Total` `` |
| [Split And-Condition](refactorings/split-and-condition.md) | ``split and-condition in `Order.Total` `` |
| [Split Variable](refactorings/split-variable.md) | ``split variable `tax` from `Order.Total.amount` `` |
| [Unroll Loop](refactorings/unroll-loop.md) | ``unroll loop in `Order.Total` `` |

Every subject starts with the prefix `. r` (unless the prefix is turned off, see below).
The body and trailers are as below.

## Body and trailers

- The `Refactor:` trailer is machine-readable.
  Reviewers or CI can replay the refactoring on the parent commit and confirm the diff matches exactly (`riktig-cs verify-commit <sha>`).
- Batch results produce one message with one trailer per action.
- Tools warn when a working tree mixes a refactoring with other changes, and suggest committing them separately.
  A commit that mixes them is no longer `. r`.
- Projects that don't use Arlo's Commit Notation can turn off the prefix.

## Committing

`--commit` implies `--apply`, then commits the result with the same message as `--commit-message`, including whatever prefix setting applies.
The message always includes the `Refactor-Tool:` trailer, which is how the commit shows that Riktig made it.
There is no extra line in the body, and the git author stays whoever runs the tool.

- It stages and commits only the files the refactoring edited, never anything else in the tree.
- It refuses, before applying anything, when:
  - the workspace is not a git repository (`not-a-git-repository`);
  - any file the refactoring would edit has uncommitted changes, staged or unstaged, or is not tracked (`uncommitted-changes`), because a mixed commit is no longer `. r`;
  - any other source or build file that the workspace is built from has uncommitted changes, is not tracked, or is deleted (`uncommitted-changes`).
    The tool checked the change with the files on disk, but the commit has the last committed version of the files it does not edit, so it could change behavior though the result on disk does not.
    Files that version control ignores, and files that the build does not read, do not count;
  - it is combined with `batch` (`commit-unsupported-for-batch`).
- It never amends, never pushes, and never skips hooks (no `--no-verify`).
- If applying succeeds but the commit fails, for example because a hook rejects it, the edits stay applied and are not rolled back.
  The result is `success` with the edits, plus a warning `commit-failed` whose message holds git's output.
  The command exits with a non-zero status, so callers can tell that no commit was made.

Batch commits are planned for later: one commit per batch, with one trailer per action, as for messages today.
