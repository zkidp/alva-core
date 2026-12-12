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

当前 `alva agent` 共提供 **20 个工具**（与实现一致；`inspect_scope` 尚未实现，
属于后续高层工具扩展计划）。

### 只读（5）

- `inspect_project` —— 项目 revision 与模块列表；
- `inspect_module name=<模块名>` —— 模块视图（类型/函数清单）；
- `inspect_function name=<模块名.函数名>` —— 函数视图；
- `inspect_entity name=<entity id>` —— 实体视图；
- `list_candidates ...` —— typed hole 候选。

### 写入（12）

- `create_literal type=<string|i64|...> value=<值>` —— 返回 `revision`；
- `create_reference name=<符号名>` —— 引用已有符号（如函数参数），返回 `revision`；
- `create_call name=<被调函数名> args=<rev> [args=<rev> ...]` —— 调用节点；
- `create_binding name=<名> type_name=<类型> value=<rev>` —— 绑定；
- `create_block steps=<rev> [steps=<rev> ...]` —— block；
- `append_step function=<模块名.函数名> step=<rev>` —— **追加**到函数 body
  block 末尾；
- `replace_expression parent=<rev> child=<rev> position=<...>` —— 替换表达式；
- `add_function module=<模块名> name=<名> returns=<类型> [params=...]` —— 新函数；
- `change_field entity=<entity id> field=<字段> value=<值>` —— 修改字段；
- `rename_entity name=<entity id> new_name=<名>` —— 重命名实体；
- `check_transaction` —— 结构性校验（图 + 环）；
- `preview_semantic_diff` —— 相对 base 的语义 diff。

### 事务（3）

- `begin_transaction project=<alva.toml 绝对路径>` —— 开启事务；
- `commit_transaction` —— 写入权威 AIR store；
- `abort_transaction` —— 放弃事务。

## 重要语义

1. **block 的最后一个表达式就是函数返回值**。`append_step` 总是追加到 block
   末尾，会把原来的返回表达式挤到前面——追加新步骤后，必须再追加/恢复返回
   表达式，否则函数返回值会变成新步骤的结果。
2. `check_transaction` 目前只做结构性校验（图结构 + 环）；类型/effect 错误由
   `alva project check`（只读）与 hidden verifier 的 `build --test` 报告。
3. 每次写操作返回的 `revision` 是后续操作的参数；不要猜测 revision。
4. 参数引用：要引用函数参数（如 `key`），用 `create_reference name=key` 拿到
   引用节点的 revision，再传给 create_call。
