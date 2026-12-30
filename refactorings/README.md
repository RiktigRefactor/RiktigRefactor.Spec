# Refactorings

The one list of the refactorings in this spec.
Each page has the options and the rules.
[When and why to refactor](when-and-why.md) helps to choose one.
The [recipes](recipes.md) combine several of them, by the problem that you see in the code.
The tool for [Python 2](https://github.com/RiktigRefactor/RiktigRefactor.Python2) has a short list of refactorings on purpose.
The CLI command has the name in the table, and the MCP tool has the same name with `_` for `-`.

| Refactoring | Name | Location |
| --- | --- | --- |
| [Add Override Marker](add-override-marker.md) | `add-override-marker` | cursor |
| [Add Type Annotation](add-type-annotation.md) | `add-type-annotation` | cursor |
| [Chain Exclusive Ifs](chain-exclusive-ifs.md) | `chain-exclusive-ifs` | cursor |
| [Change Comment](change-comment.md) | `change-comment` | range |
| [Change Type Annotation](change-type-annotation.md) | `change-type-annotation` | cursor |
| [Collapse Else-If](collapse-else-if.md) | `collapse-else-if` | cursor |
| [Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md) | `consolidate-duplicate-conditional-fragments` | cursor |
| [Convert Static Method to Instance Method](convert-to-instance-method.md) | `convert-to-instance-method` | cursor |
| [Expand Else-If](collapse-else-if.md#expand-else-if) | `expand-else-if` | cursor |
| [Extract Constant](extract-constant.md) | `extract-constant` | range |
| [Extract Non-capturing Lambda / IIFE](extract-iife.md) | `extract-iife` | range |
| [Extract Method](extract-method.md) | `extract-method` | range |
| [Extract Object from Arguments](extract-object-from-arguments.md) | `extract-object-from-arguments` | cursor |
| [Extract Variable](extract-variable.md) | `extract-variable` | range |
| [Inline Function](inline-function.md) | `inline-function` | cursor |
| [Introduce Empty Conditional](introduce-empty-conditional.md) | `introduce-empty-conditional` | cursor |
| [Introduce Parameter](introduce-parameter.md) | `introduce-parameter` | range |
| [Join Nested Ifs](join-nested-ifs.md) | `join-nested-ifs` | cursor |
| [Make Method Static](make-method-static.md) | `make-method-static` | cursor |
| [Move Statement into Branches](move-statement-into-branches.md) | `move-statement-into-branches` | cursor |
| [Move Static Member](move-static-member.md) | `move-static-member` | cursor |
| [Remove Comment](change-comment.md) | `remove-comment` | range |
| [Remove Empty Conditional](remove-empty-conditional.md) | `remove-empty-conditional` | cursor |
| [Remove Unused Returned Value](remove-unused-returned-value.md) | `remove-unused-returned-value` | cursor |
| [Rename](rename.md) | `rename` | cursor |
| [Reorder Parameters](reorder-parameters.md) | `reorder-parameters` | cursor |
| [Replace Condition with Known Value](replace-condition-with-known-value.md) | `replace-condition-with-known-value` | range |
| [Replace Duplicate Method with Call](replace-duplicate-method.md) | `replace-duplicate-method` | cursor on the duplicate, and `keep`: a cursor on the method to keep |
| [Replace Parameter with Value](replace-parameter-with-value.md) | `replace-parameter-with-value` | cursor |
| [Return from Each Branch](return-from-each-branch.md) | `return-from-each-branch` | cursor |
| [Simplify Constant Condition](simplify-constant-condition.md) | `simplify-constant-condition` | cursor |
| [Split And-Condition](split-and-condition.md) | `split-and-condition` | cursor |
| [Split Variable](split-variable.md) | `split-variable` | cursor |
| [Unroll Loop](unroll-loop.md) | `unroll-loop` | cursor |
