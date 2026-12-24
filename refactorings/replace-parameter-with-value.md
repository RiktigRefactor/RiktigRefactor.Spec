# Replace Parameter with Value

(Fowler's *Remove Parameter*, in the case where every caller passes the same value; also called *Replace Parameter with Constant*.)

When every call of a function passes the same literal for one parameter, move that value into the function: assign it to the parameter's name at the start of the body, remove the parameter from the declaration, and remove the argument from every call, across the whole workspace.

## Input

- A cursor on the parameter, in the declaration or on a reference to it in the body.

## Generated form

The body may assign the parameter (`result += "-"`), so the value becomes a local with the parameter's name, assigned first in the body.
The tool does not substitute the value for the uses; Inline Variable, where an implementation has it, can do that afterwards when the local is never reassigned.

### Python

```python
# Before
def running_score(game, _result):
    for n in range(1, 3):
        if n == 2:
            _result += "-"
        _result += str(game[n - 1])
    return _result

score = running_score(game, "")

# After
def running_score(game):
    _result = ""
    for n in range(1, 3):
        if n == 2:
            _result += "-"
        _result += str(game[n - 1])
    return _result

score = running_score(game)
```

The assignment goes after the docstring, so the docstring stays one.
An argument passed by keyword (`running_score(game, _result="")`) is removed the same way.

### C #

```csharp
// Before
string RunningScore(Game game, string result) { result += "-"; return result; }
var s = RunningScore(game, "");

// After
string RunningScore(Game game) { string result = ""; result += "-"; return result; }
var s = RunningScore(game);
```

The local has the parameter's declared type, so the literal converts exactly as it did as an argument, but after the other arguments (see [The value](#the-value)).

### Other languages

The same shape: a local declaration with the parameter's name and type, initialized with the literal, as the first statement of the body (Java `String result = "";`, C++ `std::string result = "";`, TypeScript `let result = "";` with the parameter's type annotation, Rust `let result = "";`, with `mut` where the parameter was `mut`, Go `result := ""` with the declared type).

## The value

The tool accepts only a literal that is the same at every call: the same kind of literal with the same value and type (`1`, `1.0` and `true` differ), after any implicit conversion to the parameter's type.
A literal of an immutable type is evaluated with no observable effect and cannot throw, so evaluating it in the body, once per call, instead of in the argument list, changes no evaluation order or count (see [Evaluation order](../correctness-and-refusal-principles.md#evaluation-order)).
The same must hold for its conversion to the parameter's type, which moves with it, past the arguments that follow.
So refuse a conversion that runs user code: a C# user-defined conversion (`M(5, Side())` with a parameter of a type that has `implicit operator` from `int`), or a C++ converting constructor or user-defined literal.
A conversion by the language's standard library that has no observable effect, such as a C++ string literal to `std::string`, is accepted.

Only immutable literals are accepted: strings, numbers (with a sign), booleans, characters, and null or `None`.
A literal that creates a new mutable object at each evaluation (a Python list display, a C# collection expression, a JavaScript object literal) is refused, even though it would be fresh in the body too, to keep the rule simple.
An argument that is a variable, a named constant, or any other expression is refused, even when it is known to hold the literal.

Whether two equal immutable values are the same object (Python `is`, Java `==` on strings) may change when the literal moves to another compilation unit or code object; languages that do not promise object identity for literals leave this out of scope (see [limitations.md](../limitations.md)).

## Algorithm (normative outline)

1. Resolve the parameter and its function.
   Refuse unless it is an ordinary parameter (below) of a function declared in the workspace.
1. Find every call of the function, across the workspace.
   Refuse if not every call can be found (see Preconditions).
1. Bind each call's arguments to the parameters, as the language does.
   Refuse if any call cannot be bound exactly, or does not pass the parameter.
1. Check that every call passes the same literal (above).
1. Remove the parameter from the declaration, and its argument from every call, keeping the other arguments in their written order.
1. Insert the assignment of the literal to the parameter's name as the first statement of the body.
1. Verify: re-parse and compile; **re-binding check**: every reference that bound to the parameter now binds to the new local, and every other reference binds as before; and each call's remaining arguments bind to the same parameters as before.

## Preconditions (refuse otherwise)

- The parameter is an ordinary value parameter: not `ref`, `out` or `in` (C#), not a reference or pointer whose callers can observe writes through it, not `params`/varargs/rest/`*args`/`**kwargs`, not a caller-information parameter.
  It does not also declare a member (a TypeScript parameter property, a parameter of a record or primary constructor).
- In a [constructor](../correctness-and-refusal-principles.md#constructors), the parameter is used only in the body: not in a member initializer list, or in the arguments of a call of another constructor.
- The parameter has no default value, so every call passes it.
  (Supporting a default that equals the literal, or that every call omits, is a possible extension.)
- Removing the parameter leaves a valid declaration (Python: not a lone `*` or `/`) and changes no annotation or attribute that is evaluated or stored (Python: the parameter has no annotation).
- The function has no [role](../correctness-and-refusal-principles.md#members-with-a-role) before or after, by dispatch or by convention (such as `toString(int)`, which would become `toString()`).
- Every call can be found: the function is not a method whose calls go through an object the tool cannot follow; it is not a lambda or decorated; and it is used only by calling it.
  A function used as a value (delegates, method references, function pointers, `functools.partial`) is refused, since such a call cannot be updated.
  Code that only inspects the signature, such as `inspect.signature(f)`, `f.length` or reflection over parameters, is not a reason to refuse (see [limitations.md](../limitations.md#changed-signatures-and-external-callers)).
- Every call binds exactly: no spread or unpacking (`*args`, `**kwargs`, `...args`), no call that would fail to bind (too many arguments, an unknown keyword), and no call that relies on overload resolution which removing the parameter would change (C#, Java, C++: the new signature must not collide with or change the choice of another overload).
- No code uses the parameter by its spelling (Python `locals()`, frame inspection).
- No conditional compilation spans the declaration or a call.

When code outside the workspace could be calling the function, the tool reports the warning [`visible-outside-workspace`](../correctness-and-refusal-principles.md#visible-outside-the-workspace).

## Safety argument

*What changes:* a literal is evaluated and converted at the start of the function's body instead of in each call's argument list.

1. *Same value.*
   Every call passed the same literal, and the local has the parameter's type and name, so the body starts with the same value in a variable that it can use, assign and capture in the same way.
1. *Same order and count.*
   Evaluating and converting the literal has no observable effect and cannot fail, so moving it past the other arguments cannot be observed.
   The other arguments keep their order.
1. *Every call is found.*
   The function is only called, never used as a value, and has no role by which code outside the workspace's calls could reach it.
   A call that failed to bind before is refused, so none starts to work.
1. *Same calls and names.*
   The re-binding check finds that each call reaches the same function with the same other parameters, and that every use of the parameter means the local.

*Assumptions:* the workspace is the whole program; nothing inspects the function's parameters (see [limitations.md](../limitations.md#changed-signatures-and-external-callers)); the identity of the literal's object is out of scope (see [limitations.md](../limitations.md#literals-moved-to-another-place-object-identity)).

## Edge cases that must be handled (tests required)

- A body that reassigns the parameter; a closure in the body that captures it.
- Calls that pass the parameter by keyword or named argument, in another order.
- Calls in another module or file, through an import or a qualified name; recursive calls in the body.
- Equal values of different types (`1`, `1.0`, `true`); a negative number; different literals at two calls.
- A C# user-defined conversion of the literal, with a later argument that has a side effect (refused).
- A call that does not pass the parameter, or passes too many arguments, and so throws: the tool must not make it succeed.
- A function used as a value, a method, a decorated function, and a function with no calls.
- A parameter with a default; Python `*args`, `**kwargs`, and the lone `*` or `/` that removing the last keyword-only or positional-only parameter would leave.
- Code that reads the parameter by spelling, or the argument count through frames.
- Code that only inspects the signature, such as `inspect.signature(f)` or `f.length` (accepted).
- A docstring (Python) that must stay first in the body.
