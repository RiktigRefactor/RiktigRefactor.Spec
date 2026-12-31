# Commit messages

Every successful refactoring has a suggested message in [Arlo's Commit Notation](https://github.com/RefactoringCombos/ArlosCommitNotation).
The command line includes it only with `--commit-message` or `--commit` (it can require running the refactoring again); an [MCP](library-cli-mcp-and-editor-interfaces.md#mcp) result always does.

A trusted automated tool's refactoring is provable, so the risk level is `.` and the intention `r`, except for [`allow…` options](#results-that-rely-on-an-allow-option), [warnings](#results-that-warn-that-something-may-break) and [comment changes](#comment-changes):

```text
. r Rename `Order.Totl` -> `Order.Total`

Behavior-preserving Rename across 7 files (14 references).

Refactor: rename csharp src/Order.cs:12:17 {"newName":"Total"}
Refactor-Tool: riktig-cs 1.4.0
```

## Subject

Terse: the refactoring's name, then the names involved in backticks, `->` between before and after.
Names are short but clear, e.g. `Type.member`, in the language's syntax.
Each tool chooses whether to include the namespace or package.

| Refactoring | Subject template |
| --- | --- |
| [Rename](refactorings/rename.md) | ``Rename `Order.Totl` -> `Order.Total` `` |
| [Add Override Marker](refactorings/add-override-marker.md) | ``Add Override Marker to `Order.Total` `` |
| [Add Type Annotation](refactorings/add-type-annotation.md) | ``Add Type Annotations to `Order.Total` `` |
| [Change Type Annotation](refactorings/change-type-annotation.md) | ``Change Type Annotations of `Order.Total` `` |
| [Extract Constant](refactorings/extract-constant.md) | ``Extract Constant `Pricing.TaxRate` `` |
| [Extract Variable](refactorings/extract-variable.md) | ``Extract Variable `subtotal` in `Order.Total` `` |
| [Extract Non-capturing Lambda / IIFE](refactorings/extract-iife.md) | ``Extract IIFE in `Order.Total` `` |
| [Extract Method](refactorings/extract-method.md) | ``Extract Method `Order.ComputeTax` from `Order.Total` `` |
| [Extract Object from Arguments](refactorings/extract-object-from-arguments.md) | ``Extract Object `Money` from Arguments of `Order.Add` `` |
| [Inline Function](refactorings/inline-function.md) | ``Inline Function `Order.Total` `` |
| Inline Variable | ``Inline Variable `subtotal` in `Order.Total` `` |
| [Introduce Parameter](refactorings/introduce-parameter.md) | ``Introduce Parameter `rate` of `Order.Total` `` |
| [Make Method Static](refactorings/make-method-static.md) | ``Make Static `Order.Total` `` |
| [Convert Static Method to Instance Method](refactorings/convert-to-instance-method.md) | ``Make Instance `Pricing.Total` on `Order` `` |
| [Move Static Member](refactorings/move-static-member.md) | ``Move `Order.Tax` -> `Pricing.Tax` `` |
| Remove Dead Assignment | ``Remove Dead Assignment `subtotal` in `Order.Total` `` |
| [Remove Unused Returned Value](refactorings/remove-unused-returned-value.md) | ``Remove Unused Returned Value `lead` of `Order.Endgame` `` |
| [Reorder Parameters](refactorings/reorder-parameters.md) | ``Reorder Parameters of `Order.Quote` `` |
| [Replace Duplicate Method with Call](refactorings/replace-duplicate-method.md) | ``Replace Duplicate `Order.Sum` with `Order.Total` `` |
| [Replace Parameter with Value](refactorings/replace-parameter-with-value.md) | ``Replace Parameter `rate` of `Order.Total` with Value`` |
| [Split Variable](refactorings/split-variable.md) | ``Split Variable `tax` from `Order.Total.amount` `` |

The rest are ``<name> in `Order.Total` ``, where `<name>` is the refactoring's name: [Chain Exclusive Ifs](refactorings/chain-exclusive-ifs.md), [Change Comment](refactorings/change-comment.md), [Collapse Else-If](refactorings/collapse-else-if.md), [Consolidate Duplicate Conditional Fragments](refactorings/consolidate-duplicate-conditional-fragments.md), [Expand Else-If](refactorings/collapse-else-if.md#expand-else-if), [Introduce Empty Conditional](refactorings/introduce-empty-conditional.md), [Join Nested Ifs](refactorings/join-nested-ifs.md), [Move Statement into Branches](refactorings/move-statement-into-branches.md), [Remove Comment](refactorings/change-comment.md), [Remove Empty Conditional](refactorings/remove-empty-conditional.md), [Replace Condition with Known Value](refactorings/replace-condition-with-known-value.md), [Return from Each Branch](refactorings/return-from-each-branch.md), [Simplify Constant Condition](refactorings/simplify-constant-condition.md), [Split And-Condition](refactorings/split-and-condition.md), [Unroll Loop](refactorings/unroll-loop.md).

## Comment changes

[Change Comment and Remove Comment](refactorings/change-comment.md) have the intention `c`, since only comments change:

```text
. c Remove Comment in `Order.Total`
```

- The prefix is `! c` where another refactoring would have `! r`.
- The subject names the declaration the comment is directly above, with no blank line between, such as the method below a `///` comment.
  Otherwise, the innermost declaration around the comment, or, when there is none, the file, relative to the workspace root.
- `tool-may-read-comment` does not change the prefix; the body names it after the usual line: `Other tools may be affected: warned tool-may-read-comment.`

## Results that rely on an `allow…` option

A result that would have been refused without an `allow…` option (such as `allowDynamicAccess`) is not a provable refactoring, so its prefix is `! r`:

```text
! r Reorder Parameters of `Order.Quote`

Reorder Parameters across 3 files (5 references).
Behavior may change: relied on allowEvaluationOrderChanges.
```

- This holds for every option whose name starts with `allow`, in every refactoring, and for [`trustTypeHints`](correctness-and-refusal-principles.md#trusted-type-hints).
- An option given but not needed changes nothing: the prefix stays `. r`.
- The body names each option relied on, and does not say "Behavior-preserving".

## Results that warn that something may break

A warning that the tool could not check everything that may use the changed code also makes the prefix `! r`, and the body names the warnings instead of saying "Behavior-preserving":

```text
! r Rename `Order.Totl` -> `Order.Total`

Rename across 7 files (14 references).
Behavior may change: warned framework-may-use, visible-outside-workspace.
```

- This holds for `framework-may-use`, `dynamic-access`, and a language's own warnings that code may stop working.
- It does not hold for a warning about something else, such as `comment-lost` or `commit-failed`.
- `visible-outside-workspace` alone leaves `. r`, since almost every change to a public declaration has it; the body names it after the usual line:

  ```text
  Behavior-preserving Rename across 7 files (14 references).
  Code outside the workspace may be affected: warned visible-outside-workspace.
  ```

  With a warning that does change the prefix, or an `allow…` option, it goes in the `Behavior may change:` line.
- The body names each code once, in alphabetical order.
- With an `allow…` option too, one line names both: `Behavior may change: relied on allowDynamicAccess; warned dynamic-access.`

## Body and trailers

- The body names the refactoring in Title Case, as under [Subject](#subject).
- The `Refactor:` trailer is machine-readable, one format for all: refactoring, language, location, and the request's [`options`](request-and-result-protocol.md#request) as JSON on one line.
  - Location: the file, relative to the workspace root with `/`, then `:line:column`, and `-line:column` for the end of a selection.
  - JSON: the options the request gave, with sorted keys, no spaces outside strings, and only the escapes JSON requires (`é` and `<` stay as they are).
    Left out when there are no options.
  - A `file` in it, such as in `keep` or `additionalOccurrences`, is relative to the workspace root too.
  - Names are as the request gave them; qualified names are in the subject.
  - With `allOccurrences` the occurrences are not listed: a replay finds the same ones.
  - The [`experimental`](correctness-and-refusal-principles.md#experimental-refactorings) opt-in is left out, since it changes no edit; whoever replays gives it.
- Reviewers or CI can replay it on the parent commit and confirm the diff matches exactly (`riktig-cs verify-commit <sha>`).
- In a [result](request-and-result-protocol.md#result), `commit.trailer` holds all trailer lines, `Refactor-Tool:` too, so subject, body and trailer make the complete message.
- Tools warn when a working tree mixes a refactoring with other changes, and suggest separate commits; a mixed commit is no longer `. r`.

## Committing

`--commit` implies `--apply`, then commits with the same message as `--commit-message`.
The message always includes the `Refactor-Tool:` trailer, which shows that Riktig made the commit.
There is no extra body line, and the git author stays whoever runs the tool.

- It refuses, before applying anything, when:
  - the workspace is not a git repository (`not-a-git-repository`);
  - anything in the repository is uncommitted, used by the workspace or not: a staged or unstaged change, or an untracked file (`uncommitted-changes`).
    Only then is the commit exactly what was checked; a build can read any file, so the tool does not pick which matter;
  - version control was told not to look at a file (`git update-index --assume-unchanged` or `--skip-worktree`), or ignores a file the refactoring would edit (`uncommitted-changes`).
    A file left out by a sparse checkout does not count, nor does any other ignored file.
- It never amends, pushes, or skips hooks (no `--no-verify`).
- If applying succeeds but the commit fails (e.g. a hook rejects it), the edits stay applied and the edited files stay staged, as git leaves them.
  The result is `success` with the edits, plus a warning `commit-failed` with git's output, and the command exits with status 3, which nothing else uses.
