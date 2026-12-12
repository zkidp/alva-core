# H1 合并与 Linux 预演验收

**H1 完成。** 合并版本 `885b4b0bce9182e2ab8fdb895c0da617cd1b6c12` 在正式 Linux 执行器上通过 180/180 格零模型预演，S1–S4 各 45 格。Windows 和 Linux 各通过 51 项 runner 单测。合并版本已推送至 `codex/research-latest-20261129`。

两处分叉冲突涉及工具服务和调度器。保留远端登记方法使用的服务接口与调度入口，将本地实现改用独立模块名。最终预演从登记抽取中取 15 个任务，以合并后的登记工具接口执行 `revision`、`prepare_change`、`publish_change`，三臂共用隔离检查、构建、行为验收、守卫和发布管线。验收核对了 180 个唯一槽位、测试回执绑定、发布后重读，以及同任务同规模的三臂发布修订与验证判定一致性。H3 的新提示词绑定另按交接任务单复验。

`WP2-DELIVERY-SEAL.json`、`TASK-DRAW.json`、`QUALIFICATION-V2.json`、`corpus/SCALES-MANIFEST-V2.json` 和 `WP5-METHOD.md` 的合并版本与远端基准 `97f47c55b` 的 Git blob 逐字节相同。执行器部署的四档源码清单也逐文件核对通过。

首轮在已有较多进程的执行账号下触发了构建线程上限。改用独立低权限账号串行执行，补齐服务启动所需的公共 Core 语言文档后，从 S1 开始重放完整矩阵。早期工程日志单独保留，最终分母仅含完成的串行矩阵。

- Core 源码 `d975eb9fa194031cdfa147876517f84d81c4d47c`
- Linux 离线重建二进制 SHA-256 `c0af9057233c76adfbe5eafd54aae78c6478f6af4486ae68ea6598c642e38915`
- 180 格原始回执 SHA-256 `b06647912fe3e93a95b0031da58237315f504c29ef23d3a413b04d44612b9819`
- 执行器汇总 SHA-256 `645dc59fb047cb98c413274aca7ebda7920ca2cd20294c501371296e8a40ded7`

原始回执已按哈希备份到本地受控目录。公开计数和身份记录见 [H1 服务汇总](runner/H1-SERVICE-SUMMARY.json)。实验模型调用为零。H3 和 H5 可按任务盲交接要求开始。
