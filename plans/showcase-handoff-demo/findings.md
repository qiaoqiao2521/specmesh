# Findings

- 2026-12-25：main 基线 `da09ca1192968530410a2b91e3f5827d4c5567d7`。现有 README 已含 Explorer、Map v0、独立运行时与 MIT；无需重写任何运行逻辑。
- 独立 machine port 已有 `check`、`--handoff`、`--verify-handoff`；规范的 init 是工作方式，不另造 CLI 命令。
- 实际隔离示例使用一次本地 Git clone；同一 HEAD 丢失 untracked 材料，校验返回 `dirty_file_missing`、exit 3；明确补齐原字节后返回 ready、exit 0。
- 示例材料和提交作者均为合成值。该测试没有运行 Agent 或业务逻辑，结构通过不构成外部验收。
- 第一版 Python 示例增加了 Map 派生符号，导致额外聚焦失败；改成 shell 中的隔离 Python heredoc，避免把展示示例变成运行时索引符号。新 README 链接指向源码仓库，保留独立打包目录的相对链接完整性。
- clean 基线与候选同样跑 155 项 unittest：153 通过、1 skip、1 fail。失败均为 `RealTaskFocusTests.test_five_real_tasks_locate_context_implementation_and_tests` 的 `change global and focus token budgets`；未返回 `code://.specmesh/context.md`。该问题与此次 README 变更无关，不在本轮越界修 Map。
