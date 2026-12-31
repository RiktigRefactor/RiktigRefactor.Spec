# Commit messages

Every successful refactoring has a suggested commit message in [Arlo's Commit Notation](https://github.com/RefactoringCombos/ArlosCommitNotation).
On the command line, a result includes it only with `--commit-message` or `--commit`, because working it out can mean running the refactoring again.
A result from the [MCP server](library-cli-mcp-and-editor-interfaces.md#mcp) always includes it, because the agent makes the commit.

A refactoring done by a trusted automated tool is a provable refactoring, so the risk level is `.` and the intention is `r`, unless the result [relies on an `allow…` option](#results-that-rely-on-an-allow-option) or [warns that something may break](#results-that-warn-that-something-may-break):

```text
. r Rename `Order.Totl` -> `Order.Total`

Behavior-preserving Rename across 7 files (14 references).

Refactor: rename csharp src/Order.cs:12:17 {"newName":"Total"}
Refactor-Tool: riktig-cs 1.4.0
```

## Subject

The subject is terse: the refactoring's name, then the names involved in backticks, with `->` between a before and an after.
Names are qualified (`Type.member`, in the language's own syntax), so they are unambiguous.
Each tool chooses whether to include the namespace or package.

| Refactoring | Subject template |
| --- | --- |
| [Rename](refactorings/rename.md) | ``Rename `Order.Totl` -> `Order.Total` `` |
| [Add Override Marker](refactorings/add-override-marker.md) | ``Add Override Marker to `Order.Total` `` |
| [Add Type Annotation](refactorings/add-type-annotation.md) | ``Add Type Annotations to `Order.Total` `` |
| [Chain Exclusive Ifs](refactorings/chain-exclusive-ifs.md) | ``Chain Exclusive Ifs in `Order.Total` `` |
| [Change Comment](refactorings/change-comment.md) | ``Change Comment in `Order.Total` `` |
| [Change Type Annotation](refactorings/change-type-annotation.md) | ``Change Type Annotations of `Order.Total` `` |
| [Collapse Else-If](refactorings/collapse-else-if.md) | ``Collapse Else-If in `Order.Total` `` |
| [Consolidate Duplicate Conditional Fragments](refactorings/consolidate-duplicate-conditional-fragments.md) | ``Consolidate Duplicate Conditional Fragments in `Order.Total` `` |
| [Expand Else-If](refactorings/collapse-else-if.md#expand-else-if) | ``Expand Else-If in `Order.Total` `` |
| [Extract Constant](refactorings/extract-constant.md) | ``Extract Constant `Pricing.TaxRate` `` |
| [Extract Variable](refactorings/extract-variable.md) | ``Extract Variable `subtotal` in `Order.Total` `` |
| [Extract Non-capturing Lambda / IIFE](refactorings/extract-iife.md) | ``Extract IIFE in `Order.Total` `` |
| [Extract Method](refactorings/extract-method.md) | ``Extract Method `Order.ComputeTax` from `Order.Total` `` |
| [Extract Object from Arguments](refactorings/extract-object-from-arguments.md) | ``Extract Object `Money` from Arguments of `Order.Add` `` |
| [Inline Function](refactorings/inline-function.md) | ``Inline Function `Order.Total` `` |
| Inline Variable | ``Inline Variable `subtotal` in `Order.Total` `` |
| [Introduce Empty Conditional](refactorings/introduce-empty-conditional.md) | ``Introduce Empty Conditional in `Order.Total` `` |
| [Introduce Parameter](refactorings/introduce-parameter.md) | ``Introduce Parameter `rate` of `Order.Total` `` |
| [Join Nested Ifs](refactorings/join-nested-ifs.md) | ``Join Nested Ifs in `Order.Total` `` |
| [Make Method Static](refactorings/make-method-static.md) | ``Make Static `Order.Total` `` |
| [Convert Static Method to Instance Method](refactorings/convert-to-instance-method.md) | ``Make Instance `Pricing.Total` on `Order` `` |
| [Move Statement into Branches](refactorings/move-statement-into-branches.md) | ``Move Statement into Branches in `Order.Total` `` |
| [Move Static Member](refactorings/move-static-member.md) | ``Move `Order.Tax` -> `Pricing.Tax` `` |
| Remove Dead Assignment | ``Remove Dead Assignment `subtotal` in `Order.Total` `` |
| [Remove Comment](refactorings/change-comment.md) | ``Remove Comment in `Order.Total` `` |
| [Remove Empty Conditional](refactorings/remove-empty-conditional.md) | ``Remove Empty Conditional in `Order.Total` `` |
| [Remove Unused Returned Value](refactorings/remove-unused-returned-value.md) | ``Remove Unused Returned Value `lead` of `Order.Endgame` `` |
| [Reorder Parameters](refactorings/reorder-parameters.md) | ``Reorder Parameters of `Order.Quote` `` |
| [Replace Condition with Known Value](refactorings/replace-condition-with-known-value.md) | ``Replace Condition with Known Value in `Order.Total` `` |
| [Replace Duplicate Method with Call](refactorings/replace-duplicate-method.md) | ``Replace Duplicate `Order.Sum` with `Order.Total` `` |
| [Replace Parameter with Value](refactorings/replace-parameter-with-value.md) | ``Replace Parameter `rate` of `Order.Total` with Value`` |
| [Return from Each Branch](refactorings/return-from-each-branch.md) | ``Return from Each Branch in `Order.Total` `` |
| [Simplify Constant Condition](refactorings/simplify-constant-condition.md) | ``Simplify Constant Condition in `Order.Total` `` |
| [Split And-Condition](refactorings/split-and-condition.md) | ``Split And-Condition in `Order.Total` `` |
| [Split Variable](refactorings/split-variable.md) | ``Split Variable `tax` from `Order.Total.amount` `` |
| [Unroll Loop](refactorings/unroll-loop.md) | ``Unroll Loop in `Order.Total` `` |

Every subject starts with the prefix `. r`, or `! r` when the result relies on an `allow…` option or warns that something may break.
[Comment changes](#comment-changes) have `c` instead of `r`.
The body and trailers are as below.

## Comment changes

[Change Comment and Remove Comment](refactorings/change-comment.md) have the intention `c`, for a change of comments only, because they don't change the structure of the code:

```text
. c Remove Comment in `Order.Total`
```

- The prefix is `! c` where another refactoring would have `! r`.
- The subject names the declaration that the comment is directly above, with no blank line between them, such as the method below a `///` comment.
  Otherwise, it names the innermost declaration around the comment, or the file, relative to the workspace root, when there is none.
- The warning `tool-may-read-comment` does not change the prefix, since the program is the same.
  The body names it after the usual line: `Other tools may be affected: warned tool-may-read-comment.`

## Results that rely on an `allow…` option

An option such as `allowEvaluationOrderChanges` or `allowDynamicAccess` lets the tool proceed where it cannot prove that behavior is preserved.
A result that would have been refused without such an option is not a provable refactoring, so its prefix is `! r`:

```text
! r Reorder Parameters of `Order.Quote`

Reorder Parameters across 3 files (5 references).
Behavior may change: relied on allowEvaluationOrderChanges.
```

- This holds for every option whose name starts with `allow`, in every refactoring, and for [`trustTypeHints`](correctness-and-refusal-principles.md#trusted-type-hints).
- An option that was given but not needed changes nothing: the prefix stays `. r`.
- The body names each option that the result relied on, and does not say "Behavior-preserving".
  When either of two options would have been enough, naming one of them is too.

## Results that warn that something may break

A warning can say that the tool could not check everything that may use the changed code.
Such a result is not a provable refactoring either, so its prefix is `! r`, and the body names the warnings instead of saying "Behavior-preserving":

```text
! r Rename `Order.Totl` -> `Order.Total`

Rename across 7 files (14 references).
Behavior may change: warned framework-may-use, visible-outside-workspace.
```

- This holds for `framework-may-use` and `dynamic-access`, and for a language's own warnings that code may stop working.
- `visible-outside-workspace` alone does not change the prefix, since almost every change to a public declaration has it.
  The prefix stays `. r`, and the body names the warning after the usual line:

  ```text
  Behavior-preserving Rename across 7 files (14 references).
  Code outside the workspace may be affected: warned visible-outside-workspace.
  ```

  Together with a warning that does change the prefix, or an `allow…` option, it is named in the `Behavior may change:` line, as above.
- It does not hold for a warning about something else, such as `comment-lost` or `commit-failed`.
- The body names each code once, in alphabetical order.
- When the result also relies on an `allow…` option, the line names both: `Behavior may change: relied on allowDynamicAccess; warned dynamic-access.`

## Body and trailers

- The body names the refactoring in Title Case, as in the subject table's first column.
- The `Refactor:` trailer is machine-readable, with one format for every refactoring and language: the refactoring, the language, the location, and the request's [`options`](request-and-result-protocol.md) as JSON on one line.
  The location is the file, relative to the workspace root and with `/`, then `:line:column`, and `-line:column` for the end of a selection.
  The JSON holds the options that the request gave, with sorted keys, no spaces outside strings, and only the escapes that JSON requires, so `é` and `<` stay as they are.
  It is left out when there are no options.
  A `file` in it, such as in `keep` or `additionalOccurrences`, is relative to the workspace root too.
  Names in it are as the request gave them; qualified names are in the subject.
  With `allOccurrences` it does not list the occurrences: a replay finds the same ones.
  Reviewers or CI can replay the refactoring on the parent commit and confirm the diff matches exactly (`riktig-cs verify-commit <sha>`).
  It leaves out the [`experimental`](correctness-and-refusal-principles.md#experimental-refactorings) opt-in, which changes no edit; whoever replays it gives the opt-in.
- In a [result](request-and-result-protocol.md#result), `commit.trailer` holds all the trailer lines, `Refactor-Tool:` too, so that the subject, body and trailer make the complete message.
- Tools warn when a working tree mixes a refactoring with other changes, and suggest committing them separately.
  A commit that mixes them is no longer `. r`.

## Committing

`--commit` implies `--apply`, then commits the result with the same message as `--commit-message`.
The message always includes the `Refactor-Tool:` trailer, which is how the commit shows that Riktig made it.
There is no extra line in the body, and the git author stays whoever runs the tool.

- It stages and commits only the files the refactoring edited, never anything else in the tree.
- It refuses, before applying anything, when:
  - the workspace is not a git repository (`not-a-git-repository`);
  - anything in the repository is not committed, whether the workspace uses it or not: a staged or unstaged change, or an untracked file (`uncommitted-changes`).
    The tool checked the change with the files on disk, so only then is the commit exactly what was checked, and `. r` true.
    It does not try to tell which files matter, because a build can read any file;
  - version control was told not to look at a file, with `git update-index --assume-unchanged` or `--skip-worktree`, so that a change in it would not show, or ignores a file that the refactoring would edit (`uncommitted-changes`).
    A file that a sparse checkout leaves out does not count, and neither does any other ignored file.
- It never amends, never pushes, and never skips hooks (no `--no-verify`).
- If applying succeeds but the commit fails, for example because a hook rejects it, the edits stay applied and are not rolled back, and the edited files stay staged, as git leaves them, ready to commit once the cause is fixed.
  The result is `success` with the edits, plus a warning `commit-failed` whose message holds git's output.
  The command exits with status 3, which nothing else uses, so callers can tell that the files changed but no commit was made.
