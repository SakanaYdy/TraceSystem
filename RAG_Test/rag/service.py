import json
import os
import hashlib
import re
from datetime import datetime
from typing import Dict, List, Optional, Sequence, Tuple

from chroma_store import ChromaVectorStore
from embedding import SimpleHashEmbedding
from neo4j_store import Neo4jGraphStore
from retriever import KeywordRetriever, RagChunk


class RagService:
    """Project-aware RAG service with lightweight keyword retrieval."""

    ALLOWED_SOURCE_EXT = {
        ".java", ".kt", ".xml", ".py", ".md", ".txt", ".json",
        ".yaml", ".yml", ".js", ".ts", ".tsx", ".jsx", ".html", ".css",
        ".gradle", ".properties",
    }

    FEATURE_INDEX_SOURCE_TYPE = "feature_index"
    FEATURE_INDEX_FILE = "feature_chain_index_docs.jsonl"
    VECTOR_MIN_SCORE = 0.05

    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        self.upload_dir = os.path.join(base_dir, "uploads")
        self.output_dir = os.path.join(base_dir, "output")
        self.log_dir = os.path.join(base_dir, "rag", "logs")
        self.index_meta_dir = os.path.join(base_dir, "rag", "index_meta")
        self.chroma_dir = os.path.join(base_dir, "rag", "chroma_db")
        os.makedirs(self.log_dir, exist_ok=True)
        os.makedirs(self.index_meta_dir, exist_ok=True)
        os.makedirs(self.chroma_dir, exist_ok=True)

        self.retriever = KeywordRetriever()
        self.embedder = SimpleHashEmbedding(dim=256)
        self.vector_store = ChromaVectorStore(self.chroma_dir)
        self.graph_store = Neo4jGraphStore()

    def get_rag_projects(self, history: Sequence[Dict[str, str]]) -> List[Dict[str, str]]:
        projects: List[Dict[str, str]] = []
        for item in history:
            if item.get("status") != "completed":
                continue
            record_id = str(item.get("id") or "").strip()
            if not record_id:
                continue
            project_path = os.path.join(self.upload_dir, record_id)
            if not os.path.isdir(project_path):
                continue
            projects.append(
                {
                    "id": record_id,
                    "name": str(item.get("filename") or record_id),
                    "upload_time": str(item.get("upload_time") or ""),
                    "status": str(item.get("status") or ""),
                    "path": project_path,
                }
            )
        return projects

    def chat(self, record_id: str, message: str, history: Optional[Sequence[Dict[str, str]]] = None, top_k: int = 6) -> Dict[str, object]:
        rid = str(record_id or "").strip()
        if not rid:
            return {"answer": "请先选择一个已检测项目。", "contexts": []}

        project_path = os.path.join(self.upload_dir, rid)
        if not os.path.isdir(project_path):
            return {"answer": "项目目录不存在，请重新选择项目。", "contexts": []}

        query = self._merge_query(message, history or [])
        docs, chunks, digest = self._prepare_project_chunks(rid)
        index_status = self.build_project_index(rid, force=False, prepared=(docs, chunks, digest))
        contexts, retrieval_breakdown = self._retrieve_contexts(
            record_id=rid,
            query=query,
            chunks=chunks,
            top_k=max(1, min(12, top_k)),
        )
        answer = self._compose_answer(message=message, contexts=contexts)

        result = {
            "record_id": rid,
            "answer": answer,
            "contexts": contexts,
            "meta": {
                "doc_count": len(docs),
                "chunk_count": len(chunks),
                "query": query,
                "index_status": index_status,
                "retrieval_breakdown": retrieval_breakdown,
            },
        }

        # Logging is best-effort for postmortem review and must not break chat.
        try:
            self._write_chat_log(
                record_id=rid,
                message=message,
                history=history or [],
                result=result,
            )
        except Exception:
            pass

        return result

    def search(self, record_id: str, query: str, top_k: int = 8, force_reindex: bool = False) -> Dict[str, object]:
        rid = str(record_id or "").strip()
        if not rid:
            return {"record_id": "", "query": query, "contexts": [], "meta": {"error": "record_id is required"}}

        project_path = os.path.join(self.upload_dir, rid)
        if not os.path.isdir(project_path):
            return {"record_id": rid, "query": query, "contexts": [], "meta": {"error": "project not found"}}

        docs, chunks, digest = self._prepare_project_chunks(rid)
        index_status = self.build_project_index(rid, force=force_reindex, prepared=(docs, chunks, digest))
        contexts, retrieval_breakdown = self._retrieve_contexts(
            record_id=rid,
            query=query,
            chunks=chunks,
            top_k=max(1, min(20, top_k)),
        )

        return {
            "record_id": rid,
            "query": query,
            "contexts": contexts,
            "meta": {
                "doc_count": len(docs),
                "chunk_count": len(chunks),
                "index_status": index_status,
                "retrieval_breakdown": retrieval_breakdown,
            },
        }

    def build_project_index(
        self,
        record_id: str,
        force: bool = False,
        prepared: Optional[Tuple[List[Dict[str, str]], List[Dict[str, object]], str]] = None,
    ) -> Dict[str, object]:
        rid = str(record_id or "").strip()
        if not rid:
            return {"rebuilt": False, "error": "record_id is required"}

        project_path = os.path.join(self.upload_dir, rid)
        if not os.path.isdir(project_path):
            return {"rebuilt": False, "error": "project not found"}

        if prepared is None:
            docs, chunks, digest = self._prepare_project_chunks(rid)
        else:
            docs, chunks, digest = prepared

        meta = self._load_index_meta(rid)
        same_digest = (meta.get("digest") == digest)
        same_count = (int(meta.get("chunk_count") or -1) == len(chunks))
        need_rebuild = force or (not same_digest) or (not same_count)

        status: Dict[str, object] = {
            "rebuilt": False,
            "reason": "up_to_date",
            "doc_count": len(docs),
            "chunk_count": len(chunks),
            "vector_enabled": self.vector_store.enabled,
            "graph_enabled": self.graph_store.enabled,
        }

        if not need_rebuild:
            status["vector_result"] = meta.get("vector_result")
            status["graph_result"] = meta.get("graph_result")
            return status

        embeddings = [self.embedder.embed(str(c.get("text") or "")) for c in chunks]
        vector_result = self.vector_store.rebuild_project(rid, chunks, embeddings)
        graph_result = self.graph_store.rebuild_project(rid, chunks)

        now = datetime.now().isoformat(timespec="seconds")
        new_meta = {
            "record_id": rid,
            "updated_at": now,
            "digest": digest,
            "doc_count": len(docs),
            "chunk_count": len(chunks),
            "vector_result": vector_result,
            "graph_result": graph_result,
        }
        self._save_index_meta(rid, new_meta)

        status["rebuilt"] = True
        status["reason"] = "force" if force else "changed"
        status["vector_result"] = vector_result
        status["graph_result"] = graph_result
        return status

    def get_index_status(self, record_id: str) -> Dict[str, object]:
        rid = str(record_id or "").strip()
        if not rid:
            return {"error": "record_id is required"}
        meta = self._load_index_meta(rid)
        if not meta:
            return {
                "record_id": rid,
                "indexed": False,
                "vector_enabled": self.vector_store.enabled,
                "graph_enabled": self.graph_store.enabled,
            }
        return {
            "record_id": rid,
            "indexed": True,
            "meta": meta,
            "vector_enabled": self.vector_store.enabled,
            "graph_enabled": self.graph_store.enabled,
        }

    def _write_chat_log(
        self,
        record_id: str,
        message: str,
        history: Sequence[Dict[str, str]],
        result: Dict[str, object],
    ) -> None:
        now = datetime.now()
        ts = now.isoformat(timespec="seconds")
        day = now.strftime("%Y%m%d")
        path = os.path.join(self.log_dir, f"rag_chat_{record_id}_{day}.jsonl")

        contexts = result.get("contexts") or []
        safe_contexts: List[Dict[str, object]] = []
        for ctx in contexts if isinstance(contexts, list) else []:
            if not isinstance(ctx, dict):
                continue
            safe_contexts.append(
                {
                    "score": ctx.get("score"),
                    "source_type": ctx.get("source_type"),
                    "path": ctx.get("path"),
                    "chunk_id": ctx.get("chunk_id"),
                    "chunk_tag": ctx.get("chunk_tag"),
                    "text": ctx.get("text"),
                }
            )

        trimmed_history = self._trim_history(history)
        event = {
            "timestamp": ts,
            "record_id": record_id,
            "message": str(message or ""),
            "history": trimmed_history,
            "history_turns": len(trimmed_history),
            "answer": result.get("answer"),
            "meta": result.get("meta"),
            "retrieval": {
                "top_k": len(safe_contexts),
                "contexts": safe_contexts,
                "breakdown": (result.get("meta") or {}).get("retrieval_breakdown"),
            },
            "query": (result.get("meta") or {}).get("query"),
            "index_status": (result.get("meta") or {}).get("index_status"),
            "feature_index_file": self._resolve_feature_index_path(),
        }

        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")

    def _trim_history(self, history: Sequence[Dict[str, str]], max_items: int = 10) -> List[Dict[str, str]]:
        recent = list(history)[-max_items:]
        out: List[Dict[str, str]] = []
        for item in recent:
            if not isinstance(item, dict):
                continue
            out.append(
                {
                    "role": str(item.get("role") or ""),
                    "content": str(item.get("content") or ""),
                }
            )
        return out

    def _retrieve_contexts(
        self,
        record_id: str,
        query: str,
        chunks: Sequence[Dict[str, object]],
        top_k: int,
    ) -> Tuple[List[Dict[str, object]], Dict[str, int]]:
        retrieval_queries = self._expand_retrieval_queries(query)

        vector_hits: List[Dict[str, object]] = []
        graph_hits: List[Dict[str, object]] = []
        for rq in retrieval_queries:
            query_vec = self.embedder.embed(rq)
            vector_hits.extend(
                self._filter_vector_hits(
                    self.vector_store.query(record_id=record_id, query_embedding=query_vec, top_k=max(top_k, 6)),
                    min_score=self.VECTOR_MIN_SCORE,
                )
            )
            graph_hits.extend(
                self.graph_store.query_related(record_id=record_id, query=rq, top_k=max(top_k, 6))
            )

        # Convert cached dict chunks into RagChunk for keyword retriever compatibility.
        keyword_chunks: List[RagChunk] = []
        for idx, chunk in enumerate(chunks):
            keyword_chunks.append(
                RagChunk(
                    chunk_id=str(chunk.get("chunk_id") or f"chunk_{idx}"),
                    source_type=str(chunk.get("source_type") or "unknown"),
                    path=str(chunk.get("path") or "unknown"),
                    text=str(chunk.get("text") or ""),
                    chunk_tag=str(chunk.get("chunk_tag") or "window"),
                )
            )

        keyword_hits: List[Dict[str, object]] = []
        for rq in retrieval_queries:
            hits = self.retriever.retrieve(query=rq, chunks=keyword_chunks, top_k=max(top_k * 2, 10))
            for item in hits:
                item["retrieval_source"] = "keyword"
            keyword_hits.extend(hits)

        vector_hits = self._dedupe_hits(vector_hits)
        graph_hits = self._dedupe_hits(graph_hits)
        keyword_hits = self._dedupe_hits(keyword_hits)

        merged = self._fuse_contexts(vector_hits, graph_hits, keyword_hits, top_k=top_k)
        breakdown = {
            "vector": len(vector_hits),
            "graph": len(graph_hits),
            "keyword": len(keyword_hits),
            "final": len(merged),
        }
        return merged, breakdown

    @staticmethod
    def _dedupe_hits(hits: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
        merged: Dict[str, Dict[str, object]] = {}
        for item in hits:
            key = f"{item.get('path')}|{item.get('chunk_id')}"
            score = float(item.get("score") or 0.0)
            if key not in merged:
                merged[key] = dict(item)
                continue
            if score > float(merged[key].get("score") or 0.0):
                merged[key] = dict(item)
        return list(merged.values())

    @staticmethod
    def _filter_vector_hits(hits: Sequence[Dict[str, object]], min_score: float) -> List[Dict[str, object]]:
        out: List[Dict[str, object]] = []
        for item in hits:
            score = float(item.get("score") or 0.0)
            if score < min_score:
                continue
            out.append(item)
        return out

    @staticmethod
    def _expand_retrieval_queries(query: str) -> List[str]:
        base = str(query or "").strip()
        if not base:
            return []

        out: List[str] = [base]
        # Keep short, meaningful keywords (ASCII identifiers and 2-char Chinese grams)
        # to avoid missing matches inside long natural-language Chinese spans.
        zh_chunks = re.findall(r"[\u4e00-\u9fff]{2,8}", base)
        stop_words = {"详细", "说明", "这个", "项目", "如何", "实现", "一下", "请问"}
        for chunk in zh_chunks:
            for i in range(0, len(chunk) - 1):
                gram = chunk[i : i + 2]
                if gram and gram not in stop_words and gram not in out:
                    out.append(gram)

        for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", base):
            low = token.lower()
            if low not in out:
                out.append(low)

        return out[:8]

    def _fuse_contexts(
        self,
        vector_hits: Sequence[Dict[str, object]],
        graph_hits: Sequence[Dict[str, object]],
        keyword_hits: Sequence[Dict[str, object]],
        top_k: int,
    ) -> List[Dict[str, object]]:
        merged: Dict[str, Dict[str, object]] = {}

        def norm(source: str, score: float) -> float:
            if source == "vector":
                return max(0.0, min(1.0, score)) * 1.15
            if source == "graph":
                return max(0.0, min(1.0, score / 6.0)) * 1.0
            return max(0.0, min(1.0, score / 12.0)) * 0.9

        all_items = list(vector_hits) + list(graph_hits) + list(keyword_hits)
        for item in all_items:
            source = str(item.get("retrieval_source") or "keyword")
            raw_score = float(item.get("score") or 0.0)
            fused_score = norm(source, raw_score)

            key = f"{item.get('path')}|{item.get('chunk_id')}"
            if key not in merged:
                merged[key] = {
                    "score": fused_score,
                    "chunk_id": item.get("chunk_id"),
                    "source_type": item.get("source_type"),
                    "path": item.get("path"),
                    "text": item.get("text"),
                    "chunk_tag": item.get("chunk_tag"),
                    "retrieval_source": source,
                    "sources": [source],
                }
            else:
                current = merged[key]
                current["score"] = max(float(current.get("score") or 0.0), fused_score)
                srcs = set(current.get("sources") or [])
                srcs.add(source)
                current["sources"] = sorted(srcs)

        out = list(merged.values())
        out.sort(key=lambda x: float(x.get("score") or 0.0), reverse=True)
        for item in out:
            srcs = item.get("sources") or []
            item["retrieval_source"] = "+".join(srcs)
            item["score"] = round(float(item.get("score") or 0.0), 6)
        return out[: max(1, top_k)]

    def _prepare_project_chunks(self, record_id: str) -> Tuple[List[Dict[str, str]], List[Dict[str, object]], str]:
        docs = self._collect_documents(record_id)
        chunk_objs = self.retriever.chunk_documents(docs)
        chunks: List[Dict[str, object]] = []
        digest_builder = hashlib.sha256()
        for chunk in chunk_objs:
            text = str(chunk.text or "")
            row = {
                "chunk_id": chunk.chunk_id,
                "source_type": chunk.source_type,
                "path": chunk.path,
                "text": text,
                "chunk_tag": chunk.chunk_tag,
            }
            chunks.append(row)

            digest_builder.update(str(chunk.path).encode("utf-8", errors="ignore"))
            digest_builder.update(str(chunk.chunk_id).encode("utf-8", errors="ignore"))
            digest_builder.update(str(len(text)).encode("utf-8", errors="ignore"))

        digest = digest_builder.hexdigest()
        return docs, chunks, digest

    def _index_meta_path(self, record_id: str) -> str:
        return os.path.join(self.index_meta_dir, f"{record_id}.json")

    def _load_index_meta(self, record_id: str) -> Dict[str, object]:
        path = self._index_meta_path(record_id)
        if not os.path.isfile(path):
            return {}
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_index_meta(self, record_id: str, payload: Dict[str, object]) -> None:
        path = self._index_meta_path(record_id)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    def _collect_documents(self, record_id: str) -> List[Dict[str, str]]:
        docs: List[Dict[str, str]] = []
        docs.extend(self._load_source_docs(record_id))
        docs.extend(self._load_analysis_docs())
        return docs

    def _load_source_docs(self, record_id: str) -> List[Dict[str, str]]:
        base = os.path.join(self.upload_dir, record_id)
        docs: List[Dict[str, str]] = []
        for root, _, files in os.walk(base):
            for filename in files:
                ext = os.path.splitext(filename)[1].lower()
                if ext not in self.ALLOWED_SOURCE_EXT:
                    continue
                full_path = os.path.join(root, filename)
                rel_path = os.path.relpath(full_path, self.base_dir).replace("\\", "/")
                text = self._safe_read(full_path)
                if not text:
                    continue
                docs.append({
                    "source_type": "source",
                    "path": rel_path,
                    "text": text,
                })
        return docs

    def _load_analysis_docs(self) -> List[Dict[str, str]]:
        docs: List[Dict[str, str]] = []
        fp = self._resolve_feature_index_path()
        if not fp:
            return docs

        content = self._safe_read(fp)
        if not content:
            return docs

        docs.extend(
            self._jsonl_to_docs(
                content=content,
                source_type=self.FEATURE_INDEX_SOURCE_TYPE,
                name=self.FEATURE_INDEX_FILE,
            )
        )
        return docs

    def _resolve_feature_index_path(self) -> str:
        """Resolve the single feature index file used by test and production RAG.

        Keep this strict on purpose: only read from `output/feature_chain_index_docs.jsonl`
        so runtime behavior matches `RAG_Test/rag/test.py` exactly.
        """
        path = os.path.join(self.output_dir, self.FEATURE_INDEX_FILE)
        if os.path.isfile(path):
            return path
        return ""

    def _jsonl_to_docs(self, content: str, source_type: str, name: str) -> List[Dict[str, str]]:
        docs: List[Dict[str, str]] = []
        for idx, line in enumerate((content or "").splitlines()):
            raw = (line or "").strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except Exception:
                continue

            text = str(obj.get("text") or "").strip()
            if not text:
                text = json.dumps(obj, ensure_ascii=False)

            method_name = str(obj.get("method_full_name") or "")
            feat_name = str(obj.get("feature_name") or "")
            doc_path = f"output/{name}#{idx}"
            if method_name:
                doc_path = f"output/{name}#{method_name}"

            prefix = []
            if feat_name:
                prefix.append(f"功能:{feat_name}")
            if method_name:
                prefix.append(f"方法:{method_name}")
            if obj.get("path"):
                prefix.append(f"文件:{obj.get('path')}")

            merged_text = ("\n".join(prefix) + "\n" + text).strip() if prefix else text
            docs.append(
                {
                    "source_type": source_type,
                    "path": doc_path,
                    "text": merged_text,
                }
            )
        return docs

    def _merge_query(self, message: str, history: Sequence[Dict[str, str]]) -> str:
        current = str(message or "").strip()
        if not current:
            return ""

        parts = [current]
        if not self._is_followup_prompt(current, history):
            return current

        # Follow-up only: pull one latest user turn as anchor, avoid topic drift.
        recent = [m for m in history if str(m.get("role") or "") == "user"][-1:]
        for m in recent:
            text = str(m.get("content") or "").strip()
            if text and text not in parts:
                parts.append(text)
        return "\n".join([p for p in parts if p])

    def _is_followup_prompt(self, message: str, history: Sequence[Dict[str, str]]) -> bool:
        msg = str(message or "").strip().lower()
        if not msg:
            return False

        explicit_markers = [
            "继续", "继续说", "继续说明", "然后", "下一步", "再说", "展开", "细说", "补充",
            "上一个", "刚才", "接着", "进一步",
        ]
        if any(token in msg for token in explicit_markers):
            return True

        short_pronouns = ["它", "这个", "那个", "上述", "前面"]
        if len(msg) <= 12 and any(p in msg for p in short_pronouns) and len(history) >= 2:
            return True

        if msg in {"详细点", "详细说明", "再详细点"} and len(history) >= 2:
            return True
        return False

    def _compose_answer(self, message: str, contexts: Sequence[Dict[str, object]]) -> str:
        if not contexts:
            return (
                "我在当前项目中没有检索到足够证据来回答这个问题。"
                "\n建议你补充更具体的关键词，例如页面名、类名、方法名或意图名称。"
            )

        top = contexts[0]
        top_path = str(top.get("path") or "unknown")
        lines = [
            f"结论：围绕你的问题“{message}”，最相关实现优先在 `{top_path}`。",
            "关键依据：",
        ]
        for idx, ctx in enumerate(contexts[:5], start=1):
            path = str(ctx.get("path") or "unknown")
            snippet = str(ctx.get("text") or "").strip().replace("\n", " ")
            if len(snippet) > 140:
                snippet = snippet[:140] + "..."
            lines.append(f"{idx}. {path}: {snippet}")

        lines.append("下一步建议：如果你需要，我可以继续展开为完整调用链和改动点清单。")
        return "\n".join(lines)

    def _json_to_text(self, raw: str) -> str:
        try:
            obj = json.loads(raw)
        except Exception:
            return raw
        return json.dumps(obj, ensure_ascii=False, indent=2)

    def _safe_read(self, path: str) -> str:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception:
            return ""
