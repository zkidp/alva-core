# t01：新增 record 字段并迁移调用

给 `Meta` record 增加一个 `etag` 字段（类型 `(prim string)`）。

要求：
1. `Meta` 类型定义中必须有 `etag` 字段；
2. 项目中**每一处**构造 `Meta` 的地方（`(record Meta ...)`）都必须显式提供
   `etag` 值；
3. 现有函数 `make_meta`、`bump_size`、`size_of` 的行为保持不变；
4. `alva project check alva.toml` 必须通过；
5. 项目自带测试必须仍然通过（`alva build demo.alva --test`）。

提示：修改后用 `alva check demo.alva` 或 `alva project check alva.toml`
验证语法与类型；用 `alva build demo.alva --test` 运行测试。
