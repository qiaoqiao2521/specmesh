# Progress

## Current

计划已建立，状态为 **planning only**。本轮只读检查了 SpecMesh、AgentTraceMesh、ControlMesh 的远端源码与相关 Cursor 插件；没有修改任何业务代码、规范正文、机器接口或已发行运行时。

## Done

- 固定本轮只读基线与三个 Mesh 的职责边界。
- 确认 TraceMesh 已有 Skill marker、问题压缩、重复失败候选和人工案例保护能力。
- 确认 Skill marker 尚未进入 problem compression 的案例证据白名单，规则使用事件与失败案例之间存在关联断点。
- 确认 SpecMesh 可复用 Map/Area、DocumentSnapshot、check/project_state 与 review-only propose_update。
- 明确证据等级、规则版本身份、重复候选门槛、人工晋级和负向验收方向。
- 建立后续分阶段实施与停止条件。

## Not done

- 未修改 AgentTraceMesh。
- 未修改 SpecMesh 的 SPEC、模板、机器接口或运行时代码。
- 未修改 ControlMesh/T3。
- 未安装或运行 Cursor 插件。
- 未读取私人会话、私人历史数据库或用户本机规则文件。
- 未执行真实用户历史分析、真实模型调用或宿主 Hook 验收。
- 未推断任何 Skill 已经导致某次失败。

## Next

先审查本计划中的证据合同、候选门槛和跨仓职责。获得下一步实施授权后，优先完成 Phase 1 的合成证据链：Skill 事件 → 明确配对的工具失败 → 用户纠正 → 规则版本绑定。未通过正负向测试前，不开始自动聚合或 SpecMesh 写回工具。

## Acceptance boundary

本计划文件的创建不代表 Phase 1–4 已开始，也不授权自动修改任何规则文件。未来交付必须分别报告源码提交、单测、跨仓测试、CI、用户机器安装和真实工作流效果。
