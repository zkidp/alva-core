# SYNTAX-01 WP2 报告

闭包、方法调用、`mut`、借用、`return`、裸 `while`、无累加器的 `for`、缺枚举类型的 `match`、缺 `else` 和链式比较各有一条测试。10 条均验证 `E_AEP_COMPACT_PARSE`、行列位置及替代示例。点分调用按文法解析为限定函数名，方法诊断适用于括号后或调用结果后继续接方法的无歧义形式。

复现使用 `cargo test --manifest-path alva/Cargo.toml diagnostics_point_to_rejected_syntax`。
