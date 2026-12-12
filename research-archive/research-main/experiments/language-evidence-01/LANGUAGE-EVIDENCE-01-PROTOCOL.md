# LANGUAGE-EVIDENCE-01 — Protocol

> Status: **DRAFT v2（2026-08-20）** · zero LLM agents · pure language/compiler
> stress. Containers: `research/language-evidence-01/`（01A、01B 输出目录）。

## 1. Objective

Answer, workload-first and without a pre-committed conclusion:

> **When Alva carries new real programs, which language expressions force
> repeated boilerplate, low-level transformation, type-system workarounds, or
> dropping into Rust FFI?**

Not:

> “Prove that Alva needs generics / payload enums / …”

## 2. Structure: one standardized deep workload + breadth replication

```text
LANGUAGE-EVIDENCE-01A   JSON Schema Draft 2020-12 Validator
                        → standardized deep workload (external, language-agnostic
                          test suite)

LANGUAGE-EVIDENCE-01B   package/dependency resolver
                        rules/policy engine
                        event/log processing pipeline
                        → breadth / cross-domain replication
```

01A 先作为“深度试金石”；它发现的 pressure（record-update、query、ADT、
generic、resource）再通过 01B 判断是否跨领域独立复现。证据链强度：
**一个外部标准化 deep benchmark + 多个跨领域 replication workload**。

## 3. 01A — JSON Schema 2020-12 Validator（deep benchmark）

### Why

官方 **JSON-Schema-Test-Suite** 是 language-agnostic、给任何语言实现的
validator 做一致性测试的现成外部标准（覆盖 2020-12 / 2019-09 / 07 / 06）。
如果 Alva 能用小的语义词汇实现并通过官方 suite，是**外部标准**证明表达力，
不是自证。其复杂度天然施压：

```text
JSON ADT（Json = Null | Bool | Number | String | Array | Object）
collection/query（anyOf/allOf/oneOf → any/all/find/fold）
map/record 交互（properties/additionalProperties/patternProperties/
  dependentRequired → keys、membership、差集、evaluated keys）
递归与图（$defs/$ref/$dynamicRef/$dynamicAnchor → 递归、cycle、scope）
结果 + accumulated semantic state（unevaluatedProperties/Items →
  ValidationResult { valid; errors; evaluated_* } 合并 → record-update pressure）
error model（keyword / instance_path / schema_path / message → structured
  diagnostics）
```

### JSV staged levels（固定 5 级，不一口气实现 2020-12）

```text
JSV-L1  Primitive validation
        type · enum · const · minimum/maximum/multipleOf ·
        minLength/maxLength · minItems/maxItems · required

JSV-L2  Structural validation
        properties · additionalProperties · items · prefixItems ·
        contains · minProperties/maxProperties · uniqueItems

JSV-L3  Composition
        allOf · anyOf · oneOf · not · if/then/else
        （预计这里最先暴露 collection/query 缺口）

JSV-L4  References
        $defs · $ref · $id · $anchor → 之后 $dynamicRef/$dynamicAnchor
        （graph/scoping/recursive data modeling）

JSV-L5  Full difficult semantics
        unevaluatedProperties · unevaluatedItems · dependentSchemas ·
        patternProperties（format 作为 annotation/assertion 可选，晚做）
```

### Harness（无 Agent）

```text
官方 JSON-Schema-Test-Suite（frozen revision，固定 2020-12 目录）
        ↓
外部 deterministic loader（解析 {schema, data, valid} 用例）
        ↓
Alva validator（纯语言/compiler stress，无 LLM）
        ↓
valid?（true/false）
        ↓
与 expected 比较 → PASS/FAIL 矩阵
```

结果矩阵模板：

| 功能组 | 官方 tests | PASS % | Alva friction |
|---|---:|---:|---|
| primitives | N | x% | — |
| objects | N | x% | contains pressure |
| arrays | N | x% | manual fold |
| composition | N | x% | any/all pressure |
| refs | N | x% | ADT/recursive pressure |
| unevaluated | N | x% | record-update/state pressure |

## 4. 01B — breadth workloads

- package/dependency resolver
- rules/policy engine
- event/log processing pipeline

各自自然产生数据结构、状态变化、集合处理、错误传播、模块交互。用于确认
01A 的 pressure 是否跨领域复现；无 Agent。

## 5. Friction / pressure taxonomy

每个摩擦记录一个主类，并标 pressure 信号：

```text
LANGUAGE_GAP / COMPILER_BUG / LIBRARY_GAP / FFI_GAP / PERFORMANCE_GAP /
AGENT_INTERFACE_GAP（只记录，不计入语言证据）

ADT_PRESSURE      tag+irrelevant fields、manual discriminator、
                  invalid-state、parallel arrays
GENERIC_PRESSURE  same semantic implementation duplicated across N concrete
                  types
RESOURCE_PRESSURE file/socket/lock/stream lifecycle workarounds
```

聚类在收集之后进行，不在之前。

## 6. L1 re-validation targets（在 01A/01B 中自然复现才推进）

### L1-1 — Record update semantics

```text
old record type        = T
updates fields         ⊆ fields(T)
each value matches declared field type
unspecified fields preserve identity/value
unknown field          => static error
duplicate field        => static error
result type            = T
```

预期信号源：`unevaluatedProperties`/annotation 合并导致的大规模
full-record reconstruction（历史：Workflow ≈18 sites；Build ≈10 sites）。

### L1-2 — Minimal collection/query algebra

```text
contains · any · all · find   （filter/map TBD；不引 generics）
```

预期信号源：`anyOf/allOf/oneOf`、`contains`、`uniqueItems` 手写
fold/scan（历史：dependency checking、`vec_contains`、cycle/topological）。

## 7. Per-feature quantification

实现（Track A）仅当出现量化的 workaround reduction，例如：

```text
full-record reconstruction:  28 sites → 4 sites
manual fold/query patterns:  14 patterns → 2 patterns
```

“tests green” alone 不足。

## 8. Implementation tracks

### Track A — language-side capability（language governance）

```text
semantic specification → AST/AIR → checker → codegen →
canonical source projection/import → diagnostics → compiler regression →
workload cleanup（量化 reduction）
```

### Track B — agent-side exposure（agent governance）

任何新 AEP endpoint / construction kind / semantic construction primitive
（如 `update_fields`、`construct_query`）重新触发 `RESEARCH-GOVERNANCE.md`
§1（新 held-out failure packet、≥3-task gate）。

**语言支持 ≠ Agent 工具。**

## 9. Watchlist（no implementation now）

```text
payload enums / ADT + pattern binding
  等 01A/01B 中 ≥2-3 workload 自然出现 ADT_PRESSURE

generics
  等 GENERIC_PRESSURE（同一语义实现复制到 N 个具体类型）

resource / ownership / concurrency / async
  等 socket/DB pool/file pipeline/lock/streaming workload 出现资源 bug
```

## 10. Future benchmarks（分级，不现在做）

```text
LANGUAGE-EVIDENCE-02   mini SQL engine + sqllogictest（L2-L3；parser/AST/
                       filter/sort/aggregate/join → 强 filter/map/find/sort、
                       payload enum、generics pressure）
之后                     WebAssembly interpreter + official spec tests
                       （L3-L4；bitwise/mutable memory/numeric exact/
                       resource/state → 过早）
```

## 11. Prohibited inputs

- CONFIRMATORY-01 outcomes 不得用于 justify 任何语言 feature。
- 单 run agent failure 不得驱动语言 feature。
- S3 / Workflow / Build 不得重复用于“证明”旧结论（仅保留为历史信号参考）。

## 12. Packet deliverable

`research/language-evidence-01/01A/` 与 `01B/` 各含：

```text
workload description
friction/pressure log（taxonomy-tagged）
clustering summary
L1-1 / L1-2 re-validation result
per-feature GO / NO-GO with quantified workaround reduction
```

01A 额外含：JSV-L1..L5 官方 tests PASS 矩阵 + 各功能组 friction 注记。

## 13. Appendix A — JSV-L4 harness boundary（pre-registered，L4 authoring 前冻结）

JSV-L4（$defs / $ref / $id / $anchor / $dynamicRef / $dynamicAnchor）开始前，
以下 harness 边界对 loader 与 validator 的职责分界**固定**：

```text
允许 loader 提供：
  schema-agnostic resource registry
    URI / $id / $anchor key  ->  raw generic Json document（原文树）

允许 loader 做：
  JSON 序列化、树搬运、registry 登记（T1–T5 同 L1/L2）

禁止 loader 做：
  $ref / $dynamicRef 解析
  anchor / $id scope 解析
  把被引用 schema 预先替换进 validator 输入
  任何"引用已解析"形态的结构规范化

必须留在 Alva 内实现：
  reference resolution（JSON Pointer / URI 片段）
  scope / $id 上下文传播
  $anchor / $dynamicAnchor 查找
  $dynamicRef 动态作用域
  cycle / 递归引用处理
  context propagation（递归 validate 携带 scope/registry）
```

资源 registry 对 Alva 的暴露形态：

```text
registry：map URI-string -> generic Json（与 schema/data 相同的
          baseline Json representation，transport A 规则不变）
```

Loader 端不得因 L4 引入任何"schema 语义预处理"。该边界在 L4
manifest/denominator 冻结时一并记录；违反即 harness invalid。

### A.1 — Transitive resource closure rule（L4 inclusion 预注册）

L4 denominator 不只看测试根 schema 的关键词，而是要求：

```text
L4 inclusion requires:
  root schema
  + all transitively reachable referenced resources
  （$ref / $dynamicRef 经 registry 可达的全部文档）
必须全部落在该 L4 substage 允许的 semantic capability set 内；
除非额外关键词被该 test 显式定义为 non-asserting / ignored。
```

否则会出现 "root 只有 $ref，remote 里却有 unevaluatedProperties" 导致
实际偷测 L5 的 contamination。closure 遍历由 manifest builder 在
pre-registration 阶段完成（纯关键词分类，不是 transport）；validator 侧的
resolution 仍全部在 Alva 实现。

### A.2 — L4 substages（执行顺序，不是 protocol 改动）

```text
L4a  Static reference semantics
     $defs · $ref · $id · $anchor · JSON Pointer fragments ·
     relative URI · external resources · recursive/static references

L4b  Dynamic reference semantics
     $dynamicAnchor · $dynamicRef · dynamic scope · recursive extension
```

先 freeze L4a denominator → implement → freeze report；再 L4b 同样流程。
若 L4b 出问题，不污染普通 $ref 的判断。

### A.3 — L4 metric additions（pre-registered）

```text
1. Reference-resolution burden
   ref resolution helpers/call sites · registry lookup sites ·
   JSON Pointer traversal loops · anchor lookup loops · URI/base helpers
2. Context propagation width
   validate parameter count · context fields carried ·
   call sites forwarding full context · call sites changing one field
3. Context full-record reconstruction
   进入带 $id 的 subschema 时若需重建整份 Context -> FULL_RECORD_RECONSTRUCTION
4. Scope-transition count
   $id base changes · anchor registrations/lookups · resource boundary
   transitions · (L4b) dynamic scope pushes/pops
5. Recursive reference depth / cycle handling
   max static ref chain depth · max runtime recursion depth · self-ref ·
   cross-resource recursion · cycle guard mechanism
6. URI/string workaround pressure
   manual split · prefix handling · fragment handling · percent decode ·
   JSON Pointer ~0/~1 decode · relative URI resolution
7. ADT normalized burden（继续）+ ADT_DOMAIN_COUNT
   L4 中 Json 之外新出现的 sum-type 语义域（ReferenceTarget /
   ResolutionResult / 等）每多一个 tag+parallel-fields record，
   payload enum evidence 就多一个独立 domain。
```

### A.4 — L4 classification discipline

```text
reference/scope semantics 可表达，但 URI/string helper surface 不足
  -> LIBRARY_GAP
type system 无法安全表达所需 recursive/contextual state
  -> LANGUAGE_GAP
compiler 拒绝语言规格已支持的东西
  -> COMPILER_BUG
remote fixture / registry 错误
  -> HARNESS_ERROR
validator 逻辑实现错误
  -> FAIL_SEMANTICS
```

不得为了保持全绿修改 language/compiler。

### A.5 — Semantic-dependency closure rule（L4b/L5 预注册）

keyword closure + referenced-resource closure 仍不等于 semantic-dependency
closure。补一条 inclusion 规则：

```text
A case may enter the primary denominator only when its expected outcome
does not depend on an unimplemented semantic subsystem outside the
current stage, even if all syntactic keywords pass the inclusion filter.
```

例如 `custom $schema -> custom metaschema -> $vocabulary changes keyword
activation` 属于 semantic prerequisite（L4a vocabulary__g00 已按此处理：
FAIL_SEMANTICS / out-of-scope，denominator 不动）。

### A.6 — L4b metrics（pre-registered）

```text
1. Dynamic-scope representation
   scope type / fields / push sites / pop-unwind mechanism /
   max observed scope depth / resource frames traversed
2. Context-width delta
   Ctx fields 4 -> ? · validate params 3 -> ? · context update sites 7 -> ?
3. Dynamic resolution paths
   STATIC_ONLY / DYNAMIC_SAME_TARGET / DYNAMIC_OVERRIDE 分计数
4. Scope search burden
   dynamic-anchor lookup definitions/call sites · scope-chain scans ·
   manual reverse/index traversal · anchor-name comparisons
5. ADT_DOMAIN_COUNT（继续）—— L4b 若仍无第二个 tagged-union domain，
   明确记录 "L4b again does not independently replicate payload-enum pressure"
6. URI/string incremental burden
   L4a helper set + L4b-only incremental helpers（不重新累计）
```

### A.7 — L4b primary / secondary

```text
L4b PRIMARY     tests/draft2020-12/dynamicRef.json（core，21 groups）
                + transitive resources（closure 规则）
L4b SECONDARY   tests/draft2020-12/optional/dynamicRef.json（stress）
```

主 denominator 以 core 为准；optional 单独记录为 secondary stress，不改
benchmark class。

## 16. Appendix D — JSV-L5（pre-registered）

### D.1 — L5a / L5b split（都属于正式 L5）

```text
L5a  annotation/state core
     unevaluatedProperties · unevaluatedItems · dependentSchemas
     + L1–L4 applicators / refs / dynamicRefs（transitive）

L5b  pattern integration
     patternProperties + unevaluatedProperties interaction + all L5a

L5 FINAL = L5a ∪ L5b（不 double-count）
```

### D.2 — New outcome：BLOCKED_LIBRARY（pre-registered，L1–L4 报告不改）

```text
PASS · FAIL_SEMANTICS · BLOCKED_LANGUAGE · BLOCKED_LIBRARY（NEW）·
BLOCKED_COMPILER_BUG · HARNESS_ERROR
```

patternProperties 依赖 ECMA-262 regex dialect；若 baseline 无 regex 能力，
主结果记为 BLOCKED_LIBRARY（真结果，不让 loader 代做）。可另做 secondary
FFI rescue 证明 blocker 是 stdlib surface，但 secondary PASS 不覆盖 primary
BLOCKED_LIBRARY。

### D.3 — L5 semantic obligations（不预写 ValidationResult 表示）

```text
must know:      validation outcome
must propagate: successfully evaluated object-property locations
                successfully evaluated array-item locations
must:           merge successful adjacent/in-place applicator results
                discard failed-evaluation annotations
                apply unevaluated* only after prerequisite applicators
                propagate state through $ref/$dynamicRef
```

表示由 baseline 自己逼出（record + vec + map + Result 或 tag+parallel），
分别记录为 evidence。

### D.4 — L5 metrics（8 组）

```text
1 validation-return delta      validate 返回类型变化；新增字段/record/helper
2 annotation carrier burden    evaluated-state 用什么表示；几个类型/字段
3 merge burden                 union/merge/update sites；manual fold 数
4 record-update burden         拆成 context / evaluation-state /
                               annotation-merge / full-reconstruction 四类
5 success-gating burden        失败 branch annotation 丢弃所需条件/helper
6 short-circuit delta          L2/L3 early-exit 被 annotation correctness
                               禁用的 sites；额外 evaluation 数
7 cross-ref propagation        $ref/$dynamicRef 穿越后 annotation state
                               是否需额外 context/state 传递
8 vocabulary growth            helper/let/fold/max-depth 相对 L4b 增长，
                               是否非线性
```

### D.5 — Generics watch（L5 可能首次出现真证据）

若出现仅因元素类型不同而重复的同一算法（如
`union(Vec<String>,Vec<String>)` 与 `union(Vec<i64>,Vec<i64>)`），记录：
`generic_algorithm_shape / concrete type A / type B / duplicated nodes`。
L5 出现 ≠ generics GO；等 01B 跨领域复现。

## 17. Appendix E — 01B counting discipline + GO rules（pre-registered）

### E.1 — TRANSPORT_ADT vs DOMAIN_ADT

01B 输入/输出均为 JSON；generic Json transport 的 tag+parallel-fields burden
**不算** cross-domain payload-enum replication（与 01A 是同一个 Json
representation）。只有 workload 自己的领域模型出现 sum-type workaround 才算：

```text
TRANSPORT_ADT   generic Json representation  -> 不计 replication
DOMAIN_ADT      ResolverResult / Effect / Stage / ... -> 才计 payload-enum
                replication
```

### E.2 — Record update GO rule

```text
01A 已有 strong pressure
+ >= 2 / 3 个 01B workload 出现相同形状
  （保留 record 大部分字段，只改变少量字段）
+ 每个命中 workload >= 3 natural update sites
+ 机械估算/原型显示显著减少 reconstruction
-> GO 候选；1 个 -> HOLD / INCONCLUSIVE；0 个 -> NO-GO
```

### E.3 — Payload enum GO rule

```text
>= 2 / 3 个 01B workload 产生独立 DOMAIN_ADT
  （tag + variant-specific payload + irrelevant fields / invalid states /
  manual discrimination 可量化）
-> GENERALIZED CANDIDATE；只出现在 Json -> NO-GO / remain local
```

### E.4 — Generics GO rule

```text
01A union_str/union_i64
+ >= 2 个独立 01B workload 出现 same algorithm duplicated solely because
  element/value type differs
-> STRONG CANDIDATE（不是 GO）
```

### E.5 — 01B execution discipline

```text
Resolver 11/11 -> Policy 12/12 -> Event 11/11 -> 三份 evidence freeze ->
统一 cross-domain clustering -> final candidate decision
中间不因单个 workload 结果改 language、改其他 spec、提前设计 feature
```

## 14. Appendix B — JSV 各级 manifest inclusion rule（L1/L2 冻结记录）

```text
L1：schema 全部键（含嵌套、含 property 名）⊆ L1 ∪ {$schema}。
     → 250 tests / 59 groups（frozen，250/250 PASS）
L2：schema 位置键（顶层 + 标准 subschema 容器；property 名不算键）
    ⊆ L1 ∪ L2 ∪ {$schema}；裸 boolean schema 排除（L1 core）。
    → 434 tests / 105 groups（frozen，434/434 PASS）
L3–L5：在各自 authoring 前按同一"先冻结 denominator、后写 validator"纪律
    独立预注册；L4 同时记录 Appendix A 边界。
```

## 15. 01B authoring 纪律（frozen）

01B 三个 workload（resolver / policy / event）的 **spec + acceptance cases**
在 01A JSV-L2 完成后 AUTHORING_FROZEN（见 `01B/01B-AUTHORING-FREEZE.json`）。

```text
- spec 与 acceptance 与 Alva 实现无关（输入 -> 预期输出，机器可判）
- 01B authoring 期间不做任何实现、不跑任何 workload
- 01A JSV-L3..L5 结果不得反向修改已冻结的 01B spec
- acceptance cases 是确定性 JSON 文件；实现时作为外部基准
```
