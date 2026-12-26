# Collapse Else-If

Turn an `else` that holds only an `if` statement into an `else if` (Python `elif`).
[Expand Else-If](#expand-else-if), on this page too, is the reverse.

It is the last step of [lifting several conditions](recipes.md#the-same-condition-is-tested-again-and-again-in-nested-code), which leaves the cases nested in each other.

## Input

- A cursor on the `else` keyword, or on the `if` keyword of the only statement in it.

## Generated form

### Before

```python
if kind == "night":
    cost = 19
else:
    if kind == "child":
        cost = 0
    else:
        cost = 35
```

### After

```python
if kind == "night":
    cost = 19
elif kind == "child":
    cost = 0
else:
    cost = 35
```

The inner `if` with all its clauses is indented one level less; lines that begin inside a string literal are not re-indented.
A comment after `else:`, and comment lines between it and the inner `if`, go on lines of their own right above the `elif`, in their order.
Comment lines below the inner `if` that are indented as it is stay with it.

In languages with braces, `else { if (b) { ... } }` becomes `else if (b) { ... }`: only the braces of the `else` go away.

## Expand Else-If

Turn an `else if` (Python `elif`) into an `else` that holds an `if`, which gives the place for a statement before the inner `if`.

- **Input**: a cursor on the `elif` keyword (elsewhere, on the `else` or the `if` of `else if`).
- **Generated form**: the *After* above becomes the *Before*.
  The clause and all clauses after it are indented one more level, by what the clause's body is indented more than its header.
  In languages with braces, the `else` gets braces, also when the bodies have none.
  Comments above the clause stay above the `else`.

It is refused only for the [layout](#preconditions-refuse-otherwise).

## Safety argument

*What changes:* only how the statement is written.

1. *Same syntax tree, or nearly.*
   In Python, an `elif` clause *is* an `if` in the `else` branch: both forms give the same syntax tree, and so the same bytecode but for line numbers.
   In the languages with braces, the only difference is the block around the inner `if`.
1. *The block means nothing.*
   It holds only the `if`, so it declares no local of its own.
   Where a condition declares a variable (C# `is T t` and `out var`, a C++ or Go initializer, a Java pattern), its scope could change, so that is checked.
1. *No other `if` gets an `else`.*
   In languages with braces, an inner `if` without `else` can stand last without braces, since the outer `if` already has its `else`.
   What an `else` after the whole statement belongs to is checked, though: `if (x) if (a) s(); else { if (b) t(); } else u();` would change.

*Assumptions:* that line numbers change is a [limitation](../limitations.md#line-numbers-change).

The hazards that need a check are [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (variables that the inner condition declares) and [H-19](../behavior-change-hazards.md#h-19-code-the-tool-does-not-see-in-this-configuration) (directives).

## Preconditions (refuse otherwise)

- Collapse: the `else` belongs to an `if`, not to a loop or a `try`, and its block holds exactly one statement, an `if`, which has no label.
- Expand: the cursor is on an `else if` / `elif` clause.
- Re-indenting does not change the lines (see [Re-indenting](../correctness-and-refusal-principles.md#re-indenting)); Python: no line to re-indent has a form feed in its indentation, and no backslash joins a header to the line before.
- C#: no variable that the inner condition declares is used after the inner `if`, or clashes with a name of the containing block.
  C++: the inner `if` is not `if constexpr` in a template whose outer `if` is a plain one.
- C#, C++: in every configuration, the statement and the code around it are the same (see [Conditional code around a statement](../correctness-and-refusal-principles.md#conditional-code-around-a-statement)).
- After the edit, the syntax tree is the same (Python), or the old one with only the block removed or added, and every name binds to the same symbol.

## Edge cases that must be handled (tests required)

- An inner `if` without an `else`, with one, and with `else if` clauses; an outer `if` that is itself a chain.
- An `else` with a second statement, before or after the `if` (refused), and one of a `for`, a `while` and a `try` (refused).
- Comments after `else:`, between it and the `if`, and below the inner body.
- A multi-line string and a continued line in the body; a body on its header's line.
- The two in a row, in both orders, which give back the original (but for the place of a comment).
