# t06：recovery 处理新的损坏情况

启动恢复流程现在漏掉了「孤儿 blob」这一类问题。在 `recover` 的 body
（`(block ...)`）中新增一步处理：

    (call handle (string "orphan-blob"))

要求：
1. `recover` 的 body 中必须出现 `(string "orphan-blob")`；
2. 现有 `corrupt-meta`、`missing-blob` 两步保持不变；
3. `alva project check alva.toml` 必须通过；
4. `recover` 的返回值语义保持不变：必须仍以 `":recovered"` 结尾
   （项目自带测试会验证这一点）；
5. 项目自带测试必须仍然通过（`alva build demo.alva --test`）。

提示：这是对已有函数 body 的增量修改，不要改动 `handle` 函数本身。注意
block 的最后一个表达式就是函数返回值——新增步骤后要确保返回表达式仍在最后。
