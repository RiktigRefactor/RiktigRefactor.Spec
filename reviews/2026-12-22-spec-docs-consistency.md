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
- D is a disagreement, U a duplication, and F a factual error about a language.
- Both sides of each finding were read again before it was recorded.
- A script checked every relative link and `#anchor` and found none broken, so the link problems below are about content only.

## Summary

Fix first: D1 to D8 and F1, where implementations would behave differently or a result could be unsafe.
Then D12, a sentence on all 21 refactoring pages that is out of date, and D16, the "Safety argument" sections that 12 pages lack.

## Disagreements: unsafe, or implementations would differ

### D1. Lost comments: warning or refusal? (Real)

- `correctness-and-refusal-principles.md:111`: "Any case where trivia cannot be preserved is reported as a warning".
  `limitations.md:132` also says "reported as result warnings".
- Seven pages refuse instead:
  - `R/return-from-each-branch.md:71`
  - `R/simplify-constant-condition.md:60,75`
  - `R/extract-constant.md:87`
  - `R/unroll-loop.md:75` (line 87 also says "kept or the loop is refused")
  - `R/split-and-condition.md:114`
  - `R/join-nested-ifs.md:85`
  - `R/chain-exclusive-ifs.md:61` (Go)
- `R/inline-function.md:60` refuses while linking to that Trivia section as its authority.

Why it matters: the same input succeeds with a warning or is refused, depending on which doc was read.

Suggested fix: in the principle, say that a lost comment is refused and other trivia changes give a warning.
Update limitations to match.

### D2. Failed re-binding check: ordinary refusal or tool bug? (Real)

- `correctness-and-refusal-principles.md:73`: if any check fails, "refused (reason code `internal-verification-failed`) and the failure is reported as a bug".
- `R/rename.md:30-32` makes the same check the normal way to detect capture: "Refuse if any binding changed".
  Capture is a required edge case (`:69`).
- These pages do the same:
  - `R/move-static-member.md:47`
  - `R/make-method-static.md:114`
  - `R/convert-to-instance-method.md:117`
  - `R/chain-exclusive-ifs.md:183` (a narrowing error "refuses the result")
  - `R/consolidate-duplicate-conditional-fragments.md:124`
- `test-case-format.md:37` uses `"refuse": "binding-would-change"`, a different code for this situation.

Why it matters: ordinary name conflicts would be reported as tool bugs, or the codes would differ by repo.

Suggested fix: say that a conflict the page predicts gets a language-specific code, and that `internal-verification-failed` is only for failures no precondition explains.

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

### D4. Dynamic access by name: refuse, or refuse or warn? (Real)

- `R/rename.md:10`: without `allowDynamicAccess`, "the tool refuses".
- `R/rename.md:63` ("Refused or warned about"), `behavior-change-hazards.md:54` ("refused or gets a warning") and `limitations.md:16` ("refuses or warns") leave it open.
- Move static member (`:128`), Make method static (`:149`) and Convert to instance method (`:184`) refuse, and offer no option.

Suggested fix: refuse by default, and warn only with the option.
Say which refactorings have `allowDynamicAccess`.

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

### D7. Copying a lambda: refused on two pages, not mentioned in Unroll loop (Real omission)

Raised: CS-10 and CPP-7 in [2026-12-03.md](2026-12-03.md).

- `R/move-statement-into-branches.md:81-82` refuses C# lambdas when more than one copy is made, because the "delegates would no longer be equal".
- `R/consolidate-duplicate-conditional-fragments.md:107-111` does the same for merging copies.
- `R/unroll-loop.md:79-87` also copies code but has no such rule.
  Lines 28-29 discuss closures only for variable capture.

Suggested fix: give the "separate function, type, or variable at each place it is written" list one home (H-12), and make Unroll loop follow it.

### D8. Names used by convention: Make method static doesn't check them (Real omission)

Raised: BS-9 and TS2-3 in [2026-12-03.md](2026-12-03.md); JV-2 and JV-8 for Replace parameter with value.

- Refused in `R/rename.md:56-57`, `R/extract-method.md:227`, `R/convert-to-instance-method.md:163-164` and `R/move-static-member.md:110,124`.
- `R/make-method-static.md:137-152` has no H-4 precondition, so a TypeScript `toString` or `toJSON`, or a Python `__len__`, can be made static.
- `R/replace-parameter-with-value.md:86-97` checks only overload clashes.
  Reducing `toString(int)` to `toString()`, or changing `main`, isn't covered.
- Possible: `R/convert-to-instance-method.md:165` accepts C# `Dispose` and `GetEnumerator` through the re-binding check, while Extract Method refuses them.

Suggested fix: one shared rule for any refactoring that gives a member a new name, signature or container.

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
- `R/replace-parameter-with-value.md:99`: "implementations document this as a limitation or refuse", with no warning.
- `R/replace-duplicate-method.md:61` warns.
- `R/inline-function.md` (`inlineAll` deletes the definition) and `R/rename.md` don't say.
- `TODO.md:9` lists warning versus refusing as open for review.

Suggested fix: state the warning once, for every refactoring that renames, removes, moves or re-signs a visible symbol.

### D12. "Codes the spec defines" is out of date in 22 places (Real)

- All 21 refactoring pages end with "this spec lists none, except `internal-verification-failed`".
- `request-and-result-protocol.md:101-107` also defines `pattern-not-found`, `pattern-ambiguous`, `not-a-git-repository`, `uncommitted-changes`, `commit-unsupported-for-batch` and the warning `commit-failed`.
- That list says "Only these are common", yet `library-cli-mcp-and-editor-interfaces.md:40` requires `experimental-refactoring` in every CLI.
- A `selectionPattern` mismatch, a malformed pattern, and a pattern with more than one group have no common code (`request-and-result-protocol.md:31,37,49`), though they work the same in every language.

Suggested fix: complete the protocol's list, and delete the sentence from the pages (see U1).

### D13. `allowCallerInfoChanges` is required everywhere but mostly missing (Real omission)

`correctness-and-refusal-principles.md:80`: "Every refactoring except Rename … takes the option".

| How the page treats it | Pages |
| --- | --- |
| Listed under Input | consolidate-duplicate-conditional-fragments, move-statement-into-branches, split-and-condition, join-nested-ifs, extract-method, extract-variable |
| Only in preconditions | inline-function, replace-duplicate-method, replace-parameter-with-value |
| Explicitly not needed | chain-exclusive-ifs (`:34`) |
| Never mentioned | convert-to-instance-method, extract-constant, extract-iife, extract-object-from-arguments, make-method-static, move-static-member, return-from-each-branch, simplify-constant-condition, split-variable, unroll-loop |

- Extract Constant replaces an argument's text, which changes `[CallerArgumentExpression]`, and says nothing.
- `R/split-variable.md:59` refuses `[CallerArgumentExpression]` outright, with no option.
- `R/extract-iife.md:175` and `R/extract-method.md:250` say that the generated function's name is "not behavior", linking to limitations, which never says that.
  The principle (`correctness-and-refusal-principles.md:77-81`) treats C++ `__func__` as caller information.

Suggested fix: say in the principle that the option is implicit on every page, and list only exceptions.
Correct the two assumptions.

### D14. C++ argument order in Inline Function (Likely)

Raised: CPP-10 in [2026-12-03.md](2026-12-03.md).

- `correctness-and-refusal-principles.md:96`: a refactoring "may not narrow or widen the set of allowed orders" unless the expressions are independent.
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
- "Edge cases that must be handled (tests required)" is missing on extract-iife, simplify-constant-condition and unroll-loop.
  Extract IIFE is in the core set, and `R/extract-method.md:266` relies on its refusal cases.

Suggested fix: write them, or list them as pending in `TODO.md`, which doesn't mention them.

### D17. A variable declared in the selection and used after it (Possible)

- `R/extract-method.md:41`: "handled as that language's Extract IIFE handles it".
- `R/extract-iife.md` says how only for Java (`:150`) and TypeScript (`:151`, refuse).
  C#, C++, Rust and Go have no explicit rule.
- `TODO.md:93-94` records this for C++ only.

Suggested fix: add the rule for each language to Extract IIFE.

## Disagreements: protocol, interfaces and process

### D18. Is a new refusal code a minor or a patch version? (Real)

- `request-and-result-protocol.md:98`: "in any minor version", with a link to Releases.
- The linked section, `testing-releases-and-telemetry.md:34-36`, says patch.

Suggested fix: the protocol should say "any version".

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
  The capitalization of refactoring names also varies.
- Four pages recommend Inline Variable, and one of them also recommends Remove dead assignment: `R/return-from-each-branch.md:7`, `R/replace-parameter-with-value.md:14`, `R/split-variable.md:30` and `R/inline-function.md:43`.
  Neither has a page.

## Stale items in TODO.md

- `:52` lists Extract Method as a gap, but `R/extract-method.md` exists.
- `:53` says "not among the 13", but there are 21 pages.
- `:219` says "the four new refactorings", which no longer identifies anything.
- `:33` and `:46` are the same decision, the commit prefix for docs.
- `:102` and `:186` both list Java Unicode escapes.
- `:198` refers to the Spec's `guidance.md`, which isn't in the repo.
  `:45` says that it exists only on an unpushed branch.
- `:244` refers to an "After every task" list in `AGENTS.md`, which now has only a list of skills.
- `:96` asks whether C++ `__func__` changing on rename is intended.
  `correctness-and-refusal-principles.md:77-80` already exempts Rename, so it looks answered.
  `limitations.md:58` names only C# features and could say so.
- `:136`, on the evaluation-order wording, is still accurate and open.
- `:59-73` ("Agents stopped 2026-11-23") looks stale, but that can't be confirmed without the other repos.

## Harmful duplication: rules that can drift, or already have

### U1. "Refusal reasons" boilerplate

It is on all 21 pages, word for word, and already wrong (D12).
`R/move-static-member.md:246` and `R/convert-to-instance-method.md:212` add a line on suggestions, which restates `correctness-and-refusal-principles.md:23`.

Single home: `request-and-result-protocol.md`.
Delete the section from the pages, keeping those two examples if wanted.

### U2. Rules shared by the `if` refactorings

- Re-indenting and recorded source text: nearly identical in consolidate-duplicate-conditional-fragments `:114-115`, move-statement-into-branches `:83-84` and split-and-condition `:116-117`.
  Join nested ifs (`:87`) links instead, which is the better pattern.
- Statements that can't be moved or copied: already drifted.
  Move statement into branches (`:74`) includes TypeScript `let`, `const`, `class` and functions; Consolidate (`:116`) omits TypeScript.
- Leaving a branch runs code: consolidate-duplicate-conditional-fragments `:105` and move-statement-into-branches `:80`, with no conflict found.
- Directives and macros: consolidate-duplicate-conditional-fragments `:121`, move-statement-into-branches `:85`, split-and-condition `:115`, join-nested-ifs `:86` and chain-exclusive-ifs `:106-107`, with no conflict found.

Single home: a shared "Moving and copying statements" section, which Unroll loop would also use (D7).

### U3. New-name checks

They are written separately on seven pages: extract-method `:217-230`, extract-variable `:47-51`, extract-constant `:77`, split-variable `:58`, inline-function `:72-78`, extract-object-from-arguments `:154`, and rename.
Drift: only Extract Method checks for the new name in conditionally excluded code, and states a list of names used by convention for a new function.

Single home: a "New names" section in the principles.
The pages keep only their scope rules.

### U4. "Not virtual, not an override, not an interface implementation"

It is in move-static-member `:124`, make-method-static `:139`, replace-duplicate-method `:52` and replace-parameter-with-value `:92`.
Drift: names used by convention are covered in only some of them (D8).

Single home: the principles, or H-3 and H-4.

### U5. The caller-information option

It is restated on nine pages and missing on ten (D13).

Single home: the "Caller information" section of `correctness-and-refusal-principles.md`.

### U6. Version rules for refusal codes

They are in `request-and-result-protocol.md:98`, and three times in `testing-releases-and-telemetry.md` (`:34`, `:35-36`, `:39`).
They have drifted (D18).

Single home: the Releases section.

### U7. Lists of refactorings, with no master index

- The MCP tools (`library-cli-mcp-and-editor-interfaces.md:157`) and the commit subjects (`commit-message-generation.md:23-43`) both match the 21 pages today.
- The fuzzing list (`testing-releases-and-telemetry.md:12`) says "each refactoring" but names 7 of 21.
- `README.md` lists none.

Single home: one index table with the name, the MCP and CLI name, cursor or range, and the options.

### U8. What is out of scope as behavior

`correctness-and-refusal-principles.md:10-13` and `limitations.md:8-9` give the same list and the same compiler-warning rule.
There is no drift yet.

Single home: `limitations.md`.

### U9. Trivia

`correctness-and-refusal-principles.md:110-111` and `limitations.md:131-132` say the same.
Both conflict with the pages (D1).

Single home: the principles.

### U10. Small repeats that agree

- The CPython integer range -5 to 256: unroll-loop `:73` and inline-function `:104`.
- The null-receiver rules: make-method-static `:124-135` and convert-to-instance-method `:141-152`, which links to the first for the definition.
- The rule for `expr.m()` on a static member, four times in `R/move-static-member.md` (`:44`, `:127`, `:175`, `:233`).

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

### F1. C# `for` and closures (high confidence, unsafe as written)

`R/unroll-loop.md:29` says that a C# `for` that declares its variable has a new variable per iteration.
Only `foreach` does; a C# `for` shares one variable, so closures in the body would change behavior.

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
