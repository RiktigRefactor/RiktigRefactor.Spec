# Plugins

Riktig doesn't know about frameworks and tools, but they can provide plugins that fill the gap.
A plugin can do two things: refuse more or propagate a change further.

## Refuse more

For example, pytest finds tests by a naming pattern that can be configured.
Its plugin would refuse a rename that changes whether something is recognized as a test.

## Carry a change further

For example:

- A function is an entry point named in a configuration file: renaming it could update the file too.
- A rename that touches generated code could update the code generator's input too.
- A name is part of a public API: a Claude plugin could write the notification to the API's callers.

## To design

- How plugins are found, and how they are trusted, since a plugin is code that runs with the user's permissions.
- A plugin may add refusals, but never remove one.
- Edits from a plugin join the same all-or-nothing change.
- Framework knowledge that is now inside the tools moves to plugins.

## Framework knowledge in the tools

Found on `main` on 2026-12-25:

- Python: the names that pytest looks up, with its `python_functions` and `python_classes` settings, hooks and fixtures, reported with `framework-may-use`; its `pythonpath` setting; and what code pytest may give.
  Also the names that `unittest` looks up, which are refused.
- Java: `framework-may-use` for annotations of libraries, with an exception for JUnit's in Rename; a refusal of code that uses Lombok.
- C++: refusals of names that libraries look up, such as GoogleTest's `SetUp` and `TearDown`, the `to_json` and `from_json` of nlohmann/json, fmt's `format_as`, and the `serialize` of Boost.Serialization and cereal.

Open:

- `unittest` is in the standard library, whose names the [principles](correctness-and-refusal-principles.md#members-with-a-role) have the tools refuse to change: does its knowledge move too?
- The C++ refusals protect users who have no plugin: does removing them wait until a plugin takes over?
- The C++ refusals also differ from [limitations.md](limitations.md#reflection-and-dynamic-access), which says that no refactoring refuses because of a framework's rule.
