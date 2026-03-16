import os
import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence


TOKEN_PATTERN = re.compile(r"[a-zA-Z_][a-zA-Z0-9_]{1,}|[\u4e00-\u9fff]{1,6}")


@dataclass
class RagChunk:
    chunk_id: str
    source_type: str
    path: str
    text: str


class KeywordRetriever:
    def __init__(self, chunk_size: int = 900, chunk_overlap: int = 150):
        self.chunk_size = max(300, chunk_size)
        self.chunk_overlap = max(0, min(chunk_overlap, self.chunk_size // 2))

    def tokenize(self, text: str) -> List[str]:
        if not text:
            return []
        return [t.lower() for t in TOKEN_PATTERN.findall(text)]

    def chunk_text(self, source_type: str, path: str, text: str) -> List[RagChunk]:
        data = text or ""
        if not data.strip():
            return []

        chunks: List[RagChunk] = []
        step = self.chunk_size - self.chunk_overlap
        cursor = 0
        idx = 0
        while cursor < len(data):
            end = min(len(data), cursor + self.chunk_size)
            piece = data[cursor:end].strip()
            if piece:
                chunks.append(
                    RagChunk(
                        chunk_id=f"{path}:{idx}",
                        source_type=source_type,
                        path=path,
                        text=piece,
                    )
                )
            if end >= len(data):
                break
            cursor += max(1, step)
            idx += 1
        return chunks

    def chunk_documents(self, docs: Sequence[Dict[str, str]]) -> List[RagChunk]:
        chunks: List[RagChunk] = []
        for doc in docs:
            chunks.extend(
                self.chunk_text(
                    source_type=str(doc.get("source_type") or "unknown"),
                    path=str(doc.get("path") or "unknown"),
                    text=str(doc.get("text") or ""),
                )
            )
        return chunks

    def score_chunks(self, query: str, chunks: Sequence[RagChunk]) -> List[Dict[str, object]]:
        query_tokens = self.tokenize(query)
        if not query_tokens:
            return []

        scored: List[Dict[str, object]] = []
        for chunk in chunks:
            score = self._score(query_tokens, chunk)
            if score <= 0:
                continue
            scored.append({"score": score, "chunk": chunk})

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored

    def retrieve(self, query: str, chunks: Sequence[RagChunk], top_k: int = 6) -> List[Dict[str, object]]:
        ranked = self.score_chunks(query, chunks)
        top = ranked[: max(1, top_k)]
        results: List[Dict[str, object]] = []
        for item in top:
            chunk: RagChunk = item["chunk"]  # type: ignore[assignment]
            results.append(
                {
                    "score": round(float(item["score"]), 4),
                    "chunk_id": chunk.chunk_id,
                    "source_type": chunk.source_type,
                    "path": chunk.path,
                    "text": chunk.text,
                }
            )
        return results

    def _score(self, query_tokens: Sequence[str], chunk: RagChunk) -> float:
        text = chunk.text.lower()
        hit_score = 0.0
        distinct_hits = set()
        for token in query_tokens:
            count = text.count(token)
            if count > 0:
                distinct_hits.add(token)
                hit_score += min(4, count) * 1.8

        if not distinct_hits:
            return 0.0

        coverage_bonus = len(distinct_hits) * 0.7
        length_penalty = 0.4 if len(chunk.text) < 80 else 1.0
        type_boost = 1.0
        if chunk.source_type in {"intent", "feature", "trace"}:
            type_boost = 1.15
        elif chunk.source_type == "source":
            type_boost = 1.05

        return (hit_score + coverage_bonus) * length_penalty * type_boost
