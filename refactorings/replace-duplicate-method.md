# Replace Duplicate Method with Call

Given two equivalent methods, retarget every reference from the duplicate to the one being kept, and delete the duplicate, across the whole workspace.

This is Fowler's *Replace Inline Code with Function Call*, limited to whole methods.
Replacing inline fragments may be a later extension.

## Input

- `keep`: the method to keep, as a cursor on its declaration or on any reference to it.
- `duplicate`: the method to remove, given the same way.
- `widenAccessibility` (optional, default `false`): allow widening the kept method (see [Accessibility](#accessibility)).

## Equivalence

The tool accepts only methods that are **identical after binding**:

- The signatures match: parameter types, order, passing modes and default values, return type, type parameters and their constraints, and every modifier, attribute or decorator that affects behavior.
- The bodies have the same syntax tree.
- Every name in one body binds to the same symbol as the name in the same position of the other.

Only these may differ:

- whitespace and comments
- the names of parameters, type parameters and locals, matched consistently
- the methods' own names, including in recursive calls

A parameter name that references use (named or keyword arguments) must match, or the reference is refused.

Other forms of equivalence, such as an `if`/`return` pair versus a conditional expression, are refused.

## Algorithm (normative outline)

1. Resolve both methods.
   Refuse if they are the same method, or either is not declared in the workspace.
1. Prove equivalence (above).
1. Record the binding of every identifier that could be affected: every reference to either method, every name in the duplicate's body, and every reference to any member with either method's name where overload resolution or hiding could change.
1. Rewrite every reference to the duplicate to refer to the kept method, adding or updating imports as in [Move Static Member](move-static-member.md#imports).
   This refactoring has no option `allowImportChanges`, so an import change that cannot be proved unobservable is refused, and the refusal does not suggest the option.
1. Delete the duplicate.
1. **Re-binding check**: every reference that bound to the duplicate binds to the kept method, and every other recorded reference binds to the same symbol as before.
   Refuse if any binding changed.
1. Check accessibility, initialization and the import graph.

## Accessibility

Every retargeted reference must be able to access the kept method.
Otherwise the tool refuses, and suggests `widenAccessibility`, which widens the kept method as in [Move Static Member](move-static-member.md#widening-accessibility).

## Preconditions (refuse otherwise)

- Both are static methods or free functions, or both are instance methods of the same type.
- Neither has a [role](../correctness-and-refusal-principles.md#members-with-a-role), by dispatch or by convention.
- Neither body depends on something tied to its own declaration: state local to the method (C++ function-local statics), declaration information (`nameof` the method), or a lock on its container.
- No reference observes which method it is: comparing delegates, method groups, function pointers or function objects, or reading the method's name.
- Calls that move to another container must not change observable static initialization, as in [Move Static Member](move-static-member.md#initialization).
- References through an expression keep that expression's evaluation: the expression must be side-effect free.
- No reference the tool cannot see statically (see [limitations.md](../limitations.md)).
- No conditional compilation spanning either method or a reference.

When the duplicate is visible outside the workspace, the tool reports a warning.

## Edge cases that must be handled (tests required)

- Bodies with the same text where a name binds to a different symbol.
- Bodies that differ only in local and parameter names; recursive methods.
- Different default values; a call using a named or keyword argument whose parameter name differs.
- A retargeted call that would select a different overload of the kept method's name.
- A kept method that is not accessible from a reference, with and without `widenAccessibility`.
- Function-local statics; `nameof` or caller information in the body, with and without `allowCallerInfoChanges`.
- Delegates or function pointers to the two methods compared for equality.
- Static initialization with observable effects in either container.
