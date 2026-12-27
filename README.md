# SpecMesh

长期维护的项目一旦跨过几次 AI 会话，很容易丢掉“当初为什么这样做”“现在做到哪一步”。SpecMesh 用一组最小的项目文件加只读工具，让人和 Agent 都能从少量入口逐层恢复项目语境，同时保留各自的工作方式。

[规范](#规范与开发) · [最小结构](#最小结构) · [快速开始](#快速开始) · [边界](#它不做什么)

Python 3.11+ · 只读工具 · 无额外服务 · MIT License

## 为什么需要它

代码能说明实现，却说不清项目为什么存在、哪些方向已经否决、当前最该做什么。SpecMesh 把这些代码里恢复不了、但会影响未来判断的信息放在少量固定文件里：

- `PROJECT.md`：目标、用户意图、非目标、约束、当前状态与优先级；
- `AGENTS.md`：入口和阅读顺序，告诉接手的 Agent 先看什么、何时更新什么；
- `docs/ARCHITECTURE.md`：系统当前如何工作；
- `docs/DECISIONS.md`：为什么选择现在的方案，以及什么条件下重新考虑；
- `plans/<task>/`：只有复杂任务才需要的当前目标、发现和进度。

上层文件负责索引，下层文件负责细节。下一个接手者从 `AGENTS.md` 进入，按任务读取 `PROJECT.md`、架构或决策，最后只看相关代码，不必一次加载整仓。

## 最小结构

```text
repo/
├── README.md
├── PROJECT.md
├── AGENTS.md
├── CLAUDE.md
├── docs/
│   ├── ARCHITECTURE.md
│   └── DECISIONS.md
└── plans/
    └── <task>/
        ├── task_plan.md
        ├── findings.md
        └── progress.md
```

没有复杂任务时，`plans/` 可以为空。

## 快速开始

1. 从 `templates/` 复制最小文件到你的项目（以下命令在 SpecMesh 源码目录执行）：

```bash
mkdir -p /path/to/your-project/docs
cp templates/PROJECT.md templates/AGENTS.md templates/CLAUDE.md /path/to/your-project/
cp templates/ARCHITECTURE.md templates/DECISIONS.md /path/to/your-project/docs/
```

2. 按实际情况填写：先在 `PROJECT.md` 写清目标、非目标、约束和当前优先级，再补 `ARCHITECTURE.md` 与只记录重要取舍的 `DECISIONS.md`。`AGENTS.md` 保持简短，只写阅读顺序和项目特有规则；方向变化时再补充。

3. 在本仓库生成并检查源码地图与架构页面：

```bash
python3 -B scripts/build_architecture.py --root . --check
python3 -B scripts/build_architecture.py --root . --run-checks
# 打开 dist/architecture/index.html
```

不加 `--run-checks` 时只生成页面，检查保持未验证；`--focus "关键词"` 可聚焦到具体模块，`--base-ref HEAD^` 可对比修订变化。

## 它做什么

- **保存经过审查的项目记忆**：`PROJECT.md`、`docs/ARCHITECTURE.md` 和 `docs/DECISIONS.md` 只保留代码无法快速恢复、但会影响判断的事实与理由。
- **按需渐进读取**：`AGENTS.md` 给出入口，后续只读与当前任务相关的文档和代码；缺少过去证据时，才按需查询历史工具，不强制每轮检索。
- **区分来源与权威**：经审查的 Markdown 是项目事实；由代码派生的 Map 缓存可删除、可重建，不会自动改写或晋升为项目记忆。
- **只读地图与架构视图**：`scripts/map_v0.py` 提供 `build / check / areas / global / focus`；`scripts/build_architecture.py` 复用同一份图谱生成可离线打开的静态页，展示职责、源码定位、检查证据与修订变化。
- **可选的独立运行时**：`python3 -B -m specmesh_port --capabilities` 提供只读项目状态与受范围约束的交接接口，可绑定当前 HEAD、未提交改动与证据，供工具或下一个 Agent 使用，不依赖外部平台。

## 它不做什么

- 不是 Agent 框架、调度器、Skill 或 Harness，也不规定 Agent 如何实现任务；它只定义项目该保留哪些记忆、放在哪里。
- 不接管你的工具链，不自动执行会话、修改项目记忆或注入 Hook；`templates/` 只是脚手架，可以按项目需要删减。
- 不新增数据库、后台服务或强制索引。Map 缓存与静态页面都可丢弃、可重建；结构检查通过不等于任务被外部验收。
- 可选机器接口限定在 Python 3.11/3.12 的 POSIX 环境，文档本身不依赖 Python 或其他产品运行。

## 规范与开发

- [SpecMesh 规范](SPEC.md)：文件职责、渐进索引、更新规则与标准动作。
- [架构说明](https://github.com/qiaoqiao2521/specmesh/blob/main/docs/ARCHITECTURE.md)：本仓库的实现边界与组件关系。
- [Architecture Explorer](https://github.com/qiaoqiao2521/specmesh/blob/main/docs/ARCHITECTURE-EXPLORER.md)：静态架构页的生成、聚焦与修订对比。
- [独立机器接口](docs/CODEKIT-INTEGRATION.md)：项目状态、交接与校验命令。

运行测试：

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

[LICENSE](LICENSE) · MIT
