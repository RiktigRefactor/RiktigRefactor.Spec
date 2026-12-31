# Replace Duplicate Method with Call

Given two equivalent methods, retarget every reference from the duplicate to the one being kept, and delete the duplicate, across the whole workspace.

This is Fowler's *Replace Inline Code with Function Call*, limited to whole methods.

## Input

- A cursor on the duplicate, the method to remove: on its declaration, or on any reference to it.
- `keep` (required): the method to keep, as a location of the same kind (see [Several locations](../request-and-result-protocol.md#several-locations)).
- `widenAccessibility` (optional, default `false`): widen the kept method as in [Move Static Member](move-static-member.md#widening-accessibility).

## Equivalence

The methods must be **identical after binding**:

- The signatures match: parameter types, order, passing modes and default values, return type, type parameters and their constraints, and every modifier, attribute or decorator that affects behavior.
- The bodies have the same syntax tree, and names in the same position bind to the same symbol.

Only these may differ:

- whitespace and comments;
- the names of parameters, type parameters and locals, matched consistently;
- the methods' own names, including in recursive calls.

Refuse a reference that uses a parameter name (named or keyword arguments) that does not match.

## Algorithm (normative outline)

1. Resolve both methods.
   Refuse if they are the same method, or either is not declared in the workspace.
1. Prove equivalence.
1. Record the binding of every reference to either method, every name in the duplicate's body, and every reference to any member with either method's name where overload resolution or hiding could change.
1. Rewrite every reference to the duplicate, adding or updating imports as in [Move Static Member](move-static-member.md#imports).
   There is no option `allowImportChanges` here: refuse an import change that cannot be proved unobservable, without suggesting the option.
1. Delete the duplicate.
1. [Verify](../correctness-and-refusal-principles.md#verification-after-transformation) that references to the duplicate bind to the kept method and all others are unchanged; check accessibility, initialization and the import graph.

## Preconditions (refuse otherwise)

- Both are static methods or free functions, or both are instance methods of the same type.
- Neither has a [role](../correctness-and-refusal-principles.md#members-with-a-role).
- Every retargeted reference can access the kept method; the refusal suggests `widenAccessibility`.
- Neither body depends on something tied to its own declaration: state local to the method (C++ function-local statics), declaration information (`nameof` the method), or a lock on its container.
- No reference observes which method it is: comparing delegates, method groups, function pointers or function objects, or reading the method's name.
- Calls that move to another container do not change observable [static initialization](move-static-member.md#initialization).
- The expression in a reference through an expression is side-effect free.
- No [reference that the tool cannot see statically](../correctness-and-refusal-principles.md#dynamic-access-by-name).
- No [conditional compilation](../limitations.md#conditional-compilation) spanning either method or a reference.

Warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace) for the duplicate.

## Safety argument

*What changes:* references to one method go to another one, and the first is deleted.

- Both have the same signature, tree and bindings, and depend on nothing of their own, so a call of either does the same.
- Arguments and their order do not change, and neither method takes part in dispatch.
- No reference to the deleted method is left, and nothing compares the two.

*Assumptions:* the workspace is the whole program; [stack frames](../limitations.md#not-part-of-behavior); [listing members](../limitations.md#listing-members).

## Edge cases that must be handled (tests required)

Each form, rule and refusal on this page, and:

- Bodies with the same text where a name binds to a different symbol.
- Recursive methods.
- A retargeted call that would select another overload of the kept method's name.
- Caller information in the body, with and without `allowCallerInfoChanges`.
