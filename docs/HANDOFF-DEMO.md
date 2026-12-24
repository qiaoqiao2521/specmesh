# 一分钟复现：Git 提交号相同，交接仍可能缺约束

这个演示使用全新临时 Git 仓库、合成 Markdown 和文本文件，不读取任何客户材料、历史会话或账号数据。不需要模型、服务或联网。

## 场景

Agent A 已根据评审结果确定批处理上限为 `max_batch=20`，并写下唯一下一步：从 `approved-limit.txt` 读取上限后实现导出逻辑。文件在当前任务目录但尚未提交。

Agent B 从 A 的已提交版本重新 clone。即使两人 HEAD 完全相同（普通 Git 交接的典型表面成功信号），新 checkout 并没有这份未跟踪的需求文件。演示不调用真实 Agent，不推测实际模型会如何实现。

## 运行原生 CLI

在当前 SpecMesh **源码检出**根目录运行（Python 3.11+、Git、支持的 POSIX 环境）：

```sh
bash docs/examples/handoff_demo.sh
```

[演示脚本](examples/handoff_demo.sh) 仅自动化初始化两份临时 Git checkout、创建最小项目记忆、调用真实 `python3 -B -m specmesh_port` 命令并断言退出码与返回字段；不向当前项目写入材料、不修改安装目录，也不会提交或推送本仓。临时目录在退出后回收。

三个环节：

1. 发送端以 `operation: check` 执行只读结构检查。检查 pass 只表示所检查的结构成立。再用 `--handoff json --scope-path plans/ship/approved-limit.txt` 生成绑定当前 HEAD、任务路径与额外文件的交接包。
2. 接收端只克隆已提交内容；用 `--task-path plans/ship --scope-path plans/ship/approved-limit.txt --verify-handoff <handoff.json>` 验证原交接包，不能信任其中自己声明的路径授权。接收端的可信调用者提供这两个范围参数。
3. 明确补齐合成文件的原始字节（演示脚本模拟这次授权的材料转移，**不是 SpecMesh 自动改文件**），使用同一交接包复核。

命令的请求格式、范围限制和原始 JSON 合同见 [独立机器接口](CODEKIT-INTEGRATION.md)。

## 实际输出

以下为演示脚本在源码基线 `da09ca1192968530410a2b91e3f5827d4c5567d7` 上的新建隔离仓库运行输出。脚本对 CLI JSON 字段进行了摘要显示，非手工伪造的终端或截图。

```text
Source structural check: pass
Handoff: ready | next: Implement the limit recorded in approved-limit.txt.
Scoped material: plans/ship/approved-limit.txt [untracked]
Outside scope: unknown

BEFORE | Git HEAD matches: True | approved limit missing: True
Verify: blocked | executable: False | exit: 3
Issue codes: live_handoff_not_ready, missing_handoff_source, dirty_file_missing, live_material_mismatch

AFTER | exact file restored: max_batch=20
Verify: ready | executable: True | exit: 0
Verified handoff material, not implemented behavior or external acceptance.
```

| 核验点 | 单独 clone | 补齐材料并再次独立核验 |
| --- | --- | --- |
| Git HEAD | 相同 | 相同 |
| 未提交的批准上限 | 不存在 | `max_batch=20` |
| 交接可消费性 | `blocked` / exit 3 | `ready` / exit 0 |

## 不等于什么

- 这是以任务目录及显式选中文件为边界的复现。`outside scope: unknown`，绝不是整仓干净或覆盖全部约束。
- 只读检查、材料一致性与代码行为验收是三种不同证据。这里没有实现导出程序、运行真实工作负载或调用新 Agent；不能把 `ready` 作为完工或外部授权。
- 此示例来自当前源码可选 machine port，并不新发或改写 v1.3.0 已发布 ZIP，也不改变规范 v1.1.0。
- 真实项目可按风险使用 Markdown-only 路径；也可独立使用 [Architecture Explorer](ARCHITECTURE-EXPLORER.md) 定位当前代码与检查证据。运行服务和模型由调用者负责。

返回 [SpecMesh 首页](../README.md)。
