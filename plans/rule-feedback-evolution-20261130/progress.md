# Progress

## Current

Phase 0–3 的实现已分别推送至 AgentTraceMesh 与 SpecMesh 的 `main`。当前状态为 **source delivered / tests not yet executed / not accepted**。用户要求最后统一验收，因此本轮连续推进了候选生成与来源审查，没有在中间阶段停下来请求验收。

- AgentTraceMesh `main`: `8492494b4b43b89bbc122d3ce3272ea70caf0da1`。。
- SpecMesh `main`: `27461fe40b2d9390bcef78ca113e16a1c0eef103`；规范 v1.1.0，独立运行时 v1.3.0。；规范 v1.1.0，独立运行时 v1.3.0。
- ControlMesh/T3 未修改。

## Done

### Phase 1 — TraceMesh evidence linkage

- 问题压缩结果保留 Skill/output-style 标记、原始定位和安全白名单字段。
- Skill 标记只有在同一工具调用消息时才链接到 attempt；同一问题段出现的声明只保留为上下文关联。
- 两种关联都不证明因果或效果；未观察到 marker 不证明未使用。
- 扩展显式 Assistant 声明格式，可记录 repository、相对 path、完整 git revision、content SHA-256 和可选 blob SHA。它们仍标记为 `unverified_claim`，不冒充独立核验。
- 更新 problem-case Markdown、引用检查和文档；新增身份完整性、脱敏、分页、非因果关联测试。

### Phase 2 — Cross-session recurrence

- 新增只读 `python -m history_core cases feedback`，复用现有本地 problem-case 目录，不新建数据库或扫描 transcript。
- 仅对完整规则身份声明、非 partial 案例和明确摩擦证据进行聚合。
- 要求至少两个独立 session；不同 revision/content hash 不混组；采用确定性的混合英文 token / 中文 bigram Jaccard 完全链接聚类。
- 同一 session/request anchor 的重复录制副本（包括跨 provider 副本）合并；同一锚点出现冲突请求指纹时整体排除。
- 输出 `history.rule-feedback.v1`，候选状态固定 `needs_review`，根因 unknown、因果 not_established、回归 not_run、补丁权限 false。
- 如果案例目录有读取错误，候选携带 partial 标记，不能进入 SpecMesh 来源审查。

### Phase 3 — SpecMesh source-bound review

- 新增 `scripts/review_rule_feedback.py` 与 `specmesh.rule-feedback-review.v1` 输出。
- 核对 GitHub origin、完整历史 commit、历史文件 blob、历史 SHA-256、当前 HEAD、index 与工作区字节。
- 复用现有 Map v0 / Area Overlay，要求精确 spec→rule 文件的 asserted 关系和 current area。
- 使用 DocumentSnapshot 检查工作区文件；拒绝路径越界、生成目录、未跟踪文件、软链接、脏 index、过期内容、缺失/歧义 area 和 partial candidate。
- 可选调用既有 `SpecMeshService.propose_update()` 生成统一 diff，返回 `applied=false`；没有任何文件被写入。
- 新增合成 Git 仓库测试，覆盖成功预览、仓库错配、area 未绑定、历史 hash 过期、工作区脏文件和重复 session。

## Not done / acceptance boundary

- **所有新增测试尚未执行**。本会话无法取得可运行的本地仓库副本；远端 GitHub 当前也没有显示对应实现提交的 Actions/check-run 结果。不得将测试或 CI 描述为通过。
- 未读取私人 transcript、私人问题案例目录或用户本机 Skill 文件；没有发现或断言用户真实历史中的具体失败。
- 未实际产生真实用户的跨会话候选；当前候选能力只在有显式完整身份声明时才会触发。
- 未执行真实规则回归；未调用模型做语义归因。
- 未调用 `propose_update()` 生成真实项目补丁；没有修改任何规则文件、SPEC、模板、DECISIONS、runtime 或发行版本。
- ControlMesh/T3、DSH Companion Memory 和用户机器均未修改。

## Next

1. 在 AgentTraceMesh 上运行 `TZ=UTC python -m pytest -q tests`（Python 3.11 与 3.12），再运行原有 release smoke、frontend 和 memory-plugin 检查。
2. 在 SpecMesh 上运行完整 pytest，重点检查 `test_rule_feedback_review.py`、Map/Area、DocumentSnapshot 和 `SpecMeshService.propose_update()` 的兼容性。
3. 修复失败而不降低测试标准；确认实际 CI/check-run 后，再做合成跨仓端到端对拍。
4. 最终统一验收时分别报告源码、测试、CI、真实历史覆盖和规则写回状态。只有用户明确接受候选并授权目标文件写回，才进行最后的规则修订。

## Safety invariants

- 历史版本缺失时永远 unknown；绝不拿当前文件哈希补写历史。
- Agent 声明的规则身份必须经 SpecMesh 独立核验。
- 规则与失败共现不证明因果；重复候选不等于规则缺陷。
- TraceMesh 只生成候选；SpecMesh 只验证来源并生成 diff；本轮没有自动应用补丁。
