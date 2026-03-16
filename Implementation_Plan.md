# Android 遗留系统 Agent 实现规划 (Implementation Plan)

本文档详细描述构建 Android 遗留系统 Agent 的实施步骤，基于 `技术路线.md`，目标是对 `d:\nju\源代码解析\SourceCode\test\smartplanner` 进行分析与测试。

## 0. 总体方向（用户需求驱动）

核心目标从“枚举入口点/方法”调整为“站在用户视角理解系统能做什么，并以用户需求为起点贯穿链路分析”：

1. **先识别用户可完成的操作/需求**：例如“登录 / 注册 / 买票 / 查询订单 / 设置提醒”等，形成可追溯的需求清单（带 UI 证据与代码锚点）。
2. **再对每个需求生成调用链/请求链**：从 UI 触发点出发，贯穿 UI → 业务 → 数据/网络 → 回写，输出可视化与证据表。
3. **最后沿需求链做工程决策**：变更影响、风险传播、Bug 定位与修复建议，都必须能回落到“影响了哪个用户需求的哪一段链路”。

换句话说：**用户需求是分析主入口**，调用图/追踪/定位只是实现手段。

## 1. 项目初始化

*   **工作目录**: `d:\nju\源代码解析\TraceSystem`
*   **目标应用**: `d:\nju\源代码解析\SourceCode\test\smartplanner`
*   **技术栈**: Python 3.x (脚本), xml.etree (Manifest解析), regex/AST (简单静态分析)

## 2. 阶段零：用户需求发现 (V0 Feature Discovery)

### 2.1 目标
> 回答：“从用户角度看，这个 App 能做哪些事？”

输出一份**需求/操作清单**，每条需求都带可追溯证据（UI 文本/布局位置/入口组件/事件处理方法）。

### 2.2 证据来源（按优先级）
*   **UI 文本与布局**：`res/layout/*.xml` + `res/values/strings.xml`（按钮/菜单项/提示语/页面标题）。
*   **页面入口**：`AndroidManifest.xml`（Launcher Activity、exported 组件、intent-filter）。
*   **交互事件**：XML `android:onClick`、`setOnClickListener`、`onOptionsItemSelected`、`onActivityResult` 等。
*   **导航与路由**：`startActivity(Intent...)`、显式 Intent、（若存在）Navigation Graph。

### 2.3 需求抽取策略（可解释、可回溯）
*   **候选生成**：从“可点击控件/菜单项/表单提交”等 UI 操作出发生成候选需求（Action Candidate）。
*   **归并与命名**：把候选按 Screen（Activity/Fragment）归并；用 UI 文本（或 string 资源值）作为用户语言；必要时用 LLM 做“同义归并/命名规范化”，但必须保留原始证据。
*   **锚点绑定**：为每条需求绑定一个或多个代码锚点（优先 UI 事件处理方法，其次是命名匹配到的 service/usecase/repository 方法）。

### 2.4 V0 输出（规划）
*   `feature_catalog.json`：需求清单 IR（需求名、证据、锚点、置信度、关联页面）。
*   `feature_catalog.md`：面向用户的需求目录（可点击证据链接）。

## 3. 阶段一：V1 基础架构与结构解析 (MVP)

### 3.1 环境搭建
*   创建 `main.py`: 程序的入口点。
*   创建 `analyzer/`: 存放分析逻辑的包。
*   创建 `models/`: 存放数据模型 (Module, Component, Risk)。

### 3.2 Android 项目结构解析
*   **Gradle 解析**:
    *   识别 `settings.gradle` 或 `settings.gradle.kts` 获取模块列表。
    *   解析 `build.gradle` / `.kts` 获取依赖关系（MVP阶段可用简单的文本匹配）。
*   **Manifest 解析**:
    *   解析 `src/main/AndroidManifest.xml`。
    *   提取 Components (Activity, Service, Receiver, Provider)。
    *   提取 Permissions。

### 3.3 基础静态分析 (Static Analysis)
*   **文件扫描**: 遍历 `src/main/java` 和 `src/main/kotlin`。
*   **类/方法识别**:
    *   识别 Activity/Fragment 子类。
    *   识别 Lifecycle 方法 (`onCreate`, `onStart`, etc.)。
*   **简单的引用分析**:
    *   搜索 Intent 跳转 (e.g., `startActivity`, `Intent(...)`)。

### 3.4 风险建模 (Risk Modeling)
*   **规则 1**: `God Class` (代码行数过多的类)。
*   **规则 2**: `Manifest Risk` (权限过多或 Exported 组件)。
*   **规则 3**: `Lifecycle Risk` (在生命周期方法中做耗时操作 - 简单关键词匹配)。

### 3.5 报告生成
*   生成 JSON 格式的中间表示 (IR)。
*   生成 Markdown 格式的人类可读报告。

## 4. 执行流程

1.  **运行**: `python main.py --target "d:\nju\源代码解析\SourceCode\test\smartplanner" --output "d:\nju\源代码解析\TraceSystem\output"`
2.  **输出**:
    *   `project_structure.json`: 项目结构 IR（含调用图）。
    *   `risk_report.md`: 风险评估报告。
    *   （规划）`feature_catalog.*`: 用户需求发现结果（V0）。

## 5. 阶段二：V2 代码追踪与影响分析 (Trace & Impact)

### 5.1 扩展数据模型
*   **MethodNode**: 表示一个方法（Class + Method Name + Signature）。
*   **CallGraph**: 存储方法间的调用关系 (Adjacency List)。
*   **TracePath**: 表示一条从起点到终点的执行路径。

### 5.2 简易调用图构建 (Lightweight Call Graph)
*   **Method Indexing**: 扫描所有源码，建立 `method_name -> List[MethodNode]` 的索引。
*   **Call Extraction**: 
    *   解析方法体，提取所有函数调用 `foo()`。
    *   使用启发式的 Name Resolution 链接 Caller 和 Callee（限定符、参数个数、同类/同包优先）。
    *   优先使用 `tree-sitter` 做 Java/Kotlin 语法树解析，并在解析失败时回退到 Regex 方案。
    *   方法 ID 会带签名哈希后缀以区分重载（例如 `pkg.Class.foo#<hash>`），并在输入仅提供 `pkg.Class.foo` 时做自动匹配。
    *   调用图构建会记录质量指标（解析成功率/失败率、回退率、内部/外部调用数、歧义次数与歧义率、解析策略分布）并在 `risk_report.md` 展示。

### 5.3 路径追踪 (Path Tracing)
*   **Forward Trace**: 给定起点（如 UI Event），查找下游调用。
*   **Backward Trace**: 给定终点（如 Database Write），查找上游触发点。
*   **Shortest Path**: 寻找两点间的最短调用链。

### 5.4 影响分析 (Impact Analysis)
*   **Change Impact**: 给定一个修改的方法，递归查找所有调用它的上游方法（受影响者）。
*   **Risk Propagation**: 如果修改的方法是高风险的，所有调用链上的方法风险增加。

### 5.5 V2 输出更新
*   `trace_report.md`: 包含特定关键路径的可视化（文本形式）。
*   `impact_graph.json`: 完整的调用图数据。

## 6. 阶段三：V3 Bug 定位 (Root Cause Localization)

### 6.1 目标
> 回答：“Bug 最可能是从哪里开始的？”

### 6.2 核心能力
*   **异常路径建模**: 输入崩溃点（Exception Method），反向追踪调用链。
*   **需求对齐**: 将崩溃点/堆栈帧映射回“影响到的用户需求”，并指出其位于需求链的哪一段（UI/业务/数据/回写）。
*   **候选排序**: 
    *   **Distance**: 离崩溃点越近，可能性越大（短期）。
    *   **Risk Score**: 风险分高的方法（如高耦合、生命周期复杂）更可疑。
*   **报告生成**: 输出 Top-N 嫌疑方法列表。

### 6.3 实现步骤
*   扩展 `Tracer` 支持 `trace_impact` 的变体 `trace_cause`。
*   创建 `BugLocalizer`:
    *   Input: `crash_method_name`
    *   Logic: Reverse Trace -> Collect Nodes -> Calculate Score -> Rank.

## 7. 阶段四：V4 意图链追踪 (Intent Chain Tracing)

### 7.1 目标
> 回答：“用户/产品意图是如何映射成代码行为的？”

### 7.2 核心能力
*   **LLM 集成**: 使用 DashScope (Qwen) API。
*   **需求驱动链路生成**:
    *   输入从 V0 得到的“用户需求 + 代码锚点”。
    *   对每个需求：从 UI 触发点向下追踪到业务/数据/网络/回写节点，得到多条候选链路。
*   **链路解释（LLM）**:
    *   LLM 只负责自然语言解释与结构化总结，不参与路径搜索。
    *   Prompt 输入必须包含链路节点层级/标签与证据位置，输出作为“解释层”附加。
*   **需求→链路对齐**:
    *   每条链路要能回答“用户做了什么操作 → 代码做了什么事情 → 结果体现在哪儿”。

### 7.3 实现步骤
*   创建 `LLMClient`: 封装 DashScope API 调用。
*   创建（或升级）`IntentAnalyzer` 为 `FeatureChainAnalyzer`（规划命名）:
    *   Input: `feature`（用户需求对象：名称 + anchors + UI evidence）
    *   Logic: Anchor Trace -> Path Ranking -> Layering -> LLM Explain -> Evidence Table.

### 7.4 V4 输出（规划）
*   `feature_chains/<feature_id>.md`：单需求链路报告（含分层链路表、证据、LLM 解读）。
*   `visualization/feature_chains/<feature_id>.md`：单需求 Mermaid 可视化（节点索引 + 可点击位置）。
*   `feature_to_bug.md`：（可选）当输入 StackTrace 时，列出受影响需求与命中链路片段。

## 8. 执行流程更新 (V3/V4)
1.  **Bug定位**: `python main.py ... --bug_report "com.package.Method.crashHere"`
2.  **需求链分析（规划）**:
    *   先生成需求目录：`python main.py ... --discover_features`
    *   再对指定需求出链：`python main.py ... --feature "用户登录"`

---

## 9. 改进迭代流程（面向专业使用者）

本节用于后续持续迭代：先产出“改进规划”，再按步骤逐项落地，每一步都有可验收产出，保证分析结果具备工程可用性与可追溯性。

### 9.1 迭代原则
*   **证据优先**：任何“结论”必须可回溯到代码位置（文件/行号/签名/片段）。
*   **用户入口**：分析必须以用户需求为入口（如“用户登录”），而不是仅枚举入口点/方法清单。
*   **噪音可控**：调用链必须可读、可分层（UI → 业务 → 数据 → 回写），避免系统调用淹没关键信息。
*   **可复现**：每次运行都能生成同结构的输出，便于对比与回归。

### 9.2 P0 优先级（直接决定能否用于改代码）

#### P0-0 用户需求发现（需求目录）
*   **目标**：自动产出“用户能做什么”的需求目录，并为每条需求绑定 UI/代码证据与锚点。
*   **实现路径**：
    *   扫描 `res/layout`、`res/menu`、`strings.xml`，提取 UI 操作候选。
    *   关联到页面（Activity/Fragment）与事件处理方法（XML onClick / listener）。
    *   输出 `feature_catalog.json/.md`，每条需求包含可点击证据链接。
*   **验收**：
    *   需求目录可直接用于选择一个需求并生成链路。

#### P0-1 方法证据三件套（定位能力）
*   **目标**：为每个调用链节点、Bug 候选点补齐：
    *   `file_path`
    *   `start_line/end_line`
    *   `signature`（方法签名或定义行）
*   **实现路径**：
    *   在 `CallGraphBuilder` 索引阶段提取签名与结束行（启发式：以下一个方法起始行作为本方法结束行）。
    *   在 V3 Bug 候选列表中附带位置与签名字段，并在报告中展示。
*   **验收**：
    *   `trace_report.md` 的 Bug Top-N 表格包含 `Location` 与 `Signature`。

#### P0-2 目标式意图链（以业务需求驱动）
*   **目标**：支持 `--feature "用户登录"`（或兼容 `--intent_query`），输出“需求 → UI触发 → 业务服务 → 数据/网络 → 结果回写”的链路与解释。
*   **实现路径**：
    *   需求到锚点：优先使用 V0 已绑定的锚点；缺失时再做关键词检索兜底。
    *   对锚点做双向追踪：上游追 UI 触发点，下游追数据层/状态回写点。
    *   对链路按层分段，并交给 LLM 做结构化解释。
*   **验收**：
    *   对任一需求，能输出可追溯链路（节点位置/签名）与解释，并可用于后续 Bug 定位对齐到“需求链上的节点”。

### 9.3 P1 优先级（显著提升准确率与解释力）
*   **调用图升级**：引入 AST/语法树级解析（替换纯 Regex），增强解析准确率（重载/多态/跨类调用）。
*   **证据融合**：接入 StackTrace（输入或文件）与 Git 历史（修改频率、blame）作为 V3 排序证据。

### 9.4 P2 优先级（工程化体验）
*   **LLM 缓存**：同一 Trace 输入复用结果，降低成本并加速迭代。
*   **输出对比**：支持多次运行结果 diff（例如同一 intent_query 的链路变化对比）。
