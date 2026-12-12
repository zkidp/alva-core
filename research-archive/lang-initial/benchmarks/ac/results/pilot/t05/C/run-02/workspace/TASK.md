# t05：durable PUT 增加提交步骤

对象提交协议现在缺少「元数据目录 fsync」这一步。在 `put_object` 的 body
（`(block ...)`）中新增一个提交步骤：

    (call step (string "fsync_meta_dir"))

要求：
1. `put_object` 的 body 中必须出现该步骤（`(string "fsync_meta_dir")`）；
2. 该步骤应位于 `rename_blob` 之后（顺序合理即可，verifier 不强制位置）；
3. `alva project check alva.toml` 必须通过；
4. `put_object` 的返回值语义保持不变：必须仍以 `":committed"` 结尾
   （项目自带测试会验证这一点）；
5. 项目自带测试必须仍然通过（`alva build demo.alva --test`）。

提示：这是对已有函数 body 的增量修改，不要改动 `step` 函数本身。注意
block 的最后一个表达式就是函数返回值——新增步骤后要确保返回表达式仍在最后。
