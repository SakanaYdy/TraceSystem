# TraceSystem RAG 功能实施步骤

## 1. 目标与范围

### 1.1 目标
- 将前端主页改为 AI 对话页面。
- 左侧列表展示“已完成检测的项目”（来源：`/api/history` 中 `status=completed` 的记录），不再展示聊天记录。
- 对话时按当前选中项目执行 RAG 检索，检索范围至少覆盖：
  - 项目源代码（`uploads/<record_id>/`）
  - 分析输出（`output/` 中意图、功能、风险、追踪相关文件）

### 1.2 本阶段边界
- 本阶段实现 MVP：可检索、可引用、可回答。
- 不强制接入外部向量数据库与大型模型；先采用可演进的本地检索策略（关键词 + 评分）。
- 多轮对话先由前端保留历史并传给后端，后端先使用最近 N 轮进行上下文增强。

## 2. 总体方案

### 2.1 模块新增
- 新增目录：`rag/`
- 新增文件：
  - `rag/__init__.py`
  - `rag/service.py`：RAG 编排入口（构建语料、检索、生成答复）
  - `rag/retriever.py`：文档切片、关键词检索与打分

### 2.2 后端接口新增
- `GET /api/rag/projects`
  - 返回可用于对话的“已完成分析项目”列表。
- `POST /api/rag/chat`
  - 输入：`record_id`, `message`, `history`, `top_k`
  - 输出：`answer`, `contexts`, `record_id`

### 2.3 前端改造
- `home` 页面改为 AI 对话主页面，布局：
  - 左栏：项目列表（已检测项目）
  - 右栏：对话窗口 + 输入框
- 在对话请求中传入选中的 `record_id`，让后端基于该项目做检索。
- 显示可追溯证据（上下文来源和片段）。

## 3. RAG 检索设计（MVP）

### 3.1 数据源
- 项目源码：遍历 `uploads/<record_id>/` 下文本文件，按扩展名白名单纳入（如 `.java/.kt/.xml/.py/.md/.txt/.json/.yaml/.yml/.js/.ts/.html/.css`）。
- 分析结果：从 `output/` 读取以下优先文件（存在则纳入）：
  - `feature_catalog.json`
  - `feature_catalog.md`
  - `feature_chains_bundle.md`
  - `intent_report.md`
  - `intent_query_report.md`
  - `trace_report.md`
  - `risk_report.md`
  - `user_scenarios.md`

### 3.2 切片策略
- 每个文档按固定窗口切片（如 900 字符），重叠 150 字符。
- 每片保留元信息：`source_type`、`path`、`chunk_id`。

### 3.3 检索与排序
- 查询词解析：对中英文进行简单 token 拆分。
- 分数构成：
  - 词项命中分（命中次数）
  - 文件类型加权（意图/功能链文件可略微加权）
  - 片段长度惩罚（过短片段降权）
- 返回 Top-K 片段作为上下文。

### 3.4 回答生成（MVP）
- 先不依赖外部模型，采用模板化回答：
  - 对问题给出简要结论。
  - 列出关键证据片段（可追溯到文件路径）。
  - 若证据不足，明确提示并给出建议查询词。
- 后续可升级：接入向量检索、重排序器、LLM 生成。

## 4. 详细实施步骤

### 步骤 A：后端 RAG 模块落地
- 创建 `rag/` 目录及实现文件。
- 实现文档加载、切片、检索、回答生成。
- 验收：本地可通过函数调用得到 `contexts` 和 `answer`。

### 步骤 B：后端 API 接入
- 在 `server/main.py` 中注册 `GET /api/rag/projects` 与 `POST /api/rag/chat`。
- 输入参数校验：`record_id` 存在且对应目录存在。
- 验收：接口可返回项目列表与对话响应。

### 步骤 C：前端主页改造
- `frontend/index.html` 将 `home` 改为 AI 对话页结构。
- `frontend/styles.css` 增加聊天与项目列表样式。
- 验收：主页可见左项目列表与右对话面板。

### 步骤 D：前后端联调
- `frontend/main.js`：
  - 加载项目列表（调用 `/api/rag/projects`）
  - 发送聊天请求（调用 `/api/rag/chat`）
  - 展示回答与证据来源
- 验收：选择项目后可进行项目感知对话。

### 步骤 E：回归验证
- 保证原有风险、追踪、图谱、优化文档页面不受影响。
- 对空项目、无命中、后端异常等场景提供提示。

## 5. 后续优化路线
- 增加项目级索引缓存（避免每次对话重复切片）。
- 引入向量化检索（Embedding + ANN）。
- 增加 reranker 与答案置信度。
- 做到多项目隔离输出（`output/<record_id>/`），避免并发覆盖。
