# Review of the Spec docs: duplication and disagreement

Date: 2026-12-22.
Scope: every spec document in this repo at commit `8973b97`; see [Coverage](#coverage).
Goal: find places where the docs say incompatible things, and rules that are stated in more than one place.

## How to read this

- Line numbers refer to commit `8973b97`.
  Paths are relative to the root of the repo, and `R/` means `refactorings/`.
- **Real**: the two texts can't both be followed.
- **Likely**: they conflict on a natural reading.
- **Possible**: an ambiguity, or a gap between docs.
- **Raised**: already in another file in `reviews/`, and still unfixed in the spec.
- D is a disagreement, and F a factual error about a language.
- Both sides of each finding were read again before it was recorded.
- A script checked every relative link and `#anchor` and found none broken, so the link problems below are about content only.

## Summary

Fix first: D3, D5 and D6, where implementations would behave differently or a result could be unsafe.
Then D16, the "Safety argument" sections that 12 pages lack.

## Disagreements: unsafe, or implementations would differ

### D3. Reflection that lists members or signatures: refused or ignored? (Real)

- `limitations.md:32-35`: for `dir`, `vars(module)` and `GetFields`, "The tool does not account for it", and reaching a module as a value "is not by itself a reason to refuse".
- `limitations.md:78-79` says the same for `inspect.signature` and `Function.length`.
- `R/extract-constant.md:79` refuses `globals()`, `dir()`, `vars()` and "reflection over fields in C# and Java".
  Line 104 requires a test for it.
- `R/replace-parameter-with-value.md:95` refuses "reflection, `inspect.signature`, `Function.length`".
- `R/extract-object-from-arguments.md:148` allows either: "refused or listed in limitations.md".
- `R/extract-method.md:250` follows limitations.

Why it matters: Extract Constant and Extract Method both add a module member, but treat the same `dir()` call oppositely.

Suggested fix: decide once in limitations, and have the pages link to it.

### D5. Move static member: which initializers are allowed? (Real, within one page)

- `R/move-static-member.md:87`: "a constant expression, or provably free of observable effects".
- `R/move-static-member.md:104`: "allowed only when it is a constant *of the declared type*".
- `R/replace-duplicate-method.md:56` inherits the ambiguity by link.

Why it matters: `= new List<int>()` passes one rule and fails the other, and the safety argument covers only the stricter rule.

Suggested fix: make the precondition match line 104, or extend the argument.

### D6. Extract Constant: slicing a mutable literal (Real, within one page)

- `R/extract-constant.md:70-71` allows only an index or key lookup, `.get`, and membership: "Anything else … is refused".
- `R/extract-constant.md:95`: "A list slice `[...][1:]` that the caller changes (accepted: a slice is a copy)".

Suggested fix: add slicing to the safe uses, for languages where a slice copies, or change the edge case.

### D9. Literal identity: refused in three places, a limitation in one (Likely)

- `R/unroll-loop.md:73` and `R/inline-function.md:104` accept only integers from -5 to 256, for identity.
- `R/extract-constant.md:67` requires "the same identity".
- `limitations.md:98` and `R/replace-parameter-with-value.md:71` put it out of scope, but only for Replace parameter with value.
- The example in that entry, Java `==` on strings, is also poor: Java does guarantee identity for equal string literals.

Suggested fix: one general rule in limitations or H-12.

### D10. Delayed finalizers (Likely)

- `R/split-variable.md:71`: a delayed finalizer "is out of scope like memory use", with a link to the behavior-preservation principle.
  That section (`correctness-and-refusal-principles.md:10`) never mentions finalizers.
- `R/extract-variable.md:59`: for the same Python effect, "refuse or document it".
- `behavior-change-hazards.md:91` calls garbage collection timing "a limitation", but `limitations.md` has no entry, only an aside at `:93`.

Suggested fix: add a limitations entry that covers Python reference counting, link both pages to it, and drop "refuse or document".

### D11. Changing a function that is visible outside the workspace (Real)

- `limitations.md:76`: "the tool reports a warning".
  It names Make Method Static, Convert Static Method to Instance method, Extract Object from Arguments and Move Static Member, but none of those four pages mentions the warning.
  It now names Reorder Parameters too, whose page does mention it.
- `R/replace-parameter-with-value.md:99`: "implementations document this as a limitation or refuse", with no warning.
- `R/replace-duplicate-method.md:61` warns.
- `R/inline-function.md` (`inlineAll` deletes the definition) and `R/rename.md` don't say.
- `TODO.md:9` lists warning versus refusing as open for review.

Suggested fix: state the warning once, for every refactoring that renames, removes, moves or re-signs a visible symbol.

### D12. The protocol's list of common codes is incomplete (Real)

- The list in `request-and-result-protocol.md:101-107` says "Only these are common", yet `library-cli-mcp-and-editor-interfaces.md:40` requires `experimental-refactoring` in every CLI.
- A `selectionPattern` mismatch, a malformed pattern, and a pattern with more than one group have no common code (`request-and-result-protocol.md:31,37,49`), though they work the same in every language.

Suggested fix: complete the protocol's list.

### D14. C++ argument order in Inline Function (Likely)

Raised: CPP-10 in [2026-12-03.md](2026-12-03.md).

- `correctness-and-refusal-principles.md:96`: a refactoring may not "narrow or widen the set of allowed orders" unless the expressions are independent.
- `R/inline-function.md:38,82` assigns the arguments to locals "in the order the call evaluates the arguments".
  In C++ that order is unspecified, so this narrows it, and the page gives no independence rule.
- Make method static (`:121-122`), Convert to instance method (`:139`) and Extract object from arguments (`:137-138`) all have the rule.

Suggested fix: add it to Inline Function.

### D15. Experimental gate (Likely)

- `correctness-and-refusal-principles.md:50-52`: "the CLI refuses it without `--experimental`", and the core set is exempt "in C# and Python".
- The library, MCP server and language server have no gate, although `library-cli-mcp-and-editor-interfaces.md:4` says that the wrappers "behave identically".
  An MCP caller could run an experimental refactoring without knowing.
- `perf/README.md:14` and `perf/benchmark.py:82-90` run `rename` in every language without `--experimental`.
  By the rule, Java, TypeScript and C++ should refuse it, yet `README.md:28-30` shows timings for them.

Suggested fix: make the gate an option in the protocol, and say whether the core set covers all languages.

### D16. "Safety argument" section missing on 12 of 21 pages (Real)

Raised: MA-3 in [2026-12-03.md](2026-12-03.md), and finding 9 in [2026-12-22-pr-37-chain-exclusive-ifs.md](2026-12-22-pr-37-chain-exclusive-ifs.md).

- `correctness-and-refusal-principles.md:37`: "Each refactoring's page has a *Safety argument*".
- Missing on: convert-to-instance-method, extract-constant, extract-object-from-arguments, extract-variable, inline-function, make-method-static, replace-duplicate-method, replace-parameter-with-value, return-from-each-branch, simplify-constant-condition, split-variable, unroll-loop.
- Return from each branch has the argument under another heading ("Why it preserves behavior", `:51`), without assumptions.
- "Edge cases that must be handled (tests required)" is missing on simplify-constant-condition and unroll-loop, and on extract-iife it covers only a selection that returns.
  Extract IIFE is in the core set, and `R/extract-method.md:266` relies on its refusal cases.

Suggested fix: write them, or list them as pending in `TODO.md`, which doesn't mention them.

### D17. A variable declared in the selection and used after it (Possible)

- `R/extract-method.md:41`: "handled as that language's Extract IIFE handles it".
- `R/extract-iife.md` says how only for Java (`:150`) and TypeScript (`:151`, refuse).
  C#, C++, Rust and Go have no explicit rule.
- `TODO.md:93-94` records this for C++ only.

Suggested fix: add the rule for each language to Extract IIFE.

## Disagreements: protocol, interfaces and process

### D19. Prerelease version format (Real)

- `testing-releases-and-telemetry.md:37`: `<next version>-ci.<run number>`.
  `TODO.md:40` also uses `-ci.N`.
- `library-cli-mcp-and-editor-interfaces.md:146`: `X.Y.Z-main.N`.

Why it matters: the update check wouldn't recognize a `-ci` build.

Suggested fix: choose one format, and use it in both.

### D20. npm (Real)

- `library-cli-mcp-and-editor-interfaces.md:139-143` describes "the npm launcher of each tool" and `npm install --global riktig-cs`.
- The naming table in the same file (`:11-16`) and the packaging list (`testing-releases-and-telemetry.md:46`) don't mention npm.
- The table also has no TypeScript row (`riktig-ts` appears in `perf/README.md:62`), no Rust or Go, and Java is "[TBD]".

Suggested fix: complete the table, and have the packaging list link to it.

### D21. Checking a cursor that isn't on an identifier (Likely)

- `request-and-result-protocol.md:28,55`: for a cursor, the pattern "must match the whole identifier at the cursor".
- Six pages put the cursor on a keyword or a statement header: unroll-loop `:10`, simplify-constant-condition `:9`, split-and-condition `:10`, join-nested-ifs `:8`, consolidate-duplicate-conditional-fragments `:8`, chain-exclusive-ifs `:23`.
  Move statement into branches (`:8`) takes any statement.

Why it matters: MCP requires `selectionPattern`, and what it must match here is undefined.

Suggested fix: define it as the whole token at the cursor, or per page.

### D22. Several locations in one request (Possible)

- `request-and-result-protocol.md:25` mentions "each of several in one request" but shows only a single `location`.
- `keep` and `duplicate` (`R/replace-duplicate-method.md:10-11`) and `additionalOccurrences` (Extract Constant, Extract Variable) need more.
  Neither the position in the JSON nor the CLI syntax is defined.
- `test-case-format.md:100` allows "Only one selection per test file", so same-file cases for these can't be written with markers.

Suggested fix: define the JSON and CLI form in the protocol, and labeled markers in the test format.

### D23. Name of the new-name option (Real)

- Extract Constant uses `name` (`R/extract-constant.md:9`).
- Rename, Extract Method, Extract Variable and Split Variable use `newName`.

Suggested fix: use `newName`.

### D24. Import option missing where the rule is borrowed (Likely)

- `R/replace-duplicate-method.md:38` and `R/extract-object-from-arguments.md:156,169` use the import rules of Move static member, whose refusals suggest `allowImportChanges` (`R/move-static-member.md:61`).
- Neither page offers that option.

Suggested fix: add the option, or say that these refactorings always refuse.

### D25. Commit message in batch results (Likely)

- `commit-message-generation.md:52`: "Batch results produce one message with one trailer per action".
- The batch output (`request-and-result-protocol.md:135-151`) has no top-level `commit`, and each entry holds the full single result, which implies one `commit` per action.

Suggested fix: add a top-level `commit` to the batch output, and leave it out of the entries.

### D26. Make method static and Convert to instance method as inverses (Likely)

- `testing-releases-and-telemetry.md:13` fuzzes the round trip, and "the round trip must pass".
- Make method static produces a Python `@staticmethod` inside the class (`R/make-method-static.md:55-57`) and a C# `ref` or `in` struct parameter (`:31`).
- Convert refuses both: Python functions must be "at module level" (`R/convert-to-instance-method.md:185`), and the receiver can't be `ref`, `out` or `in` (`:175`).
- For the same reason, Convert's advice to use Move static member first (`:7`) fails in Python when the target is a class.

Suggested fix: limit the round trip to supported forms, or widen Convert.

### D27. VS Code extension (Real, minor)

- `library-cli-mcp-and-editor-interfaces.md:165`: "not planned for now".
- `TODO.md:194,220` lists it as remaining work, and `testing-releases-and-telemetry.md:46` packages it for the Marketplace.

Suggested fix: decide whether it is planned, and make all three say so.

### D28. Locating by pattern is missing from the agent guidance (Possible)

- `request-and-result-protocol.md:45-46` offers locations given only by a pattern, because positions are "the most common mistake" when an agent writes a request.
- `ai-agent-support.md:12-24` never mentions it, and tells agents to "correct the line and column".

Suggested fix: recommend it in the agent guidance.

### D29. Smaller wording conflicts

- Real: `R/extract-iife.md:6` says the function "captures nothing (except `this` in C++", but TypeScript also takes `this` from outside (`:95`).
- Real: `R/extract-iife.md:73` "Otherwise the tool declares a local interface" now follows a refusal (`:72`), not the condition it belongs to (`:70`).
- Possible: `std::source_location` is caller information in `correctness-and-refusal-principles.md:77` (refuse) and a line number in `limitations.md:42` (ignore).
  Neither says how to split its fields.
- Possible: `R/rename.md:34-35` keeps implicit names that a program can observe, but `:105` and `limitations.md:26` let an inferred JavaScript `.name` change.
- Real: `R/rename.md:84` shows the Unicode-escape example as a plain `a`; the escape was lost.
- Names vary: "Convert static method to instance method" is "Move static method to instance method" in `TODO.md:65-71`.
- Four pages recommend Inline Variable, and one of them also recommends Remove dead assignment: `R/return-from-each-branch.md:7`, `R/replace-parameter-with-value.md:14`, `R/split-variable.md:30` and `R/inline-function.md:43`.
  Neither has a page.

## Harmless restatement

Leave these as they are.

- `selectionPattern` in the protocol, the interfaces doc and the agent guidance: different audiences, and linked.
  Only D28 needs a fix.
- `report-issue` and consent in the interfaces doc and `ai-agent-support.md:59-64`.
- The `--commit` refusal codes in the protocol and commit docs: they match.
- The adversarial pass in `correctness-and-refusal-principles.md:48` and `testing-releases-and-telemetry.md:20-25`: a summary and the detail.
- Language versions in `correctness-and-refusal-principles.md:113-123` and `limitations.md:124-127`: linked and consistent.
- "Independent" expressions: defined once and linked, which is the model to copy.
- Extract Method referring to Extract IIFE instead of copying it.

## Factual errors noticed on the way

These are not one doc against another.
They come from knowledge of the languages; no code was run.

### F1. C# `for` and closures (high confidence)

`R/unroll-loop.md:29` says that a C# `for` that declares its variable has a new variable per iteration.
Only `foreach` does; a C# `for` shares one variable.
No result is unsafe, since closures in a C# body are refused.

### F2. Rust module cycles (high confidence)

`R/move-static-member.md:70` says that Rust forbids import cycles.
Rust forbids cycles between crates, not between modules of one crate, and these moves stay in one crate.
The result is needless refusals.

### F3. User-defined conversion of a literal

Raised: CS-9 in [2026-12-03.md](2026-12-03.md).

`R/replace-parameter-with-value.md:56,64-65` accepts a literal "after any implicit conversion" and says that evaluation order can't change.
A user-defined C# conversion can run code, and would move past later arguments.

### F4. Mutating a grouped struct parameter

Raised: CS-6 in [2026-12-03.md](2026-12-03.md).

`R/extract-object-from-arguments.md:112-114` doesn't cover a mutating method called on a grouped struct parameter.

## Coverage

Read in full:

- `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `TODO.md` and `perf/README.md`.
- The other nine top-level docs: principles, protocol, interfaces, limitations, hazards, test-case format, testing, releases and telemetry, agent support, and commit messages.
- All 21 files in `refactorings/`.
- Both earlier files in `reviews/`.

Also looked at: most of `perf/benchmark.py`, the link-check, perf-table and tidy-code workflows, `.mise.toml` and `tidy-code`.

Not checked:

- The language repos, so what `TODO.md` says about an implementation is unverified.
- External links.
- `perf/collect.py` (searched only), `dependabot-auto-merge.yml`, and `.claude/skills` (out of scope).
- Whether every finding in `2026-12-03.md` is now covered by the spec.
  "Raised" marks only the overlaps that were noticed.
