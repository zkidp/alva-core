# External search-noise comparison registration v1

Registered before executing compare_external_noise.py. No task text or results informed the choice. This implements PROTOCOL-DRAFT §5(3), not a new threshold.

Baseline: BurntSushi/ripgrep tag 14.1.1, peeled commit 4649aa9700619f94cf9c66876e9549d83420e16c. ripgrep is an established Rust command-line project with multiple library components, selected before counts were observed. Scope: all git-tracked *.rs files, including tests, CLI, library sources and checked-in generated code. No external dependencies or macro expansions. The full source list and hashes will be reported.

Universe: all 155 original S1 function/type definitions from the pinned ALVA compiler's AST index. Compare exact final name segments, case sensitively, using identical ASCII identifier word boundaries (?<![A-Za-z0-9_]) and (?![A-Za-z0-9_]) in both projects. Count matching source lines, including strings and comments. Count definitions using each language's parser: ALVA project-index; tree-sitter 0.25.2 with tree-sitter-rust 0.24.0 for Rust. Rust function_item (including methods/tests) and function_signature_item (including extern declarations) count as function definitions/declarations; struct_item, enum_item and type_item count as type definitions. Macro token trees are not expanded. Report parser errors; any parser error prevents declaring this comparison passed.

Report every symbol, including zeros and the non-writable entry component. Conservative qualification applies the original non-lower-noise requirement separately to matching-line counts and same-name definition counts for every writable symbol, a superset of task target definitions. Task-keyword coverage must be checked privately; a missing keyword prevents substituting this superset audit for the task-keyword clause. No aggregate can hide a symbol that has lower counts than the real project. Preserve any failed rows and do not switch the baseline.

Limitation: many ALVA-specific names may have no match in a Rust project. Passing this literal comparison would not establish equivalent semantic search difficulty or external ecological validity.
