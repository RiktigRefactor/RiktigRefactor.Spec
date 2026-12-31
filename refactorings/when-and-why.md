# When and why to refactor

Which refactoring to use, and when to leave the code alone, for people and AI agents.
Each one's [page](README.md) has its rules and refusals; [recipes](recipes.md) combine several.

## Why use the tool

A refactoring changes how code is written, not what it does.
The tool needs no tests: it proves the change safe, or refuses.
So it also works on code that has none.

- Use the tool for every change one of these refactorings covers, even an easy-looking edit.
- Refactor for a reason: to ease the next change, make code testable, record your understanding, reduce duplication, or let one team own code.
- Refactor first, then change behavior, in separate commits.
- Take small steps, each committed.
- When the user asked only for a fix or a feature, make only the refactorings it needs, and say which.

## With the CLI or with MCP

Both do the same, and names map: `extract-method` is the MCP tool `extract_method`, and `--new-name` is `newName` in its `options`.

1. Choose a refactoring, and check in CLI `--help` or MCP `list_refactorings` that the language's tool has it, and whether it is [experimental](../correctness-and-refusal-principles.md#experimental-refactorings).
   Don't opt in to an experimental one without telling the user, and review its result.
1. Point at the code with a [`selectionPattern`](../request-and-result-protocol.md#locating-by-pattern).
1. Read the preview, or apply at once (`--apply`, `apply: true`) and read the diff.
   The tool doesn't show that the new name is good or that you chose the right code.
1. Read the warnings.
   [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace) means callers in other repositories may need the same change.
1. Commit it alone, with the message the tool suggests.

When the tool refuses, something in the code may depend on what you want to change:

- Do what its suggestion says, often another selection or a refactoring to do first; `explain-refusal` (`explain_refusal`) says more.
- An `allow…` option gives up a guarantee, so ask the user first.
- Don't make the same change by hand without telling the user that nothing has checked it.

## By goal

| You want to | Use |
| --- | --- |
| Say what something is | [Rename](rename.md), [Extract Variable](extract-variable.md), [Extract Constant](extract-constant.md) |
| Shorten a long function | [Extract Method](extract-method.md), after [Split Variable](split-variable.md) or [Extract IIFE](extract-iife.md) where it is refused |
| Test one part of a function | [Extract Method](extract-method.md), then [Make Method Static](make-method-static.md) if it needs no object |
| Put behavior where its data is | [Make Method Static](make-method-static.md), [Move Static Member](move-static-member.md), [Convert Static Method to Instance Method](convert-to-instance-method.md) |
| Remove duplication | [Replace Duplicate Method with Call](replace-duplicate-method.md), [Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md), [Extract Constant](extract-constant.md) |
| Simplify a signature | [Extract Object from Arguments](extract-object-from-arguments.md), [Replace Parameter with Value](replace-parameter-with-value.md), [Reorder Parameters](reorder-parameters.md), [Remove Unused Returned Value](remove-unused-returned-value.md) |
| Let callers choose what a function has fixed | [Introduce Parameter](introduce-parameter.md) |
| Say what type something has | [Add Type Annotation](add-type-annotation.md), [Change Type Annotation](change-type-annotation.md) |
| Say that a method overrides another | [Add Override Marker](add-override-marker.md) |
| Remove or correct a comment | [Remove Comment, Change Comment](change-comment.md) |
| Untangle conditions | [Split And-Condition](split-and-condition.md), [Join Nested Ifs](join-nested-ifs.md), [Chain Exclusive Ifs](chain-exclusive-ifs.md), [Return from Each Branch](return-from-each-branch.md), [Collapse Else-If](collapse-else-if.md), [Remove Empty Conditional](remove-empty-conditional.md) |
| Specialize code for one case, then simplify it | [Inline Function](inline-function.md), [Unroll Loop](unroll-loop.md), [Simplify Constant Condition](simplify-constant-condition.md) |
| Give each case of a nested tangle its own branch | [Lift the condition](recipes.md#the-same-condition-is-tested-again-and-again-in-nested-code) |
| Remove a needless layer | [Inline Function](inline-function.md) |

## Names

| Refactoring | When | Not when |
| --- | --- | --- |
| [Rename](rename.md) | A name is wrong, vague, abbreviated or outdated, or you had to read the code to learn what it means | You don't know yet what the thing does: read or extract first, or take an honest name such as `parseAndSave`, which shows what to split next |
| [Extract Variable](extract-variable.md) | An expression takes thought to read, or part of a long statement deserves a name; before [Reorder Parameters](reorder-parameters.md) when argument order matters; with `allOccurrences`, to give a repeated expression one place to change (if its value changes in between, [Extract IIFE](extract-iife.md#all-occurrences) with `allOccurrences`) | The best name only repeats the expression |
| [Extract Constant](extract-constant.md) | A literal means something its value doesn't tell, or one fact is written in several places. `allOccurrences` if the literal is the same fact everywhere in the file, `additionalOccurrences` if only some are | Equal literals mean different things |
| [Split Variable](split-variable.md) | One variable, such as `temp` or `result`, holds different things one after another, also when that blocks an extraction | It collects one result over several assignments, such as a sum |

## Comments

| Refactoring | When | Not when |
| --- | --- | --- |
| [Change Comment, Remove Comment](change-comment.md) | A comment says what the code says, is wrong, or is commented-out code | It says why, which the code can't. If a better name or an extracted method could say it, do that first, then remove it |

## Functions

| Refactoring | When | Not when |
| --- | --- | --- |
| [Extract Method](extract-method.md) | Part of a function does one thing you can name, a comment introduces a block, or you want to test or reuse a part | There is no good name, or the part needs most of the function's variables: select another part, or [split variables](split-variable.md) first |
| [Extract Non-capturing Lambda / IIFE](extract-iife.md) | To see what a block of a long function reads and writes before deciding where it belongs, or when the function must keep it for now. A step on the way, seldom a good end | You already have a name for it: use [Extract Method](extract-method.md) |
| [Inline Function](inline-function.md) | The body says as much as the name, a function was cut at the wrong place, or one call needs its own version | The function names a concept, or many callers would each get a long body |
| [Return from Each Branch](return-from-each-branch.md) | Each branch only sets a variable that is returned right after | More code will have to run after the branches |

## Signatures

| Refactoring | When | Not when |
| --- | --- | --- |
| [Extract Object from Arguments](extract-object-from-arguments.md) | The same parameters travel together, or the list is too long to read | They have nothing in common but the function |
| [Replace Parameter with Value](replace-parameter-with-value.md) | Every call passes the same literal; branches on it may then be [constant](simplify-constant-condition.md) | Callers outside the workspace pass something else |
| [Introduce Parameter](introduce-parameter.md) | A test or new caller needs another value than the body's, such as a rate, a clock or a framework's global. `useDefaultValue` gives callers you don't know a default | Every caller would pass the same value for good |
| [Add Type Annotation](add-type-annotation.md) | A type checker or reader must guess what a function takes and returns (Python); other refactorings can then [trust the types](../correctness-and-refusal-principles.md) | You don't know the type. The tool doesn't check it, so run a type checker afterwards |
| [Change Type Annotation](change-type-annotation.md) | A type says too little, such as `Any`, `dict`, or a base class where only one subclass is possible (Python) | The type is wrong because the code is: correct the code first |
| [Add Override Marker](add-override-marker.md) | A method overrides a base class method without saying so, or a compiler or type checker is to require the marker everywhere | The project has no type checker and no reader who knows the marker (Python) |
| [Remove Unused Returned Value](remove-unused-returned-value.md) | A function returns several values and nobody reads one, often after [Extract Method](extract-method.md) | The variable keeps something alive, such as a temporary directory |
| [Reorder Parameters](reorder-parameters.md) | The order surprises callers, differs from similar functions, or must change before another step, such as making the first parameter the receiver | Outside callers exist and the parameters have the same type: their calls still compile, with the values swapped |

## Where code lives

| Refactoring | When | Not when |
| --- | --- | --- |
| [Make Method Static](make-method-static.md) | A method uses little of its object, is to move to another type, or is hard to test because the object is hard to create | It belongs to its object and stays there |
| [Move Static Member](move-static-member.md) | A function or constant is used more by another type or module, or a file holds unrelated things | The new place would have to depend on the old one |
| [Convert Static Method to Instance Method](convert-to-instance-method.md) | A static method works mostly on one parameter, whose type is yours to change | The type shouldn't know about the concern, such as a data type and a report about it |
| [Replace Duplicate Method with Call](replace-duplicate-method.md) | Two methods are the same but for names, comments and layout | They are equal by accident, and will change for different reasons |

## Conditions and loops

| Refactoring | When | Not when |
| --- | --- | --- |
| [Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md) | Every branch ends with the same statement | The branches are about to go different ways |
| [Move Statement into Branches](move-statement-into-branches.md) | A statement after an `if` is to differ between the branches, or could be simplified in each | It is the same for every case and will stay so |
| [Split And-Condition](split-and-condition.md) | One part needs a branch, message or comment of its own, or a test should show which part failed | You only want it shorter: the nested form is longer |
| [Join Nested Ifs](join-nested-ifs.md) | An `if` holds only another `if`; the joined condition can be named with [Extract Variable](extract-variable.md) | Something will go between the two |
| [Chain Exclusive Ifs](chain-exclusive-ifs.md) | Ifs in a row compare one variable with different values | The bodies are meant to be independent rules that only happen to exclude each other today |
| [Simplify Constant Condition](simplify-constant-condition.md) | A condition is made of literals, mostly after another refactoring wrote a value in place of a name | It is a switch that someone edits by hand: ask first |
| [Introduce Empty Conditional](introduce-empty-conditional.md) | Code further down tests the same condition in several places, and each case would be clear on its own | The condition matters in one place only |
| [Replace Condition with Known Value](replace-condition-with-known-value.md) | A branch tests again what the `if` around it tested, mostly after [Move Statement into Branches](move-statement-into-branches.md); [Simplify Constant Condition](simplify-constant-condition.md) then removes the dead code | Something will change the variable in between |
| [Unroll Loop](unroll-loop.md) | A loop over a few fixed values treats some differently, or its index makes the body hard to follow | The passes are alike |

## Common sequences

The [recipes](recipes.md) have more, including [removing a flag](recipes.md#every-call-passes-the-same-flag) that every call sets the same way.

- Move behavior to its data:
  [Extract Method](extract-method.md) on the part that uses another object; [Make Method Static](make-method-static.md) if that made an instance method; [Convert Static Method to Instance Method](convert-to-instance-method.md) with the other object as receiver; [Rename](rename.md), as the type's name need no longer be in the method's.
- Get part of a long function under test:
  [Split Variable](split-variable.md) where a variable has several meanings; [Extract Method](extract-method.md) on the calculation, leaving input and output outside; [Make Method Static](make-method-static.md), so a test needs no object.
- Turn repeated code into data:
  [Unroll Loop](unroll-loop.md) or [Inline Function](inline-function.md) to put the copies next to each other; simplify each, and [rename](rename.md) until equal things look equal; [Extract Method](extract-method.md) on one copy, with what differs as parameters.

## What the tools cannot do yet

Do these by hand, and say so: near-duplicates, extracting a class or an interface, moving instance state or types, replacing a global with a parameter, and replacing a conditional with polymorphism.
Do the steps before and after them with the tool, so that the part without a proof is small.
