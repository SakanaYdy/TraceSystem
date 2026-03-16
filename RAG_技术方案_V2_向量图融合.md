# TraceSystem RAG V2 技术方案（Chroma + Neo4j）

## 1. 目标

- 在现有 RAG 基础上补齐真正的信息查询能力。
- 对每个已检测项目建立可复用的持久化索引：
  - 向量索引：Chroma（语义检索）
  - 关系索引：Neo4j（结构关系检索）
- 对话阶段采用“向量检索 + 图查询 + 关键词检索”融合，提升召回与可解释性。

## 2. 当前问题

- 当前实现主要是关键词切片检索，缺少语义相似能力。
- 项目数据未做独立持久化索引，每次对话重复构建代价高。
- 缺少图关系查询能力，难以按项目结构做复盘分析。

## 3. 总体架构

- 新增模块：
  - `rag/embedding.py`：轻量 embedding（MVP）
  - `rag/chroma_store.py`：Chroma 持久化向量存储
  - `rag/neo4j_store.py`：Neo4j 图存储与关系查询
- 增强模块：
  - `rag/service.py`：索引管理、混合检索、日志增强
- 新增 API：
  - `POST /api/rag/index/{record_id}`：手动触发项目索引构建
  - `GET /api/rag/index/status/{record_id}`：查看项目索引状态
  - `POST /api/rag/search`：独立信息查询（不走对话）

## 4. 数据建模

### 4.1 Chroma

- 每个项目一个 collection：`project_<record_id>`
- 向量条目字段：
  - `id`: `<record_id>:<chunk_id>`
  - `embedding`: 轻量向量（MVP，后续可替换外部 embedding 模型）
  - `document`: chunk 文本
  - `metadata`:
    - `record_id`
    - `chunk_id`
    - `path`
    - `source_type`

### 4.2 Neo4j

- 节点：
  - `Project {id}`
  - `Document {id, path, source_type, record_id}`
  - `Chunk {id, text, record_id}`
- 关系：
  - `(Project)-[:HAS_DOC]->(Document)`
  - `(Document)-[:HAS_CHUNK]->(Chunk)`

## 5. 检索流程（混合）

1. 进入对话/查询时先执行 `ensure_project_index(record_id)`。
2. 向量检索：Chroma query top_k，返回语义候选。
3. 图查询：Neo4j 按 query token 做 contains 查询，返回结构候选。
4. 关键词检索：保留当前逻辑作为兜底。
5. 融合排序：按策略加权并去重，输出上下文。

## 6. 索引构建策略

- 触发方式：
  - 自动触发：`chat/search` 时发现项目未索引或索引过期
  - 手动触发：调用 `POST /api/rag/index/{record_id}`
- 过期判断：
  - 对文档路径 + 内容长度计算 digest
  - 与 `rag/index_meta/<record_id>.json` 对比
- 更新方式：
  - Chroma：按项目重建（MVP）
  - Neo4j：按 `record_id` 清理后重建

## 7. 日志与复盘

- 保留已有 `rag/logs/` 对话日志。
- 增强日志字段：
  - `index_status`（是否重建）
  - `retrieval_breakdown`（vector/graph/keyword 各命中数）

## 8. 配置与依赖

- `requirements.txt` 增加：
  - `chromadb`
  - `neo4j`
- 环境变量（Neo4j）：
  - `NEO4J_URI`（默认 `bolt://localhost:7687`）
  - `NEO4J_USER`（默认 `neo4j`）
  - `NEO4J_PASSWORD`（默认空）
- 回退策略：
  - Chroma/Neo4j 不可用时自动降级到关键词检索，不阻断功能。

## 9. 实施步骤与验收

### 步骤 A：文档与依赖准备
- 写 V2 文档；更新 requirements。
- 验收：依赖声明完整。

### 步骤 B：向量模块落地
- 实现 embedding 与 Chroma 存储。
- 验收：可对指定项目写入并查询向量结果。

### 步骤 C：图模块落地
- 实现 Neo4j 写入与查询。
- 验收：可写入项目图并返回查询片段。

### 步骤 D：RAG 服务融合
- `service.py` 增加索引状态、混合检索、接口返回增强。
- 验收：chat/search 返回融合检索上下文与元信息。

### 步骤 E：API 接入与回归
- 接口加入 server；验证原有页面不受影响。
- 验收：新增接口可用，旧接口兼容。

## 10. 后续优化

- 将当前轻量 embedding 替换为高质量模型（BGE/Qwen embedding）。
- Neo4j 增加全文索引和方法级关系（调用、数据流）边。
- 引入重排模型（reranker）提升最终相关性。
