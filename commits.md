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
| [Extract Constant](refactorings/extract-constant.md) | ``extract constant `Pricing.TaxRate` `` |
| [Extract Variable](refactorings/extract-variable.md) | ``extract variable `subtotal` in `Order.Total` `` |
| [Extract Non-capturing Lambda / IIFE](refactorings/extract-iife.md) | ``extract iife in `Order.Total` `` |
| [Extract object from arguments](refactorings/extract-object-from-arguments.md) | ``extract object `Money` from arguments of `Order.Add` `` |
| [Inline Function](refactorings/inline-function.md) | ``inline function `Order.Total` `` |
| [Make method static](refactorings/make-method-static.md) | ``make static `Order.Total` `` |
| [Convert static method to instance method](refactorings/convert-to-instance-method.md) | ``make instance `Pricing.Total` on `Order` `` |
| [Move static member](refactorings/move-static-member.md) | ``move `Order.Tax` -> `Pricing.Tax` `` |
| [Replace Duplicate Method with Call](refactorings/replace-duplicate-method.md) | ``replace `Order.Sum` with `Order.Total` `` |
| [Replace parameter with value](refactorings/replace-parameter-with-value.md) | ``replace parameter `rate` of `Order.Total` with value `` |
| [Return from each branch](refactorings/return-from-each-branch.md) | ``return from each branch in `Order.Total` `` |
| [Unroll loop](refactorings/unroll-loop.md) | ``unroll loop in `Order.Total` `` |

Every subject starts with the prefix `. r ` (unless the prefix is turned off, see below).
The body and trailers are as below.

## Body and trailers

- The `Refactor:` trailer is machine-readable.
  Reviewers or CI can replay the refactoring on the parent commit and confirm the diff matches exactly (`riktig-cs verify-commit <sha>`).
- Batch results produce one message with one trailer per action.
- Tools warn when a working tree mixes a refactoring with other changes, and suggest committing them separately.
  A commit that mixes them is no longer `. r`.
- Projects that don't use Arlo's Commit Notation can turn off the prefix.
