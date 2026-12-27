# SpecMesh

让长期项目和下一个 AI 会话都能从少量入口恢复“为什么这样设计、哪些方案已否决、当前做到哪”，并附一套可离线打开的只读架构图谱与机器接口。

Python 3.11+ · Markdown 优先 · 只读工具 · 无后台服务 · MIT License

![SpecMesh Architecture Explorer 原生代码与项目记忆图谱](docs/images/01-architecture-explorer.webp)

## 为什么需要 SpecMesh

代码能说明实现，却说不清项目为什么存在、哪些方向已经否决、当前最该做什么。一个项目跨过几次 AI 会话后，这些信息往往只留在某段聊天记录里；换一个模型、换一个窗口，接手者只能重新猜测，或者反复翻找旧对话。

常见的替代做法是引入一套外部平台、向量数据库、索引服务或 Agent 框架来“管理上下文”，但维护成本高，也容易把工具链和宿主绑死。SpecMesh 选择相反的方向：用一组固定的 Markdown 项目记忆文件保存经过审查的意图、约束、架构与决定，再用只读脚本从真实代码派生可丢弃的图谱和静态页面。没有后台服务，没有强制数据库，也不接管你的 AI 工具或执行流程。

## 核心产品功能与文件体系

### 1. 最小项目记忆文件体系与渐进加载

SpecMesh 把代码里恢复不了、但会影响未来判断的信息放进少量固定文件：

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

- `README.md`：面向真人读者的产品门面，说明项目是什么、怎么用、适合谁。
- `PROJECT.md`：回答“我们到底在做什么”，保存目标、用户意图、非目标、成功标准、约束、当前状态与最高优先级。
- `AGENTS.md`：项目启动入口，只写先读什么、记忆在哪里、何时更新什么，以及项目特有的规则；`CLAUDE.md` 默认仅引用它。
- `docs/ARCHITECTURE.md`：回答“系统现在怎样工作”，保存总览、仓库地图、入口、组件、数据流、不变量与脆弱区域。
- `docs/DECISIONS.md`：回答“为什么是现在这个方案”，只记录重要决定、原因、被否决方案与重新考虑的条件。
- `plans/<task>/`：只有复杂任务才需要，`task_plan.md` 写目标与计划，`findings.md` 记录有价值的新事实，`progress.md` 只保留当前、已完成、剩余、问题与下一步。

阅读顺序按需展开：从 `AGENTS.md` 进入，读 `PROJECT.md` 了解全貌；根据当前任务选读架构、决定或计划；最后只探索相关代码。上层文件负责索引，下层文件负责细节，不必一次加载整仓。没有复杂任务时，`plans/` 可以为空，`templates/` 里的模板也可按项目需要删减。

### 2. Architecture Explorer 离线交互架构浏览器

`scripts/build_architecture.py` 直接消费既有 Map v0 的代码与记忆图谱，生成单文件内嵌数据的离线页面，默认输出到 `dist/architecture/index.html`，双击即可打开，不依赖后台服务或前端构建链。

- **原生代码与记忆图谱**：默认视图展示 200+ 原生节点及关系，节点保留 `code://`、`mem://`、`spec://` 身份与权威来源，已有职责区域优先分组，其余按目录布局。以本仓库当前页面为例，可见 200+ 原生节点、200 余条关系与 3 个职责区域。
- **直接浏览与定位**：页面提供「代码图谱」「演化对比」「业务模块」「模块清单」「变更影响」视图；可展开分组、点击节点查看完整身份、直接关系、权威来源与源码链接，也可在本页节点内搜索并切换完整关系与预算选集。
- **模块聚焦**：`--focus "关键词"` 复用 Map 的聚焦选择，为函数、方法、文件名或任务词留出节点与关系预算；`--budget` 可调整选区大小。文字视图与页面共用同一选择函数，指定聚焦后会重新构建对应页面。
- **提交间演化**：`--base-ref HEAD^` 以只读 Git 对象读取基线提交，在临时目录用同一 Map 引擎解析后比较节点、关系、来源内容、职责区域与项目文档变化；不切换工作区、不运行旧代码、不拉取缺失对象。缺失历史或无法比较时页面会直接说明原因。
- **源码绑定检查**：`--run-checks` 执行可选的 `architecture/architecture.json` 中经维护者审阅的检查命令，并把结果绑定到当前 Git 修订、未提交内容与构建定义；检查只运行一次，可复用 `status.json` 或通过 `--results` 读取旧记录。`--check` 只校验模型与当前绑定，不写文件也不执行检查。
- **可选业务模型**：`architecture/architecture.json` 可补充项目标题、业务模块、职责关系与检查命令；没有它时直接从真实 Git 与源码构建原生图谱。生成页面与 JSON 都可重建，不会回写项目记忆。

### 3. `scripts/map_v0.py` 共享地址协议与预算聚焦

Map v0 是文字检索和页面展示共用的确定性图谱工具，提供 `build`、`check`、`areas`、`global`、`focus` 五个子命令：

- **统一地址协议**：`code://<path>#<symbol>` 定位仓库文件或公开符号，`mem://<permalink>` 定位经审查的项目记忆，`spec://<permalink>` 定位需求或验收边界，`area:<kebab-id>` 标识稳定的职责区域。源码与 Git 派生的事实标记为 `derived`，人工断言的关系保留 `asserted`，两者不混写。
- **职责区域门禁**：`.specmesh/repo-areas.v0.yaml` 声明职责锚点；锚点失效、存在多个候选或等待重新绑定时，关联的记忆关系会停止注入并在 `areas` 输出中说明原因，构建不会擅自改写记忆或区域文件。
- **预算与缓存**：`.specmesh/context.md` 配置全局与聚焦 Token 预算（默认 1200 / 800），使用确定性分词器作为硬上限。`global` 与 `focus "查询词"` 输出预算内的节点、区域与关系；`build` 生成可丢弃的 `.specmesh/cache/repo-map.json`，`check` 检查缓存是否与当前来源一致。

### 4. `python3 -B -m specmesh_port` 只读项目状态与交接接口

`specmesh_port` 是独立的 Python 3.11+ POSIX 机器接口，以只读子进程方式向工具或下一个 Agent 提供项目状态和受范围约束的交接材料：

- **能力发现**：`--capabilities` 返回能力描述与只读标记，`--version` 返回版本；无需启动宿主、数据库或后台服务。
- **项目状态读取**：`--project-state json|text` 从 `PROJECT.md`、`docs/` 与选定的 `plans/<task>/` 提取项目与任务身份、目标、约束、完成标准、阻塞项、下一步、当前 HEAD 与声明来源；每条陈述保留相对路径、行号、内容摘要与断言来源，`observed` 状态表示这些输入已被读取并复核。
- **受范围约束的交接**：`--handoff json|text` 生成包含基线 HEAD、范围指纹、脏工作区覆盖（已暂存、未暂存、未跟踪）、证据绑定与唯一集成下一步的交接材料；`--verify-handoff` 在消费前核对内容、基线和范围。接收方必须提供可信 `--allowed-root`，并用 `--task-path` 显式选择任务、用 `--scope-path` 追加范围文件。
- **无强制运行环境**：只使用 Markdown 的项目不需要安装 Python 或任何产品；只有需要机器接口时才使用这一个独立可执行入口，它不依赖外部平台、历史数据库或 Agent 运行时。

## 快速开始

1. 复制最小项目记忆模板到目标仓库（以下命令在 SpecMesh 源码根目录执行）：

```bash
mkdir -p /absolute/project/docs
cp templates/PROJECT.md templates/AGENTS.md templates/CLAUDE.md /absolute/project/
cp templates/ARCHITECTURE.md templates/DECISIONS.md /absolute/project/docs/
```

先按实际情况填写 `PROJECT.md` 的目标、非目标、约束与当前优先级，再补 `ARCHITECTURE.md` 和只记录重要取舍的 `DECISIONS.md`。`AGENTS.md` 保持简短，只写阅读顺序与项目特有规则。

2. 生成并校验离线 Architecture Explorer：

```bash
python3 -B scripts/build_architecture.py --root . --check
python3 -B scripts/build_architecture.py --root . --run-checks --base-ref HEAD^
# 打开 dist/architecture/index.html
```

默认生成到 `dist/architecture/`。需要聚焦模块或更小选区时：

```bash
python3 -B scripts/build_architecture.py --root . --focus "prepare_task recall_cases" \
  --budget 1000 --output dist/architecture/focus-map
```

3. 使用 Map CLI 与独立机器接口：

```bash
python3 -B scripts/map_v0.py --root . build
python3 -B scripts/map_v0.py --root . focus "任务检索"
python3 -B -m specmesh_port --capabilities
HEAD_SHA=$(git rev-parse HEAD)
printf '{"contract_version":"specmesh.port.v1-draft","operation":"check","repo_root":"/absolute/project","expected_head":"%s","task_path":null,"mode":"read_only"}\n' "$HEAD_SHA" \
  | python3 -B -m specmesh_port --allowed-root /absolute/project --project-state text
```

## 适用范围、项目状态与开源许可

SpecMesh 专注于项目记忆规范、只读代码图谱与受范围约束的交接接口，不接管工具链，也不会自动执行会话、修改项目记忆或注入 Hook。没有复杂任务时不需要创建计划目录；没有架构展示需求时可以直接使用模板与规范；不需要机器接口时，纯 Markdown 文件可独立工作。

当前规范为 SpecMesh v1.1，附带可选的 Architecture Explorer 源码工具与独立机器接口。它不新增数据库、后台服务或强制全量索引，Map 缓存与静态页面都可丢弃重建。机器接口适用于 Python 3.11/3.12 的 POSIX 环境；Markdown 规范本身不依赖 Python 或其他产品运行。项目采用 [MIT License](LICENSE)。

## 深入文档与开发验证

- 规范正文与更新规则：[SPEC.md](SPEC.md)
- 系统架构与实现边界：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- 关键设计决定：[docs/DECISIONS.md](docs/DECISIONS.md)
- Architecture Explorer 用法与模型格式：[docs/ARCHITECTURE-EXPLORER.md](docs/ARCHITECTURE-EXPLORER.md)
- 独立机器接口与请求示例：[docs/CODEKIT-INTEGRATION.md](docs/CODEKIT-INTEGRATION.md)
- 工程方法与适配说明：[docs/ENGINEERING-PRACTICES.md](docs/ENGINEERING-PRACTICES.md)
- 按需取证规则：[docs/RETRIEVAL-CONTRACT.md](docs/RETRIEVAL-CONTRACT.md)
- 可选外部知识接入：[docs/OPTIONAL-KNOWLEDGE.md](docs/OPTIONAL-KNOWLEDGE.md)

运行测试：

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

修改 Map 输入或职责区域后，可先运行 `python3 -B scripts/map_v0.py --root . check` 确认缓存来源一致，再重新生成 Architecture Explorer。
