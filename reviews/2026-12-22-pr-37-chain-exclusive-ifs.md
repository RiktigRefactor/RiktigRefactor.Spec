# Review of PR 37: Draft Chain exclusive ifs

Date: 2026-12-22.
Scope: [PR 37](https://github.com/RiktigRefactor/RiktigRefactor.Spec/pull/37) at commit `ba48736`, which adds `refactorings/chain-exclusive-ifs.md` and a line in `README.md`.
The Python implementation linked from the PR was not reviewed.

## Verdict

Request changes.
The refactoring is worth having, and its core argument is right: if `v` still equals the first branch's literal, the second statement's conditions are false.
Joining two statements per step and refusing every `else` keep the proof small.

But the preconditions, as written, accept programs whose behavior changes.
Findings 1 to 4 show such programs; each was run as the original and as the chain, and the output differed.
Finding 5 is a result that does not compile.
All of them are outside Python, in rules the page states for every language.
No behavior change was found in the Python rules, by reading them only.

## Behavior changes and broken output

### 1. Unequal literals can equal the same value

The page argues that a value equal to two literals would make the literals equal.
That fails when `==` converts `v` and each literal to a different common type, or rounds.
The page accepts C++ arithmetic types and Java primitives, which include these:

| Language | `v` | Conditions | Original | Chain |
| --- | --- | --- | --- | --- |
| C++ | `float v = 16777216.f` | `v == 16777216`, `v == 16777217` | A B | A |
| C++ | `unsigned v = 4294967295u` | `v == -1`, `v == 4294967295` | A B | A |
| Java | `float v = 16777216f` | `v == 16777216`, `v == 16777217` | A B | A |
| JavaScript | `v = 0` | `v == ""`, `v == "0"` | A B | A |

The two literals are unequal by the language's own `==` in every row.

Suggested fix: compare the literals after converting them to the type in which `v == literal` is evaluated, and require that type to be the same for every condition.
Refuse floating-point `v`.
In JavaScript and TypeScript, accept `===` only, or require `v` and the literals to have one primitive type.

### 2. `v` can change through an alias made earlier

The precondition checks whether a body of the first statement assigns `v` or takes a reference to it.
A reference taken before the statement, or a `v` that is itself a reference parameter, passes that check:

```cpp
int v = 0;
int& r = v;
if (v == 0) { r = 1; a(); }
if (v == 1) { b(); }        // runs in the original, not in the chain
```

The same happens with a parameter `int& v` bound to a global that a call in the body writes.
C# `ref` parameters and locals, and a Go `p := &v`, have the same shape; those were not run.

Suggested fix: refuse when `v` is a reference, or when its address or a reference to it is taken anywhere in the function.
Also refuse `volatile` variables, whose reads are observable.

### 3. An `if` with an initializer

C++ and Go allow `if (init; condition)`.
The page restricts the condition and does not mention the initializer, so this is accepted:

```cpp
if (v == 0) { a(); }
if (log(); v == 1) { b(); }  // the chain skips log() when v is 0
```

This was run in C++ only.

Suggested fix: refuse a second statement in which any `if` or `else if` has an initializer.

### 4. Reading an enum member can run code

The page accepts enumeration members where the language compares them by identity, which describes Java.
There, the first read of `E.A` runs the static initializer of `E`:

```java
E v = null;
if (v == null) { a(); }
if (v == E.A) { b(); }       // initializes E in the original, not in the chain
```

With a static block that prints, the original prints and the chain does not.
This is hazard H-14.
The later list of accepted Java types names only primitives and `String`, so the page also disagrees with itself here.

Suggested fix: leave Java enums out, or accept them only when every condition compares with a member of the enum, so that the first condition has already initialized it.

### 5. Go: comments and line breaks before `else`

"Generated form" keeps the comments and blank lines between the statements.
In Go, `else` must be on the same line as the closing brace, so the result does not compile (`expected statement, found 'else'`).
Nothing wrong is written if the result is parsed again, but nearly every Go use would end in `internal-verification-failed`.

Suggested fix: say that Go puts `} else if` on one line, and what happens to a comment in between.

## Gaps in the page

### 6. A rule that matters is outside the preconditions

"Generated form" says that the second statement must follow the first's closing brace.
That is what stops an unbraced first body from capturing the new `else`:

```cpp
if (v == 0) if (w) a();
if (v == 1) b();             // `else if` here would bind to `if (w)`
```

Move it to the preconditions as a refusal, and add it to the required tests.

### 7. The motivating example seems to be refused

The PR gives the Tennis kata's `tennis2` as the use.
As far as this review recalls, its conditions read attributes (`self.p1points`), which the page refuses; the kata's source was not checked.
Extracting the attribute to a local does not help by default, because Python proves only a `v` whose every binding is a literal.

So in Python nearly every real use needs `allowCustomEquality`.
Say so, show the path (Extract Variable, then this with the option), and consider whether an annotation or a `v` bound from `len(...)` could count as proof.

### 8. The option's warning is missing

The PR description says that `allowCustomEquality` gives a warning.
The page never says so.
Add it, with where the warning is reported.

### 9. Principles not yet met

- [Safety arguments](../correctness-and-refusal-principles.md#safety-arguments): "Why it preserves behavior" has the argument, but does not list its assumptions, and the section has another name.
- [Allow-lists](../correctness-and-refusal-principles.md#allow-lists): "No body of the first statement can change `v`" is a list of known-bad constructs, and finding 2 is what it missed.
  State which uses of `v` are allowed in the function, and refuse the rest.
- [Hazards](../behavior-change-hazards.md): the page does not mention H-7 (finding 3), H-11 (finding 2) or H-14 (finding 4).

Several merged draft pages also lack a "Safety argument" section, so that part need not block this one.

### 10. Smaller points

- C# compares enum members by value, not identity, so the literal rule excludes them while "Custom equality" accepts them.
  Two C# members can also share a value, so compare the values, not the names.
- "Nothing in the workspace can reach locals by spelling" cannot cover installed packages or debuggers.
  Record that as a limitation.

## Merge conflict

The only conflict is in the list in `README.md`: `main` added `split-variable.md` where the PR adds its line.
Keep both lines.
`main` no longer marks pages as "(draft)" there, so drop that suffix.

## How this was checked

The programs were run with g++ (`-std=c++20`), the installed JDK, Node 22, and `go vet`.
C# was not run, because no .NET SDK was available.
Python's `elif` after a comment and a blank line was run, and works.
