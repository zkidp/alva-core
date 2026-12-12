# LANGUAGE-EVIDENCE-01C — Protocol (pre-registered)

> Status: **FROZEN BEFORE IMPLEMENTATION（2026-08-20）** · compiler
> `alva-v0.14.1-rfc0008` (f54155f) 与 01B spec/cases 均不动 · zero LLM
> agent trials · 所有 reference 实现只跑已 frozen 的 34 个 acceptance cases。

## 1. Objective

把 01B 三个 workload（resolver / policy / event）在 **Rust · Go ·
TypeScript · Python** 各实现一遍，跑同一套 frozen acceptance，按
pre-registered 结构指标做 cross-language 对照，回答：

> Alva 保持一个更小、compiler-owned 的 semantic core，得到什么、付出什么？

不做 “Alva 比主流语言更好/更差” 的竞赛性 claim。

## 2. Frozen inputs

- `01B/RESOLVER/RESOLVER-CASES.json`（11 cases，SHA256
  `8CDCE9C9D31CF32B189A2C01C3A2A0F86AD347BAD88BB3EA91272408E750C4FE`）
- `01B/POLICY/POLICY-CASES.json`（12 cases，SHA256
  `B3AEA94030BD9181197573AC12B4095B38EF166963193CF1E947DE3EFB5640E3`）
- `01B/EVENT/EVENT-CASES.json`（11 cases，SHA256
  `C5922FE19FDB1A3BD9366400E936BC7A89A2774D8B39C9ABEB845B16FF4ECDF9`）

每个 01C workload 目录内复制一份并校验 SHA，保证自包含。

## 3. Algorithmic contracts (same obligations per language)

### R1 resolver

1. 约束：`any` / exact / `>=` / `<` / 逗号交集；dotted numeric 逐分量比较。
2. 遍历确定性：所有 key 迭代显式排序。
3. selected version = 满足交集约束的最高版本。
4. dependency closure = 所有满足约束版本声明的依赖并集（registry-graph
   读法；R01 要求）。
5. 失败：missing / conflict(package, contributing constraints) /
   cycle(shortest chain from root)。
6. plan：拓扑（依赖先于依赖者），tie 按包名字典序，root 不输出。

### R2 policy

1. 每条 rule 对 subject 求值（eq/ne/gt/gte/lt/lte/in；缺字段 → false；
   无 coercion）。
2. matched rules 按 priority desc、id asc 排序。
3. deny 优先；否则 allow；否则 default。flags = flag:* 标签按求值顺序；
   matched ids 按求值顺序；default_applied = 无 allow/deny 命中。

### R3 event

1. stages 从左到右；filter（字段解析 top-level → payload，缺字段 →
   false）/ map（`{target: payload[target]}`）/ group（key 来自 payload，
   first-appearance 顺序，aggs count/sum/min/max，非数值 sum→0、min/max
   忽略）/ sort（stable，by 字段 top-level → payload，asc/desc）。
2. 空 events → `[]`；空 pipeline → 原样；重复保留；不排序不改序。

## 4. Harness contract

每个实现读取 frozen cases JSON，逐 case evaluate + deep equal，输出：

```text
CASE <id> true|false
```

（与 Alva run log 同格式），任一 false → 非零退出。确定性 = 连续 3 次
运行字节一致。

## 5. Primary metrics（mechanically extracted / structurally coded）

Metrics split into two classes. **Mechanically extracted** counts are
produced by `collect_01c_metrics.py` from source text:

```text
LOC · fn/struct/enum counts · mutation operations · construct family
occurrences · record-update sites (Alva) · generic_type_applications ·
generic_abstraction_definitions
```

**Structurally coded** metrics are judged against a short coding rubric
(report §11 / `LANGUAGE-EVIDENCE-01C-REPORT.md`):

```text
M3 variant representation burden · M4 aliasing/state-change model ·
M6 library classification · M7 invalid-state surface
```

Original metric list (informative):

```text
M1 correctness / determinism
M2 semantic construct families（record/struct · sum/union/tagged ·
   generic · map · vec/list · fold/loop · pattern match ·
   result/exception · mutation · higher-order · custom comparator）
M3 variant representation burden（Resolver result：
   irrelevant payload slots · invalid representable states ·
   manual tag comparisons · exhaustive-match support）
M4 record-update / state-change burden（mutation / reconstruction /
   update syntax / spread / helper；sites；explicit vs implicit）
M5 generic abstraction usage（是否出现跨具体类型算法复制）
M6 library reliance（stdlib / external dep / hand-written per
   capability：regex · URI · comparator sort · string ordering ·
   group helper）
M7 invalid-state / verification surface（representational invalid
   states · statically rejected · runtime-only）
```

## 6. Secondary metric

```text
LOC / tokens（报告，不参与 verdict）
```

## 7. Execution discipline

```text
protocol freeze → per-language implementation + acceptance run →
determinism replay ×3 → per-language freeze → unified comparison →
frozen report
```

实现顺序固定：Rust → Go → TypeScript → Python；每完成一个 workload ×
language 就记录，不因单语言结果改 contract。

## 8. Pre-registered expectation

- Rust/TypeScript 的 Resolver variant 表示预计比 Alva 更干净；
- Python 预计最短、stdlib 最强；
- Alva 预计在 record-update 显式性、结构确定性、uniform representation
  上有区分度；
- 最终报告以 trade-off profile 呈现，不以 win-count 呈现。
