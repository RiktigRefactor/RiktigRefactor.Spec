# When and why to refactor

Which refactoring to use, what it gains, and when to leave the code alone, for people and for AI agents.
What each one does exactly, and what it refuses, is on its [page](README.md).

For a problem that takes several refactorings, see the [recipes](recipes.md).

## Why use the tool

A refactoring changes how code is written, and not what it does.
Done by hand, refactoring needs tests to catch mistakes, but tests are usually incomplete and expectations for refactoring correctness are very high.
The tool needs no tests: it proves the change safe, or refuses.
So it also works on the code that needs it most: code which has no tests.

- Use the tool for every change that one of these refactorings covers, even when the edit looks easy.
- Refactor for a reason, for example to make the next change easy, to make code testable, to record your understanding, to reduce duplication, or to let one team own code.
- Refactor first, then change behavior, in separate commits.
  A reviewer can then skip or skim the first and read the second more easily.
- Take small steps.
  Several refactorings in a row, each committed, are easier to follow and to undo than one big change.
- When the user asked only for a fix or a feature, make only the refactorings that it needs, and say which.

## With the CLI or with MCP

The two do the same, and the names map to each other: `extract-method` is the MCP tool `extract_method`, and `--new-name` is `newName` in its `options`.

1. Choose the refactoring below, and check that the language's tool has it, and whether it is [experimental](../correctness-and-refusal-principles.md#experimental-refactorings): CLI `--help`, MCP `list_refactorings`.
   Do not opt in to an experimental one without telling the user, and review its result.
1. Point at the code with a [`selectionPattern`](../request-and-result-protocol.md#locating-by-pattern).
1. Read the preview, or apply at once (`--apply`, `apply: true`) and read the diff.
   The tool shows that behavior is the same, not that the new name is good or that you chose the right code.
1. Read the warnings.
   [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace) means that callers in other repositories may need the same change.
1. When you commit, commit it alone, with the message that the tool suggests.

When the tool refuses:

- Do what its suggestion says: often another selection, or a refactoring to do first.
  `explain-refusal` and `explain_refusal` say more.
- An `allow…` option gives up a guarantee, so ask the user first.
- Do not make the same change by hand without telling the user that nothing has checked it.
- A refusal is a fact about the code: something there may depend on what you want to change.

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

### [Rename](rename.md)

- **When**: a name is wrong, vague or abbreviated, or no longer fits after a change; or you had to read the code to learn what a name means.
- **Why**: names are what readers see first, and a search and replace also changes strings and other symbols with that name, and misses overrides.
- **Not when**: you do not know yet what the thing does.
  Read or extract first, or take an honest name such as `parseAndSave`, which shows what to split next.

### [Extract Variable](extract-variable.md)

- **When**: an expression takes thought to read, or a part of a long statement deserves a name; also before [Reorder Parameters](reorder-parameters.md), when the order of the arguments matters.
- **Why**: the name explains the expression without a comment, and a debugger can show the value.
- **For duplication**: with `allOccurrences`, an expression that is written several times in a function has one place to change.
  Where its value changes in between, [Extract IIFE](extract-iife.md#all-occurrences) with `allOccurrences` does that with a function.
- **Not when**: the best name only repeats the expression.

### [Extract Constant](extract-constant.md)

- **When**: a literal has a meaning that its value does not tell, or the same fact is written in several places.
- **Why**: the fact has a name, and one place to change.
- **Not when**: equal literals mean different things.
  Give `allOccurrences` when the literal is the same fact everywhere in the file, and `additionalOccurrences` when only some are.

### [Split Variable](split-variable.md)

- **When**: one variable holds different things one after another, such as `temp` or `result`.
- **Why**: each value gets a name of its own, and an extraction that was refused for the shared variable becomes possible.
- **Not when**: the variable collects one result over several assignments, such as a sum.

## Comments

### [Change Comment and Remove Comment](change-comment.md)

- **When**: a comment says what the code says, is wrong, or is code that was commented out.
- **Why**: a reader has less to read, and nothing false; the commit is proven to change no code.
- **Not when**: the comment says why, which the code can't.
  If a better name or an extracted method could say it, do that first, then remove the comment.

## Functions

### [Extract Method](extract-method.md)

- **When**: a part of a function does one thing that you can name, a comment introduces a block, or you want to test or reuse a part.
- **Why**: the function reads as a list of steps, and the part's parameters show what it depends on.
- **Not when**: you can find no good name, or the part would need most of the function's variables.
  Select another part, or [split variables](split-variable.md) first.

### [Extract Non-capturing Lambda / IIFE](extract-iife.md)

- **When**: you want to see what a block of a long function reads and writes before deciding where it belongs, or the function around it has to keep it for now.
- **Why**: the block gets a boundary with explicit inputs and outputs, while the code stays in its place.
- **Not when**: you already have a name for it: use [Extract Method](extract-method.md).
  An IIFE is a step on the way, and seldom a good end.

### [Inline Function](inline-function.md)

- **When**: the body says as much as the name, a function was cut at the wrong place, or one call needs its own version of the code.
- **Why**: the code can be read, and divided again, in one place.
- **Not when**: the function names a concept, or many callers would each get a long body.

### [Return from Each Branch](return-from-each-branch.md)

- **When**: each branch only sets a variable that is returned right after.
- **Why**: a reader of one branch is done at its `return`.
- **Not when**: more code will have to run after the branches.

## Signatures

### [Extract Object from Arguments](extract-object-from-arguments.md)

- **When**: the same parameters travel together, or a list of parameters is too long to read.
- **Why**: the group gets a name, and a type to which behavior can move.
- **Not when**: the parameters have nothing in common but the function.

### [Replace Parameter with Value](replace-parameter-with-value.md)

- **When**: every call passes the same literal.
- **Why**: the parameter offers a choice that nobody makes, and branches on it may now be [constant](simplify-constant-condition.md).
- **Not when**: callers outside the workspace pass something else.

### [Introduce Parameter](introduce-parameter.md)

- **When**: a test or a new caller needs another value than the one in the body, such as a rate, a clock or a framework's global.
- **Why**: the choice moves to the callers, and the function depends on less.
- **Not when**: every caller would pass the same value for good.
  Give callers that you do not know a default value, with `useDefaultValue`.

### [Add Type Annotation](add-type-annotation.md)

- **When**: a type checker or a reader has to guess what a function takes and returns (Python).
- **Why**: the checker finds more, and other refactorings can [trust the types](../correctness-and-refusal-principles.md).
- **Not when**: you don't know the type; the tool does not check that it is right, so run a type checker afterwards.

### [Change Type Annotation](change-type-annotation.md)

- **When**: a type says too little, such as `Any`, `dict`, or a base class where only one subclass is possible (Python).
- **Why**: the checker finds more, and no step in between is without a type.
- **Not when**: the type is wrong because the code is; correct the code first.

### [Add Override Marker](add-override-marker.md)

- **When**: a method overrides one of a base class and doesn't say so, or a compiler or type checker is to ask for the marker everywhere.
- **Why**: a reader sees that something else calls the method by this name, and a base method that is renamed or removed becomes an error instead of a method that nobody calls.
- **Not when**: the project has no type checker and no reader who knows the marker (Python): nothing would check it.

### [Remove Unused Returned Value](remove-unused-returned-value.md)

- **When**: a function returns several values and nobody reads one, often after [Extract Method](extract-method.md).
- **Why**: the callers lose a variable that means nothing.
- **Not when**: the variable keeps something alive, such as a temporary directory.

### [Reorder Parameters](reorder-parameters.md)

- **When**: the order surprises callers, differs from similar functions, or must change before another step, such as making the first parameter the receiver.
- **Why**: calls are easier to read, and harder to get wrong.
- **Not when**: outside callers exist and the parameters have the same type, since their calls would still compile, with the values swapped.

## Where code lives

### [Make Method Static](make-method-static.md)

- **When**: a method uses little of its object, is to move to another type, or is hard to test because the object is hard to create.
- **Why**: its dependencies become parameters, and a static method can move.
- **Not when**: the method belongs to its object and stays there.

### [Move Static Member](move-static-member.md)

- **When**: a function or constant is used more by another type or module than by its own, or a file holds unrelated things.
- **Why**: things that change together are together, and a change touches fewer files.
- **Not when**: the new place would have to depend on the old one.

### [Convert Static Method to Instance Method](convert-to-instance-method.md)

- **When**: a static method works mostly on one of its parameters, whose type is yours to change.
- **Why**: behavior is next to its data, and is found on the object.
- **Not when**: the type should not know about this concern, such as a data type and a report about it.

### [Replace Duplicate Method with Call](replace-duplicate-method.md)

- **When**: two methods are the same but for names, comments and layout.
- **Why**: a fix is made once.
- **Not when**: they are equal by accident, and will change for different reasons.

## Conditions and loops

### [Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md)

- **When**: every branch ends with the same statement.
- **Why**: it shows that the statement does not depend on the condition, and the branches keep only what differs.
- **Not when**: the branches are about to go different ways.

### [Move Statement into Branches](move-statement-into-branches.md)

- **When**: a statement after an `if` is to differ between the branches, or could be simplified in each.
- **Why**: each branch then holds the whole case, and can change alone.
- **Not when**: the statement is the same for every case and will stay so: this is the opposite of the refactoring above.

### [Split And-Condition](split-and-condition.md)

- **When**: one part of the condition needs a branch, a message or a comment of its own, or a test should show which part failed.
- **Why**: code can go between the two tests.
- **Not when**: you only want it shorter; the nested form is longer.

### [Join Nested Ifs](join-nested-ifs.md)

- **When**: an `if` holds only another `if`.
- **Why**: one level less, and one condition that can get a name with [Extract Variable](extract-variable.md).
- **Not when**: something will go between the two.

### [Chain Exclusive Ifs](chain-exclusive-ifs.md)

- **When**: ifs in a row compare one variable with different values.
- **Why**: a chain shows that at most one body runs.
- **Not when**: the bodies are meant to be independent rules that only happen to exclude each other today.

### [Simplify Constant Condition](simplify-constant-condition.md)

- **When**: a condition is made of literals, mostly after another refactoring wrote a value in place of a name.
- **Why**: the code that can never run goes away.
- **Not when**: the condition is a switch that someone edits by hand; ask first.

### [Introduce Empty Conditional](introduce-empty-conditional.md)

- **When**: code further down tests the same condition in several places, and each case would be clear on its own.
- **Why**: the branches are the place for a copy of that code for each case.
- **Not when**: the condition matters in one place only.

### [Replace Condition with Known Value](replace-condition-with-known-value.md)

- **When**: a branch tests again what the `if` around it tested, mostly after [Move Statement into Branches](move-statement-into-branches.md).
- **Why**: the condition can never go the other way there, and [Simplify Constant Condition](simplify-constant-condition.md) removes the code that it guards.
- **Not when**: something will change the variable in between.

### [Unroll Loop](unroll-loop.md)

- **When**: a loop with a few fixed values treats some of them differently, or its body is hard to follow because of an index.
- **Why**: each copy can be simplified for its value, and the copies show what really repeats.
- **Not when**: the passes are alike: the loop says that better.

## Common sequences

The [recipes](recipes.md) have more, with code and what may be refused.

Move behavior to its data:

1. [Extract Method](extract-method.md) on the part that uses another object.
1. [Make Method Static](make-method-static.md), if the tool made an instance method.
1. [Convert Static Method to Instance Method](convert-to-instance-method.md), with the other object as the receiver.
1. [Rename](rename.md), as the type's name need not be in the method's name any more.

Get a part of a long function under test:

1. [Split Variable](split-variable.md) where a variable has several meanings.
1. [Extract Method](extract-method.md) on the calculation, leaving input and output outside.
1. [Make Method Static](make-method-static.md), so that a test needs no object.

Remove a flag parameter that every call sets the same way:

1. [Replace Parameter with Value](replace-parameter-with-value.md).
1. Inline Variable, where the language's tool has it.
1. [Simplify Constant Condition](simplify-constant-condition.md).

Turn repeated code into data:

1. [Unroll Loop](unroll-loop.md) or [Inline Function](inline-function.md), so that the copies are next to each other.
1. Simplify each copy, and [rename](rename.md) until equal things look equal.
1. [Extract Method](extract-method.md) on one copy, with what differs as parameters.

## What the tools cannot do yet

Do these by hand, and say so: near-duplicates, extracting a class or an interface, moving instance state or types, replacing a global with a parameter, and replacing a conditional with polymorphism.
Do the steps before and after them with the tool, so that the part without a proof is small.
