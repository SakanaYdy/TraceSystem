# Android Legacy System Agent - 系统设计与使用文档

本文档详细描述了 TraceSystem 的架构设计、核心功能、使用方法及二次开发指南，旨在为后续迭代提供完整的技术参考。

## 1. 项目简介

**TraceSystem** 是一个面向 Android 遗留系统的智能化分析 Agent。它能够解析 Android 项目结构，构建函数调用图，进行静态风险评估，并结合 LLM（大语言模型）实现自动化的 Bug 定位与业务意图分析。

### 核心能力
*   **V1 结构解析与风险建模**: 自动识别 Module、Component，评估代码复杂度与耦合度。
*   **V2 代码追踪 (Tracing)**: 构建静态调用图 (Call Graph)，支持正向 (Execution) 与反向 (Impact) 追踪。
*   **V3 智能 Bug 定位**: 基于堆栈信息的反向追踪与启发式排序，快速缩小故障范围。
*   **V4 意图链分析**: 提取代码执行路径，利用 LLM 深度解读业务场景与技术实现。

---

## 2. 系统架构

系统采用分层模块化设计，数据流向如下：

```mermaid
graph TD
    A[Source Code] --> B(Project Parser)
    B --> C{Data Models}
    C --> D(Static Analyzer)
    C --> E(Call Graph Builder)
    E --> F[Call Graph]
    F --> G(Tracer)
    G --> H(Bug Localizer)
    G --> I(Intent Analyzer)
    I --> J[LLM Client]
    J --> K[DashScope API]
    
    H --> L[Trace Report]
    I --> M[Intent Report]
```

### 模块说明

| 模块 | 对应文件/类 | 功能描述 |
| :--- | :--- | :--- |
| **Parser** | `analyzer/project_parser.py` | 解析 AndroidManifest.xml, Gradle 文件，识别四大组件。 |
| **Static Analyzer** | `analyzer/static_analyzer.py` | 基于 Regex 的代码扫描，计算代码行数、复杂度。 |
| **Risk Model** | `analyzer/risk_model.py` | 综合组件数、复杂度、修改频率计算风险分值。 |
| **Call Graph** | `analyzer/call_graph_builder.py` | 构建方法级调用图 (Adjacency List)，支持跨文件调用识别。 |
| **Tracer** | `analyzer/tracer.py` | 核心追踪引擎，提供 `trace_execution` (正向) 和 `trace_impact` (反向) 能力。 |
| **Bug Localizer** | `analyzer/bug_localizer.py` | (V3) 结合 Tracer 和启发式算法（距离、组件边界）定位 Bug 根因。 |
| **Intent Analyzer** | `analyzer/intent_analyzer.py` | (V4) 提取 Trace Path，构造 Prompt 调用 LLM 进行语义分析。 |
| **LLM Client** | `analyzer/llm_client.py` | 封装 DashScope (通义千问) API，负责 Prompt 管理与结果解析。 |

---

## 3. 快速开始 (Quick Start)

### 环境依赖
*   Python 3.8+
*   DashScope API Key (用于 V4 功能)

### 安装
确保项目根目录下有 `requirements.txt` (如有)，或直接安装依赖：
```bash
pip install dashscope
```
设置环境变量：
```powershell
$env:DASHSCOPE_API_KEY = "your_api_key_here"
```

### 使用命令

#### 1. 基础分析 (V1 & V2)
解析项目结构、风险建模并生成基础 Trace 报告：
```bash
python main.py --target "path/to/android/project" --output "path/to/output"
```

#### 2. 指定方法追踪 (Impact Analysis)
分析某个方法被谁调用（影响范围）：
```bash
python main.py --target ... --output ... --trace "com.example.package.Class.method"
```

#### 3. Bug 定位 (V3)
输入崩溃堆栈中的关键方法，定位嫌疑代码：
```bash
python main.py --target ... --output ... --bug_report "com.example.package.CrashClass.crashMethod"
```

#### 4. 意图分析 (V4)
自动识别入口点并生成业务意图报告：
```bash
python main.py --target ... --output ... --intent
```

---

## 4. 输出文件说明

所有输出文件均位于 `--output` 指定的目录中：

1.  **`project_structure.json`**:
    *   包含完整的项目结构数据（Modules, Components, Files）。
    *   包含调用图数据（Nodes, Edges）。
    
2.  **`risk_report.md`**:
    *   **Global Risks**: 全局风险项。
    *   **Module Risk Assessment**: 各模块的风险评分与详细指标。
    
3.  **`trace_report.md`**:
    *   **Bug Localization (V3)**: 嫌疑方法排名列表。
    *   **Execution Traces (V2)**: 详细的方法调用链（正向/反向）。
    
4.  **`intent_report.md`** (V4 专属):
    *   **场景名称**: 业务功能概括。
    *   **执行流程**: 逐步业务逻辑还原。
    *   **深度洞察**: 设计模式、性能瓶颈、安全风险分析。

---

## 5. 二次开发指南

### 如何添加新的分析规则？
修改 `analyzer/static_analyzer.py` 中的 `_analyze_file` 方法，添加新的 Regex 匹配规则。

### 如何优化调用图构建？
目前 `CallGraphBuilder` 优先使用 `tree-sitter` 对 Java/Kotlin 做语法树解析来构建调用图，并在解析失败时回退到 Regex 方案。
*   调用解析会综合使用：限定符（`obj.foo()` / `Class.foo()`）、参数个数（重载消歧）、同类/同包优先等启发式规则。
*   `risk_report.md` 会输出调用图构建的质量指标（AST 解析成功率/失败率、回退率、内部/外部调用数、歧义次数与歧义率、解析策略分布等）。

### 如何更换 LLM 模型？
修改 `analyzer/llm_client.py`:
*   更新 `self.model` 字段（如切换到 `qwen-max`）。
*   更新 `generate_explanation` 中的 Prompt 模板以适配新模型的能力。

### 目录结构参考
```
TraceSystem/
├── analyzer/           # 核心分析逻辑
│   ├── bug_localizer.py
│   ├── call_graph_builder.py
│   ├── intent_analyzer.py
│   ├── llm_client.py
│   ├── project_parser.py
│   ├── risk_model.py
│   ├── static_analyzer.py
│   └── tracer.py
├── models/             # 数据模型 (Dataclasses)
│   └── data_models.py
├── output/             # 分析结果输出
├── main.py             # 程序入口
├── System_Design_and_Usage.md # 本文档
└── Implementation_Plan.md     # 开发计划记录
```
