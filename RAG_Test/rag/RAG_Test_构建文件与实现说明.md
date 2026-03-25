# RAG_Test 构建输入与产出文件说明

本文档只聚焦一件事: `RAG_Test/rag/service.py` 在构建 RAG 索引时，实际会读取哪些文件、这些文件是什么格式、关键字段长什么样。

## 1. RAG 构建的数据来源

`RagService._collect_documents()` 会收集两大类数据:
1. 源代码与资源文件（来自 `uploads/<record_id>/`）
2. 分析产出文件（来自 `output/`）

## 2. 源代码输入文件（uploads）

- 根目录模式: `TraceSystem/uploads/<record_id>/...`
- 读取方式: 递归遍历目录，按扩展名过滤
- 支持扩展名（`ALLOWED_SOURCE_EXT`）:

```txt
.java .kt .xml .py .md .txt .json .yaml .yml .js .ts .tsx .jsx .html .css .gradle .properties
```

- 入库时形成文档结构（逻辑结构，不是磁盘文件）:

```json
{
  "source_type": "source",
  "path": "uploads/<record_id>/.../SomeFile.java",
  "text": "<文件全文>"
}
```

## 3. 分析产出输入文件（output）

`RagService.ANALYSIS_FILES` 当前固定读取以下文件:

1. `output/feature_catalog.json`
2. `output/feature_catalog.md`
3. `output/feature_chains_bundle.md`
4. `output/intent_report.md`
5. `output/intent_query_report.md`
6. `output/trace_report.md`
7. `output/risk_report.md`
8. `output/user_scenarios.md`

其中 `.json` 会先做 JSON 解析再转为格式化文本后入库；`.md` 直接按文本入库。

## 4. 当前 output 目录中常见可用产物

当前项目 `TraceSystem/output/` 下可见文件包括:

```txt
call_graph_edges_v2.json
cfg_edges.json
cpg_edges.json
cpg_nodes.json
dfg_edges.json
feature_catalog.json
feature_catalog.md
feature_chains_bundle.md
intent_query_report.md
intent_report.md
ir_meta.json
knowledge_graph.json
node_index.json
normalized_ast.json
parse_report.json
project_structure.json
risk_report.json
risk_report.md
trace_report.md
unused_report.json
user_scenarios.md
```

说明: 不是全部都会被当前 `ANALYSIS_FILES` 读取，但这些文件都可以作为你后续扩展 RAG 的候选输入。

## 5. 关键产出文件格式示例

## 5.1 `output/feature_catalog.json`
- 作用: 功能点、锚点、UI 证据，属于 RAG 高价值语义输入
- 当前结构要点:

```json
{
  "app_entry": {"entries": [{"activity": ".user.LoginActivity", "type": "launcher_activity"}]},
  "feature_count": 10,
  "features": [
    {
      "id": "com.example.smartplanner.user.LoginActivity_btn_login",
      "name": "登录",
      "screen": "com.example.smartplanner.user.LoginActivity",
      "anchors": ["com.example.smartplanner.user.UserService.login#..."],
      "ui_evidence": {
        "layout_file": ".../activity_login.xml",
        "view_id": "btn_login",
        "text": "开始唤醒"
      }
    }
  ]
}
```

## 5.2 `output/call_graph_edges_v2.json`
- 作用: 调用边关系（caller -> callee）
- 当前结构要点:

```json
{
  "schema_version": "v2",
  "run_id": "0cfa...",
  "edges": [
    {
      "caller": "com.example.smartplanner.TaskAdapter$TaskViewHolder.bind#...",
      "callee": "com.example.smartplanner.UI.AiFragment.onStartTimerClick#...",
      "confidence": 0.5,
      "evidence": "heuristic"
    }
  ]
}
```

## 5.3 `output/knowledge_graph.json`
- 作用: 语法/结构节点集合，可用于图增强检索
- 当前结构要点:

```json
{
  "nodes": [
    {
      "id": "uuid",
      "kind": "method_declaration",
      "location": {
        "file": ".../TaskAdapter.java",
        "start_line": 24,
        "end_line": 24
      },
      "lang": "java"
    }
  ]
}
```

## 5.4 `output/ir_meta.json`
- 作用: IR 产物索引入口

```json
{
  "schema_version": "v2",
  "run_id": "0cfa...",
  "outputs": ["normalized_ast.json", "parse_report.json", "cpg_nodes.json", "cpg_edges.json"]
}
```

## 5.5 `output/parse_report.json`
- 作用: 解析成功率与语言统计

```json
{
  "schema_version": "v2",
  "run_id": "0cfa...",
  "languages": [
    {"language": "java", "file_count": 36, "success_count": 36, "fail_count": 0, "errors": []}
  ]
}
```

## 5.6 `output/node_index.json`
- 作用: 节点 ID 到文件位置索引，便于定位源码
- 当前结构要点:

```json
{
  "<node_id>": {
    "label": "method_declaration",
    "type": "method_declaration",
    "file": ".../ExampleInstrumentedTest.java",
    "line": 20
  }
}
```

## 6. RAG 构建后的本地产物（RAG_Test）

这些是你测试时会看到的新产物目录:

1. `TraceSystem/RAG_Test/rag/chroma_db/`
- 向量库持久化目录（Chroma）

2. `TraceSystem/RAG_Test/rag/index_meta/<record_id>.json`
- 索引状态元数据
- 典型字段: `record_id`, `updated_at`, `digest`, `doc_count`, `chunk_count`, `vector_result`, `graph_result`

3. `TraceSystem/RAG_Test/rag/logs/rag_chat_<record_id>_<yyyymmdd>.jsonl`
- 对话检索日志（JSON Lines）
- 每行含: 问题、history、contexts、retrieval_breakdown、index_status

## 7. 一句话总结

你要的“构建 RAG 的文件”本质上是: `uploads/<record_id>` 的源码文件 + `output/` 的分析产物文件；`RAG_Test/rag` 只是把这些输入分块、建索引，并输出到 `chroma_db/index_meta/logs`。

## 8. RAG_Test/rag 每个文件实现内容（函数级）

## 8.1 `RAG_Test/rag/__init__.py`
- `from .service import RagService`:
将 `RagService` 作为包级入口导出。
- `__all__ = ["RagService"]`:
限制 `from rag import *` 时暴露的符号，仅保留 `RagService`。

## 8.2 `RAG_Test/rag/service.py`
- `class RagService`:
RAG 主编排类，负责文档收集、分块、索引构建、多路检索融合、回答组装与日志。

- `__init__(base_dir)`:
初始化路径（`uploads/output/rag/logs/index_meta/chroma_db`）和组件（`KeywordRetriever`、`SimpleHashEmbedding`、`ChromaVectorStore`、`Neo4jGraphStore`）。

- `get_rag_projects(history)`:
从历史任务中过滤 `completed` 项并校验项目目录存在，返回可用于 RAG 对话的项目列表。

- `chat(record_id, message, history=None, top_k=6)`:
完整对话链路入口。校验项目、拼接查询、准备分块、增量建索引、检索上下文、生成回答、写入 JSONL 日志。

- `search(record_id, query, top_k=8, force_reindex=False)`:
仅做检索不做回答，返回 contexts 与检索统计信息，适合调试检索效果。

- `build_project_index(record_id, force=False, prepared=None)`:
按 `digest + chunk_count` 判断是否重建索引；需要重建时同时更新 Chroma 与 Neo4j，并落盘 `index_meta`。

- `get_index_status(record_id)`:
查询某项目是否已建立索引及其元数据。

- `_write_chat_log(record_id, message, history, result)`:
把本轮对话、精简 history、contexts、retrieval_breakdown、index_status 写入 `rag/logs/rag_chat_*.jsonl`。

- `_trim_history(history, max_items=10)`:
裁剪历史消息数量并只保留 `role/content`，避免日志过大。

- `_retrieve_contexts(record_id, query, chunks, top_k)`:
执行三路检索（vector/graph/keyword），再融合排序，返回最终上下文与各路命中数。

- `_fuse_contexts(vector_hits, graph_hits, keyword_hits, top_k)`:
按来源做分数归一化（内部 `norm` 函数），按 `path+chunk_id` 去重合并，汇总来源标记并截断 top-k。

- `_prepare_project_chunks(record_id)`:
收集文档、分块、构建 `chunks`，并生成用于索引变化检测的 `digest`。

- `_index_meta_path(record_id)`:
返回 `index_meta/<record_id>.json` 的路径。

- `_load_index_meta(record_id)`:
读取索引元数据 JSON，异常时返回空字典。

- `_save_index_meta(record_id, payload)`:
持久化索引元数据 JSON。

- `_collect_documents(record_id)`:
聚合源码文档与分析产物文档，是 RAG 输入总入口。

- `_load_source_docs(record_id)`:
递归读取 `uploads/<record_id>` 下允许后缀文件，形成 `source_type=source` 文档。

- `_load_analysis_docs()`:
读取 `ANALYSIS_FILES` 列表中的 `output/*` 文件；JSON 会先转为格式化文本。

- `_merge_query(message, history)`:
把当前问题与最近两条用户消息合并，提升检索召回。

- `_compose_answer(message, contexts)`:
无命中时返回提示；有命中时拼接证据摘要，输出回答草案。

- `_json_to_text(raw)`:
尝试解析 JSON 并转为 pretty text，失败则原样返回。

- `_safe_read(path)`:
容错读取文件文本（`utf-8 + ignore`），异常时返回空串。

## 8.3 `RAG_Test/rag/retriever.py`
- `@dataclass RagChunk`:
统一分块数据结构，字段为 `chunk_id/source_type/path/text`。

- `class KeywordRetriever`:
本地关键词检索器，负责分块、打分与 top-k 返回。

- `__init__(chunk_size=900, chunk_overlap=150)`:
初始化分块长度与重叠长度，并做边界保护。

- `tokenize(text)`:
用正则抽取中英文 token 并转小写。

- `chunk_text(source_type, path, text)`:
滑窗分块文本，生成 `RagChunk` 列表。

- `chunk_documents(docs)`:
对文档列表逐个调用 `chunk_text`，汇总全部分块。

- `score_chunks(query, chunks)`:
先 tokenize 查询，再调用 `_score` 对每个 chunk 打分并按分数降序。

- `retrieve(query, chunks, top_k=6)`:
返回 top-k 结果，输出结构包含 `score/chunk_id/source_type/path/text`。

- `_score(query_tokens, chunk)`:
按命中次数、覆盖 token 数、长度惩罚、source_type 加权计算最终分值。

## 8.4 `RAG_Test/rag/embedding.py`
- `class SimpleHashEmbedding`:
轻量确定性向量器，不依赖外部模型。

- `__init__(dim=256)`:
设置向量维度（最小 64）。

- `tokenize(text)`:
提取中英文 token，供 embedding 使用。

- `embed(text)`:
对 token 做 MD5 哈希映射到固定维度，带正负符号累加，最后做 L2 归一化。

## 8.5 `RAG_Test/rag/chroma_store.py`
- `class ChromaVectorStore`:
Chroma 持久化向量库封装。

- `__init__(persist_path)`:
初始化 Chroma `PersistentClient`，失败则记录 `enabled=False + error_message`。

- `_collection_name(record_id)`:
把 `record_id` 归一化为合法 collection 名。

- `rebuild_project(record_id, chunks, embeddings)`:
删除旧 collection，批量写入新向量、文本与元数据，返回建库结果。

- `query(record_id, query_embedding, top_k=6)`:
执行向量检索，把距离转换为相似度 `score=1-distance`，统一返回标准上下文字段。

## 8.6 `RAG_Test/rag/neo4j_store.py`
- `class Neo4jGraphStore`:
Neo4j 图检索封装，负责文档/分块入图与关键词相关查询。

- `__init__()`:
读取 `NEO4J_URI/NEO4J_USER/NEO4J_PASSWORD` 建立 driver；失败时禁用图能力。

- `close()`:
关闭 Neo4j driver 连接。

- `rebuild_project(record_id, chunks)`:
删除该项目旧节点，重建 `Project/Document/Chunk` 节点与 `HAS_DOC/HAS_CHUNK` 关系。

- `query_related(record_id, query, top_k=6)`:
基于 token 在 `Chunk.text` 与 `Document.path` 做 `CONTAINS` 查询，按命中规则打分并返回 top-k。
