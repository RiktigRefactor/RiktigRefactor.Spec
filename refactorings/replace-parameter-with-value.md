# Replace Parameter with Value

(Fowler's *Remove Parameter*, in the case where every caller passes the same value; also called *Replace Parameter with Constant*.)

When every call of a function passes the same literal for one parameter, assign it to the parameter's name at the start of the body, and remove the parameter and its argument from every call, across the whole workspace.

[Introduce Parameter](introduce-parameter.md) is the inverse.

## Input

- A cursor on the parameter, in the declaration or on a reference to it in the body.

## Generated form

The value becomes a local, since the body may assign the parameter; the tool does not substitute it for the uses.

### Before

```python
def running_score(game, _result):
    for n in range(1, 3):
        _result += str(game[n - 1])
    return _result

score = running_score(game, "")
```

### After

```python
def running_score(game):
    _result = ""
    for n in range(1, 3):
        _result += str(game[n - 1])
    return _result

score = running_score(game)
```

- Python: the assignment goes after the docstring.
- An argument passed by keyword (`running_score(game, _result="")`) is removed the same way.
- With declared types, the local has the parameter's:

| Language | First statement of the body |
| --- | --- |
| C# | `string result = "";` |
| Java | `String result = "";` |
| C++ | `std::string result = "";` |
| TypeScript | `let result = "";` with the parameter's type annotation |
| Rust | `let result = "";`, with `mut` where the parameter was `mut` |
| Go | `result := ""` with the declared type |

## The value

- Every call passes the same kind of literal with the same value and type (`1`, `1.0` and `true` differ), after any implicit conversion to the parameter's type.
- Only immutable literals: strings, numbers (with a sign), booleans, characters, and null or `None`.
  Refuse one that creates a mutable object (a Python list display, a C# collection expression, a JavaScript object literal).
- Refuse a variable, a named constant, or any other expression, even when it is known to hold the literal.
- Refuse a conversion to the parameter's type that runs user code, since it moves past the arguments that follow: a C# user-defined conversion (`M(5, Side())` with an `implicit operator` from `int`), or a C++ converting constructor or user-defined literal.
  One by the language's standard library that has no observable effect, such as a C++ string literal to `std::string`, is accepted.

## Algorithm (normative outline)

1. Resolve the parameter and its function, which is declared in the workspace, and find every call.
1. Bind each call's arguments to the parameters, as the language does.
1. Check that every call passes the same literal.
1. Remove the parameter, and its argument from every call, keeping the other arguments in their written order.
1. Insert the assignment.
1. [Verify](../correctness-and-refusal-principles.md#verification-after-transformation): every reference that bound to the parameter now binds to the new local, and each call's remaining arguments bind to the same parameters as before.

## Preconditions (refuse otherwise)

- The parameter is an ordinary value parameter: not `ref`, `out` or `in` (C#), not a reference or pointer whose callers can observe writes through it, not `params`/varargs/rest/`*args`/`**kwargs`, not a caller-information parameter.
  It does not also declare a member (a TypeScript parameter property, a parameter of a record or primary constructor).
- In a [constructor](../correctness-and-refusal-principles.md#constructors), the parameter is used only in the body: not in a member initializer list, or in the arguments of a call of another constructor.
- The parameter has no default value, and every call passes it.
  (Supporting a default that equals the literal, or that every call omits, is a possible extension.)
- Removing the parameter leaves a valid declaration (Python: not a lone `*` or `/`) and changes no annotation or attribute that is evaluated or stored (Python: the parameter has no annotation).
- The function has no [role](../correctness-and-refusal-principles.md#members-with-a-role) before or after (`toString(int)` would become `toString()`).
- [Every call is found](../correctness-and-refusal-principles.md#every-call-is-found): all of its rules hold.
  The function is not a method whose calls go through an object the tool cannot follow, a lambda, or decorated.
- C#, Java, C++: the new signature does not collide with or change the choice of another overload.
- No code uses the parameter by its spelling (Python `locals()`, frame inspection).
- No [conditional compilation](../limitations.md#conditional-compilation) spans the declaration or a call.

Warns with [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Safety argument

*What changes:* a literal is evaluated and converted at the start of the body instead of in each call's argument list.

- Every call passed the same literal, and the local has the parameter's type and name.
- Evaluating and converting it has no observable effect and cannot fail, so moving it past the other arguments cannot be seen.
- Every call is found, and still reaches the same function with the same other arguments.

*Assumptions:* [changed signatures and external callers](../limitations.md#changed-signatures-and-external-callers), [identity of equal literals](../limitations.md#object-identity-of-equal-literals).

## Edge cases that must be handled (tests required)

- Each refusal above.
- A body that reassigns the parameter; a closure in the body that captures it.
- Calls that pass the parameter by keyword or named argument, in another order.
- Calls in another module or file, through an import or a qualified name; recursive calls in the body.
- Equal values of different types (`1`, `1.0`, `true`); a negative number; different literals at two calls.
- A call that does not pass the parameter, or passes too many arguments, and so throws: the tool must not make it succeed.
- A function with no calls.
- Code that reads the argument count through frames.
- Code that only inspects the signature, such as `inspect.signature(f)` (accepted).
