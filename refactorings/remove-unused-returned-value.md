# Remove Unused Returned Value

When a function returns several values and no caller reads one of them, take it out of every `return`, and take its variable out of every caller.
[Add Returned Value](#add-returned-value) is the reverse.

[Extract Method](extract-method.md) leaves such values, when it cannot prove that a variable may be let go of early.

## Input

- A cursor on the value, in a `return` of the function, or on the variable that receives it, in a caller.
- `allowEarlierRelease` (optional, default `false`): remove a value [whose end may matter](#the-end-of-the-value), with the warning `earlier-release`.

## Generated form

### Before

```python
def endgame(first, second):
    lead = "ahead" if first > second else "behind"
    result = "Win, " + lead
    return lead, result

def score(first, second):
    lead, result = endgame(first, second)
    return result
```

### After

```python
def endgame(first, second):
    lead = "ahead" if first > second else "behind"
    result = "Win, " + lead
    return result

def score(first, second):
    result = endgame(first, second)
    return result
```

- With three values or more, the others stay a tuple; with two, the one that is left is returned by itself.
- The value is still computed.
- A call that is a statement by itself stays as it is.
- A return type that lists the types of the values, such as `tuple[str, str]`, loses that one too.

### Other languages

The same for a C# tuple type and its deconstruction, a Rust tuple, several results in Go, a TypeScript tuple type or array destructuring, and a C++ `std::tuple` or `std::pair` with a structured binding.

- C# and C++: `(int a, int b) = F()` with one value left becomes `int b = F()`.
- Go: the unread result is `_` in the callers, since an unused variable is an error.
- Java has no multiple results.

## The end of the value

The removed value is let go of when the function returns, not when the caller ends.
Elsewhere [that is not behavior](../limitations.md#when-the-runtime-frees-an-object), but here an unread variable may have just this purpose:

```python
directory, path = make_files()   # directory is a TemporaryDirectory: without it, the files are gone
```

So, without `allowEarlierRelease`, accept only when both certainly have an immutable built-in type:

- the value: every assignment to the returned variable is a literal, or an operation on such values that gives one;
- what the caller's variable may already hold at the call, since the assignment that goes away would let go of it.

The refusal names the option.
In C++ and Rust, a type with a destructor or drop glue is refused, with no option.

## Safety argument

*What changes:* the function returns a tuple with one value less, or the only other value itself, and each caller takes apart what it now gets.

- Every caller is known, and none reads the variable that receives the value.
- The `return` stops mentioning only a literal or a certainly assigned variable, whose reading has no effect and cannot fail.
- Every `return` gives the same number of values, so no unpacking failed before, and none does now.
- Objects end as before, by [the rule above](#the-end-of-the-value).

*Assumptions:* with `allowEarlierRelease`, that nothing happens when the value is freed, or that it may happen earlier.

The hazards that need a check are [H-7](../behavior-change-hazards.md#h-7-order-and-count) (evaluations that go away), [H-13](../behavior-change-hazards.md#h-13-lifetime) (the end of the value), and [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (the name of a caller's variable that is no longer declared must not mean another one).

## Preconditions (refuse otherwise)

- The function is a free or static function that the workspace defines once, and every call of it can be found: not decorated, not a method that is called through an object, not [used as a value](../correctness-and-refusal-principles.md#every-call-is-found), not named in a doctest or other text that may call it, and without a [role](../correctness-and-refusal-principles.md#members-with-a-role).
  Changing the whole family of an overriding or overridden method is not supported.
- It is not a generator, and not `async`.
- Every `return` of it is a tuple written out, with the same number of values, at least two, and no unpacking (`*rest`) in it.
- The end of the body cannot be reached.
  - A `with` around the `return` can suppress an exception, after which the end is reached, unless the tool proves that its manager does not: a file, a lock, or a manager of the program that catches nothing.
  - Python: with three values or more, the end may be reached, since taking `None` apart raises the same error for two targets as for three.
- In every `return`, the value at that place is a literal, or a local variable that is certainly assigned.
  Otherwise the refusal suggests [Extract Variable](extract-variable.md) first.
- Every call is one of:
  - the whole right side of one assignment to a tuple of that number of targets, without a starred one;
  - a statement by itself.

  `pair = endgame(1, 2)`, `endgame(1, 2)[1]` and `return endgame(1, 2)` are refused, also where the value is not used in the end.
- In every assignment, the target at that place is a local variable of a function (not at module level or in a class), which nothing reads, deletes or declares (`global`, `nonlocal`), and no code can use by its spelling (`locals()`).
- Python: the return annotation, if there is one, is a `tuple[...]` or `Tuple[...]` with one type for each value, whose names have no effect when they are evaluated.
- No comment or line continuation is in the way of removing the element; a comment beside it is dropped, with `comment-lost`.

Warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Add Returned Value

Return one more value from a function, and receive it in every caller.
No tool has it yet.

- **Input**: a cursor on the function's name, `value` (the source text of the value), `newName` (the variable in the callers), and `position` (optional; by default the new value comes last).
- **Generated form**: every `return result` becomes `return result, value`, and every `result = f()` becomes `result, newName = f()`.
  - Where `return` gives a tuple written out, it gets one more element, and so does each caller's.
  - Where a function returns one value that is a tuple itself, `return pair`, the new form is `return pair, value`: one more level, not one more element.
  - A call that is a statement by itself stays as it is.
- **Preconditions**: those above on the function and its calls; `value` is a literal or a local that is certainly assigned at every `return`; and `newName` is a [new name](../correctness-and-refusal-principles.md#new-names) in every caller.
- The value then lives until the caller ends, which is a [limitation](../limitations.md#when-the-runtime-frees-an-object).

## Edge cases that must be handled (tests required)

- Each refusal above.
- Two values and three, the first, a middle and the last one; several `return` statements; a call that is a statement.
- A caller that reads the variable, one that reads it in a nested function, and one with `locals()` (refused).
- A `TemporaryDirectory` in the unread variable (refused; accepted with the option, with the warning).
- A caller's variable that holds one before the call: `_, path = make_files()`, then `_, result = endgame(1, 2)`.
- A bare `return`, and a `return` of a variable that holds a tuple (refused).
- `x = y, z = f()` (refused).
- A recursive function whose own call has the unread variable.
- A trailing comma: `(lead, result,)` becomes `result`, not `(result,)`.
