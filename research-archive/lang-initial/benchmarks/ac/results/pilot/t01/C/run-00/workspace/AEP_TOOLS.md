# AEP 工具参考（mode C）

模式 C 只能通过 AEP 工具修改程序，禁止创建/修改 `.alva` 文件。所有工具都
通过 gateway 调用，两种调用方式等价：

    python aep.py --port <port> <tool> key=value ...
    python ac_client.py call --port <port> --request '{"tool":"<tool>", ...}'

推荐使用 `aep.py`（key=value 形式，避免 shell 引号问题）。

## 常用流程

1. `begin_transaction project=<项目 alva.toml 绝对路径>` —— 必须最先调用；
2. 用 inspect 工具了解现状；
3. 用 create_* 创建节点，用 append_step / replace_expression 修改；
4. `check_transaction` —— commit 前必须调用；`ok:false` 时修复后重试；
5. `commit_transaction` —— 只有这一步写入权威 AIR store；
6. `abort_transaction` —— 放弃当前事务（不写入任何东西）。

## 工具清单

当前 `alva agent` 共提供 **31 个工具**（与实现一致）。

### 只读（7）

- `inspect_project` —— 项目 revision 与模块列表；
- `inspect_module name=<模块名>` —— 模块视图（类型/函数清单）；
- `inspect_function name=<模块名.函数名>` —— 函数视图；
- `inspect_entity name=<entity id>` —— 实体视图；
- `inspect_body function=<模块名.函数名>` —— 函数 body 的递归结构树
  （每个节点含 kind/name/value/完整 revision，便于定位 record/call/if 等
  节点后继续编辑）；
- `inspect_test module=<模块名> name=<测试名>` —— 测试节点 revision 与 body 树；
- `list_candidates ...` —— typed hole 候选。

### 写入（21）

- `create_literal type=<string|i64|...> value=<值>` —— 返回 `revision`；
- `create_reference name=<符号名>` —— 引用已有符号（如函数参数），返回 `revision`；
- `create_call name=<被调函数名> args=<rev> [args=<rev> ...]` —— 调用节点；
- `create_binding name=<名> type_name=<类型> value=<rev>` —— 绑定；
- `create_block steps=<rev> [steps=<rev> ...]` —— block；
- `create_if cond=<rev> then=<rev> else=<rev>` —— if 节点；
- `create_binary op=<==|+|-|...> left=<rev> right=<rev>` —— 二元运算节点；
- `append_step function=<模块名.函数名> step=<rev>` —— **追加**到函数 body
  block 末尾；
- `replace_expression parent=<rev> child=<rev> position=<...>` —— 替换表达式；
- `add_function module=<模块名> name=<名> returns=<类型> [params=...]` —— 新函数；
- `add_field type=<类型名> name=<字段名> type_name=<类型>` —— 给 record 类型
  增加字段（返回 type_field revision）；
- `add_record_field record=<record 节点 rev> name=<字段名> value=<值 rev>`
  —— 给 `(record Type ...)` 构造增加一个字段条目；
- `add_param function=<模块名.函数名> name=<名> type=<类型>` —— 增加函数参数
  （调用方需同步补参，见 add_call_arg）；
- `add_call_arg call=<call 节点 rev> arg=<rev>` —— 给调用点追加一个实参；
- `set_effect function=<模块名.函数名> effect=<pure|io>` —— 修改函数 effect
  声明（effectful 模块需同时 add_cap）；
- `add_cap module=<模块名> cap=<cap>` —— 给模块增加 capability 声明；
- `change_field entity=<entity id> field=<字段> value=<值>` —— 修改字段；
- `rename_entity name=<entity id> new_name=<名>` —— 重命名实体；
- `check_transaction` —— 结构校验 + **全量语义校验**（类型/effect/契约，
  含跨模块外部符号）；失败时 commit 会被拒绝；
- `preview_semantic_diff` —— 相对 base 的语义 diff。

### 事务（3）

- `begin_transaction project=<alva.toml 绝对路径>` —— 开启事务；
- `commit_transaction` —— 写入权威 AIR store；
- `abort_transaction` —— 放弃事务。

## 重要语义

1. **block 的最后一个表达式就是函数返回值**。`append_step` 总是追加到 block
   末尾，会把原来的返回表达式挤到前面——追加新步骤后，必须再追加/恢复返回
   表达式，否则函数返回值会变成新步骤的结果。
2. `check_transaction` 做结构校验 + 全量语义校验；类型/effect 错误会在
   commit 前被拒绝。只读反馈仍可用 `alva project check`，测试验证用
   `alva build --test`。
3. 每次写操作返回的 `revision` 是后续操作的参数；不要猜测 revision。
4. 参数引用：要引用函数参数（如 `key`），用 `create_reference name=key` 拿到
   引用节点的 revision，再传给 create_call。
5. `inspect_body` 返回的 revision 是完整哈希，可直接作为后续工具参数。
6. 修改 record 类型后（`add_field`），所有 `(record Type ...)` 构造点都必须
   用 `add_record_field` 补上新字段，否则 `check_transaction` 会报缺失字段。
7. 给函数加参数后（`add_param`），所有调用点必须用 `add_call_arg` 补实参；
   测试里的调用点用 `inspect_test` + `replace_expression(position=body)` 更新。
