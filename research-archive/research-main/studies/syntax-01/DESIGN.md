# SYNTAX-01 — ALVA 完整紧凑投影（设计与执行计划）

> 状态：**DRAFT**。本文件供执行 agent 实现与验证；未授权任何模型调用，
> WP4 除外，且须先单独登记。
> 依据：`alva-core` 工作树（`codex/scale-write-path`，未提交）中
> `alva/src/ast.rs`、`alva/src/air.rs` 的 `compact_expr`、`alva/src/s_expr.rs`
> 的 `parse_compact_body`。

## 1. 问题

agent 实际读写的接口是函数体文本。现有紧凑投影只覆盖字面量、引用、调用，
以及以 `@` 前缀表示的二元运算、`if`、字段访问、`concat`；其余构造回退为
括号语法，且回退后整棵子树都是括号语法。

对 `examples/build_system` 与 `examples/store_split`（146 个函数，114 KB）
的统计：

| 构造 | 次数 | 现状 |
| --- | ---: | --- |
| `(ref x)` | 1,153 | 已覆盖 |
| `(call ...)` | 845 | 已覆盖（带连字符的名称除外） |
| `(string ...)` | 538 | 已覆盖 |
| `(let ...)` | 230 | 回退 |
| `(call concat ...)` | 154 | 覆盖，仍为二元嵌套 |
| `(if ...)` | 120 | `@if(c, t, e)` |
| `(field x "f")` | 116 | `@field(x, "f")` |
| `(try ...)` | 101 | 回退；其中 52 处是原样的 `(catch e (raise (ref e)))` |
| 带连字符的内建调用 | 61 | 回退 |
| `(fold ...)` | 40 | 回退 |

括号最大嵌套深度 28。多数真实函数体以 `let` 或 `try` 开头，因此整体回退。
此前报告的 12%–18% token 缩减是在合成语料上测得，该语料以调用和 `match`
为主，不代表真实代码。

## 2. 目标与非目标

**目标。**

1. **全覆盖**：每一种表达式、类型、声明都有紧凑写法；输出中不出现括号语法。
2. **熟悉**：采用模型已大量见过的表层形式（中缀运算、`let x = e;`、
   `if … { } else { }`、`p.name`、`f(a, b)`、`e?`）。
3. **无损**：`parse(project(g))` 得到的修订哈希与 `g` 逐位相同。
4. **规范**：同一 AIR 只有一种输出文本（固定的缩进、换行、括号规则）。

**非目标。**

- 不改 AIR 节点种类、不改语义哈希、不改类型检查与代码生成。
- 不在本阶段引入新的语言能力（见 §7，另行立项）。
- 不替换 `.alva` 文件格式。括号语法继续作为导入格式被接受。

## 3. 设计原则

- **输入宽松，输出规范。** 只要映射到同一节点，解析器接受常见同义拼写
  （`&&` 与 `and`、`||` 与 `or`、`!` 与 `not`、`%` 与 `mod`）；输出只用一种。
  这直接减少首次写回被拒。
- **双射优先于美观。** 任何不能无损往返的糖都不做。少见的 AST 形状用
  显式关键字表达（§4.6），不做归一化。
- **看起来像 Rust 的风险要正面处理。** 熟悉的外观会诱使模型写出 ALVA
  没有的东西（闭包、方法调用、`mut`、`&`、`.iter()`、泛型函数）。
  对这些形式解析器必须给出定向诊断："ALVA 没有 X，请用 Y"，并给出
  一行示例。这类拒绝的频率是 WP4 的观测指标。

## 4. 语法

以下用示例定义；实现者据此写出完整文法并在 WP1 提交。

### 4.1 类型

```text
string  i64  u8  f64  bool  bytes  nil
vec<T>   map<K, V>   result<T, E>
Package                      // 本模块类型
build.model.Package          // 限定名
```

### 4.2 字面量与引用

```text
42        // Int
42u       // UInt
1.5       // Float，必须含小数点
"text"    // Str，转义规则与现有字符串相同
true false nil
0x"deadbeef"   // Bytes
name      // Ref
```

### 4.3 运算、调用、字段

```text
a + b   a - b   a * b   a / b   a % b
a == b  a != b  a < b   a <= b  a > b  a >= b
a && b  a || b  !a
f(x, y)                    // Call
build.fs.read_string(p)    // 限定名调用
p.name                     // Field
```

优先级自高到低：一元 `!`；`* / %`；`+ -`；比较（不结合，`a < b < c` 报错）；
`&&`；`||`。输出时只在优先级需要处加圆括号。

**点号消歧。** 被调用位置与类型位置上的点分路径是限定名；其余位置的
`e.name` 是字段访问。ALVA 没有方法调用，所以 `a.b(...)` 恒为限定名调用。
实现前须确认检查器不允许局部 `Ref` 名称含点；若允许，限定名改用 `::`。

**连字符内建。** `is-ok`、`to-bytes`、`err-value`、`parse-int`、`to-string`、
`strip-prefix`、`ends-with`、`url-decode`、`to-hex`、`ct-eq` 在紧凑语法中
写作下划线形式（`is_ok` 等），与内部名称一一映射。须检查与用户函数名
冲突：若用户已定义 `is_ok`，该模块内此映射报错而不是静默选择。

**内建的两种编码。** AST 中 `(len x)` 是 `Expr::Len`，`(call len x)` 是
`Expr::Call("len", …)`，两者是不同节点、不同哈希。紧凑语法规定：

```text
len(x)     // Call("len", [x])，语料中的常见形式
@len(x)    // Expr::Len 等专用节点
```

实现者须在 WP1 统计两种编码在全部语料中的次数；若专用节点才是多数，
对调两者的写法。无论哪种，映射必须是双射。

### 4.4 语句序列、let、if

```text
fn dep_output_of(all: vec<build.model.Package>, name: string) -> string pure {
  let found = build.model.find_package(all, name);
  if is_ok(found) { unwrap(found).output_hash } else { "" }
}
```

- `let x = e;` 与 `let x: T = e;`。`let` 之后同一花括号内的剩余部分是它的体。
- `if c { … } else { … }`，`else` 必须出现（AST 有三个子节点）。
- `else if` 是 `else { if … }` 的输出简写，解析后节点相同。

**花括号的指称规则（保证双射）。** 分隔用花括号出现在 `fn`、`if`、`else`、
`for`、`loop`、`match` 分支、`catch` 之后，其内容是分号分隔的项序列 S：

```text
denote(e)                 = e
denote(let x = v; rest)   = Let(x, v, denote(rest))
denote(e1; …; en) (n ≥ 2) = Block([e1, …])，其中遇到 let 时
                            该 let 吸收其后的全部项
```

函数体是 `Vec<Expr>`：顶层项序列直接对应该列表，`let` 同样吸收其后的项。

### 4.5 错误处理

```text
let text = build.fs.read_string(path)?;     // Try(e, "e", Raise(Ref("e")))
let v = parse(s) catch err { fallback(err) };   // 一般形式 Try(e, "err", handler)
raise e
ok(x)   err(x)
```

`?` 仅在处理器恰为"以绑定名 `e` 原样抛出"时输出；绑定名不同或处理器不同
一律输出 `catch` 形式。解析 `?` 时固定生成绑定名 `e`。

### 4.6 少见形状的显式写法

`denote` 规则无法产生的 AST 形状用关键字表达，保证全覆盖：

```text
block { a }                    // 单元素 Block
block { do { let x = v; a }; b }   // Block 中的 let 不延伸到末尾
do { … }                       // 表达式位置上应用 denote 规则
```

输出器优先使用 §4.4 的普通写法；仅当普通写法不能复现原节点时使用
`block` / `do`。WP1 须报告语料中这些形式出现的次数，预期接近零。

### 4.7 迭代

对应现有节点，不新增语义：

```text
for i in range(0, len(xs)) with out: vec<string> = vec<string>[] {
  let x = get(xs, i);
  if x == "" { out } else { append(out, x) }
}                                              // Fold

loop with acc: i64 = 0 inv acc >= 0 while cond { body }   // Loop，inv 可省

any x in xs { pred }    all x in xs { pred }    find x in xs { pred }
```

### 4.8 记录、枚举、集合

```text
Package { name: n, deps: ds }             // Record
Package { ..base, state: s }              // RecordUpdate
BuildState.built                          // Variant
match BuildState s { pending => "P", built => "B", cached => "C", failed => "F" }
vec<string>[a, b]      vec<string>[]      // VecLit
map<string, i64>{ k: v }                  // MapLit
e as i64                                  // As
```

`Variant` 与字段访问、限定名都用点号：`T.v` 中 `T` 是类型名时为 `Variant`。
解析时需要类型名表；若实现上不便，改用 `T::v`，在 WP1 中二选一并说明。

### 4.9 声明

```text
module build.store version "0.8.0-dev"
dep build.model "0.8.0-dev"
cap io, unsafe-ffi
export manifest_dir, state_dir, save_package

type BuildState = enum { pending, built, cached, failed }
type Package = record { name: string, deps: vec<string>, state: BuildState }
type Id = string

fn f(x: i64) -> i64 pure
  pre x >= 0
  post result >= x
{ x + 1 }

fn save(root: string, p: Package) -> result<nil, string> eff io { … }

extern fn now() -> i64 eff io unsafe = "<template>"
test name { … }
bench name budget 5 { setup…; body }
```

`extern`、`test`、`bench` 的字段须与 `ExternDef`、`TestDef`、`BenchDef`
一一对应；本文未穷举的字段由实现者补全并写入文法。

## 5. 接口变化

- `read_function`、`read_target` 及其声明、直接上下文：`projection=compact`
  时全部用紧凑语法，包括签名与上下文中的类型声明。
- `replace_function_body`、`prepare_change`：继续同时接受两种语法。
- 诊断的行列号指向 agent 提交的文本，并尽量附带出错构造的正确写法。
- 默认投影暂不改变；是否改默认由 WP4 的结果决定。

## 6. 工作包

共同规则沿用 `studies/scale-01/EXECUTION-PLAN.md` 第 0 节。

### WP1 — 文法与无损往返（零模型）

**做什么。** 写出完整文法；实现输出器与解析器；覆盖 `ast.rs` 中 `Expr` 的
全部变体、`TypeExpr`、`TypeKind`、`FnDef`、`ExternDef`、`TestDef`、`BenchDef`、
模块头。

**通过标准。**

| 项 | 标准 |
| --- | --- |
| 覆盖 | `Expr` 每个变体至少一个往返单元测试；输出中括号语法出现 0 次 |
| 往返 | 对 `examples/`、`alva/examples/`、`tests/` 下全部合法 `.alva`，逐函数与逐模块 `parse(project(g))` 的修订哈希与原值相同，失败数为 0 |
| 随机往返 | 按文法生成不少于 10,000 个随机 AST（含 §4.6 的少见形状），往返失败数为 0 |
| 规范性 | `project(parse(project(g))) == project(g)` 逐字节成立 |
| 既有测试 | 全部通过；括号语法输入的行为不变 |
| 报告 | 两种内建编码的次数；`block` / `do` 的次数；点号消歧的最终决定 |

### WP2 — 诊断（零模型）

**做什么。** 为常见的"像 Rust 但 ALVA 没有"的写法提供定向诊断：闭包、
方法调用、`mut`、`&`、`return`、`while`、`for x in xs`（无累加器）、
`match` 缺类型名、缺 `else`、`a < b < c`。

**通过标准。** 上述每种写法各有一个测试，断言错误码、行列号，以及消息中
含有可直接照抄的正确写法。

### WP3 — 零模型 token 计数

**做什么。** 用两种分词器对三种文本计数：括号语法、现有紧凑投影、
新紧凑投影。

**必须分别报告。**

- 真实语料（两个示例项目）与合成语料分开，不合并。
- 函数体、签名、类型声明、`read_target` 完整回复各自的数字。
- 按函数的分布（中位数、10% 与 90% 分位、最差的 5 个函数），不只报总量。

**判定。** 真实语料上，新投影相对括号语法的函数体 token 中位缩减 ≥ 30%，
且没有任何函数变长。达不到则报告原因并停止，不进入 WP4。
30% 是据 §1 的构造频率估计的预期，不是已测结果。

### WP4 — 一次通过率（模型实验，须单独登记）

**问题。** 新投影是否让模型写回的函数体更容易一次通过解析与检查，
且不降低最终正确率？

**设计。** 沿用 `benchmarks/context_v4` 的 runner 与用量核算。三臂只差
投影：括号语法、现有紧凑、新紧凑。任务由未参与本设计的一方新写，
不复用已消耗的任务集；至少 12 个任务，每格 2 次；模型 DeepSeek Flash。

**指标。**

- 主指标：首次 `prepare_change` 即通过解析与检查的比例。
- 次指标：每次正确完成的 token 成本；最终正确率；解析拒绝、语义拒绝、
  "ALVA 没有 X"类拒绝各自的次数。

**冻结前须完成功效模拟**，确认在观测到的基线下阈值可达。

**判定。**

| 结果 | 处置 |
| --- | --- |
| 首次通过率提高，正确率不降，token 成本不升 | 新投影设为默认 |
| 首次通过率提高，但"ALVA 没有 X"类拒绝明显增多 | 保留为可选；先加强诊断与文档再议 |
| 无改善 | 保持现状；不在同一任务集上反复调整语法 |

### WP5 — 文档与 Skill

仅在 WP4 判定为设默认后进行：更新 `integrations/skills/alva/` 的参考与
示例为紧凑语法；语言参考给出"与 Rust 的差异"一节。

## 7. 另行立项的语言改动（不在本研究内）

以下会改变 AIR 或语义哈希，需单独评审：

1. **内建的两种编码合并为一种。** 同一操作两种节点、两种哈希，会让内容
   寻址的去重与差异比较失真。
2. **可变参数拼接或字符串插值。** `concat` 只能二元，154 处调用多为嵌套。
3. **按元素迭代与 `map` / `filter`。** 现在替换列表中一个元素要用下标 `fold`
   重建整个列表。
4. **类型化错误。** 错误基本都是 `string`；改为枚举后穷尽匹配才能发挥
   自检测作用。

## 8. 风险

- 熟悉的外观可能提高臆造特性的比例（§3）。WP4 单独计数。
- 双射规则（§4.4、§4.6）的边角情形可能比预期多；以 WP1 的随机往返为准。
- 本设计基于未提交的工作树；实现前须以实际提交为基线重新核对 §1 的现状。
