# 产品门面：可复现的交接前后对照

## Goal
为第一次进入仓库的用户展示 SpecMesh 如何发现同 HEAD 的材料缺失，并提供可复现示例。

## Requirements
- 只改 README、示例与本轮计划；保留规范、运行时、许可证、技术说明和既有边界。
- 用隔离、合成 Git 工作区实际运行独立机器接口；不执行真实模型或使用历史私有数据。
- 独立分支和 PR，main 保持不变。

## Plan
- [x] 读取项目范围和现有 handoff 接口。
- [x] 构造同 HEAD 但缺文件的合成例，前后调用真实 CLI。
- [x] 在首页增加价值说明与入口，记录实测输出。
- [x] 验证实际 CLI、Map 与基线/候选全仓回归。

## Success
临时仓库空 clone 的基线 HEAD 相同、批准文件缺失，原交接验证 exit 3；补回原字节后 exit 0。实际结果保留在公开示例，不声称功能已完成或获外部验收。

## Status
ready for PR review; existing baseline Map failure is explicitly retained
