# Remove Unused Returned Value

When a function returns several values and no caller reads one of them, stop returning it: take it out of every `return`, and take its variable out of every caller.
[Add Returned Value](#add-returned-value), on this page too, is the reverse.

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
- The value is still computed: only the `return` stops mentioning it.
  A computation that nothing needs any more can go with Remove Dead Assignment.
- A call that uses no value at all, `endgame(1, 2)` as a statement, stays as it is.
- A return type that lists the types of the values, such as `tuple[str, str]`, loses that one too.

### Other languages

The same for a tuple: a C# tuple type and its deconstruction, a Rust tuple, several results in Go, a TypeScript tuple type or array destructuring, and a C++ `std::tuple` or `std::pair` with a structured binding.
In C# and C++ a declaration names the types, so the return type changes with the `return`, and `(int a, int b) = F()` with one value left becomes `int b = F()`.
In Go the unread result is `_` in the callers, since an unused variable is an error.
Java has no multiple results.

## The end of the value

The removed value is let go of when the function returns, and not when the caller ends.
[When the runtime frees an object](../limitations.md#when-the-runtime-frees-an-object) is not behavior elsewhere, but here an unread variable may have just this purpose:

```python
directory, path = make_files()   # directory is a TemporaryDirectory: without it, the files are gone
```

So the tool accepts a value only when it certainly has an immutable built-in type: every assignment to the returned variable is a literal, or an operation on such values that gives one.
Anything else needs `allowEarlierRelease`.

The assignment that goes away can also be what lets go of an object that the caller's variable held before:

```python
_, path = make_files()           # _ holds the TemporaryDirectory
_, result = endgame(1, 2)        # and lets go of it here
```

So when the variable may already hold something at the call, that must be a value of an immutable built-in type too, or the option is needed.
The refusal names the option.
In C++ and Rust, a type with a destructor or drop glue is refused, with no option.

## Safety argument

*What changes:* the function returns a tuple with one value less, or the only other value itself, and each caller takes apart what it now gets.

1. *The value is not needed.*
   Every caller is known, and in each the variable that receives the value is never read, in no code of the function, nested or not.
1. *Same computation.*
   What the `return` stops mentioning is a variable that is certainly assigned, or a literal, and reading that has no effect and cannot fail.
   The other values are evaluated in the same order.
1. *Same other values.*
   Every `return` of the function gives the same number of values, and the function cannot end without one, so each caller took apart a tuple of exactly that number, and does so again with one less.
   No unpacking failed before, and none does now.
1. *Same end of objects*, by the [rule above](#the-end-of-the-value).

*Assumptions:* code outside the workspace that calls the function gets a warning, not a refusal, as below.
With `allowEarlierRelease`, that nothing happens when the value is freed, or that it may happen earlier.

The hazards that need a check are [H-7](../behavior-change-hazards.md#h-7-order-and-count) (evaluations that go away), [H-13](../behavior-change-hazards.md#h-13-lifetime) (the end of the value), and [H-1](../behavior-change-hazards.md#h-1-capture-hiding-and-overloads) (a caller's variable that is no longer declared: its name must not mean another one).

## Preconditions (refuse otherwise)

- The function is a free or static function that the workspace defines once, and every call of it can be found, as for [Replace Parameter with Value](replace-parameter-with-value.md#preconditions-refuse-otherwise): not decorated, not a method that is called through an object, not used as a value, not named in a doctest or other text that may call it, and without a [role](../correctness-and-refusal-principles.md#members-with-a-role).
  A function used as a value, such as `map(endgame, scores)`, may have callers that read the result by its position.
  An overriding or overridden method would have to change with its whole family; that is not supported.
- It is not a generator, and not `async`.
- Every `return` of it is a tuple written out, with the same number of values, at least two, and no unpacking (`*rest`) in it; and the end of the body cannot be reached.
  A manager of a `with` around the `return` can suppress an exception, after which the end is reached, unless the tool proves that it does not: a file, a lock, or a manager of the program that catches nothing.
  Python: with three values or more, the end may be reached, since taking `None` apart raises the same error for two targets as for three.
- In every `return`, the value at that place is a literal, or a local variable that is certainly assigned.
  Otherwise the refusal suggests [Extract Variable](extract-variable.md), which gives the value a name first.
- Every call is one of:
  - the whole right side of one assignment to a tuple of that number of targets, without a starred one;
  - a statement by itself.

  `pair = endgame(1, 2)`, `endgame(1, 2)[1]` and `return endgame(1, 2)` are refused, also where the value is not used in the end.
- In every assignment, the target at that place is a local variable of a function, which nothing reads, deletes or declares (`global`, `nonlocal`), and no code can use by its spelling (`locals()`).
  A variable at module level or in a class is refused, since other code may read it.
- Python: the return annotation, if there is one, is a `tuple[...]` or `Tuple[...]` with one type for each value, whose names have no effect when they are evaluated.
- No comment or line continuation is in the way of removing the element; a comment beside it is dropped, with `comment-lost`.

When code outside the workspace could be calling the function, the tool reports the warning [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Add Returned Value

Return one more value from a function, and receive it in every caller.
No tool has it yet.
Its use is small, since Extract Method already returns what its caller reads.

- **Input**: a cursor on the function's name, `value` (the source text of the value), `newName` (the variable in the callers), and `position` (optional; by default the new value comes last).
- **Generated form**: every `return result` becomes `return result, value`, and every `result = f()` becomes `result, newName = f()`.
  Where `return` gives a tuple written out, it gets one more element, and so does each caller's.
- **Preconditions**: those above on the function and its calls; `value` is a literal or a local that is certainly assigned at every `return`; and `newName` is a new name in every caller (see [New names](../correctness-and-refusal-principles.md#new-names)).
  A call that is a statement by itself stays as it is.
  Where a function returns one value that is a tuple itself, `return pair`, the new form is `return pair, value`: one more level, not one more element.
- The value then lives until the caller ends, which is a [limitation](../limitations.md#when-the-runtime-frees-an-object).

## Edge cases that must be handled (tests required)

- Two values and three, the first, a middle and the last one; several `return` statements; a call that is a statement.
- A caller that reads the variable, one that reads it in a nested function, and one with `locals()` (refused).
- A `TemporaryDirectory` in the unread variable (refused; accepted with the option, with the warning).
- A `return` with another number of values, a bare `return`, a body whose end can be reached, and one that returns a variable that holds a tuple (refused).
- A value that is a call (refused), and a variable that may be unassigned (refused).
- A function used as a value, a method, a decorated function, a generator, and `async` (refused).
- `return f()` in another function, `f()[0]`, `x = y, z = f()`, and `first, *rest = f()` (refused).
- A recursive function whose own call has the unread variable.
- A trailing comma: `(lead, result,)` becomes `result`, not `(result,)`.
