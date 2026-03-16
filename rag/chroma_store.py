import re
from typing import Dict, List, Sequence


class ChromaVectorStore:
    def __init__(self, persist_path: str):
        self.persist_path = persist_path
        self.enabled = False
        self.error_message = ""
        self._client = None

        try:
            import chromadb  # type: ignore

            self._client = chromadb.PersistentClient(path=persist_path)
            self.enabled = True
        except Exception as e:
            self.enabled = False
            self.error_message = str(e)

    def _collection_name(self, record_id: str) -> str:
        normalized = re.sub(r"[^a-zA-Z0-9_]", "_", record_id)
        return f"project_{normalized}"[:63]

    def rebuild_project(self, record_id: str, chunks: Sequence[Dict[str, object]], embeddings: Sequence[Sequence[float]]) -> Dict[str, object]:
        if not self.enabled or self._client is None:
            return {"enabled": False, "indexed": 0, "error": self.error_message}

        if len(chunks) != len(embeddings):
            return {"enabled": True, "indexed": 0, "error": "chunks and embeddings length mismatch"}

        name = self._collection_name(record_id)

        try:
            self._client.delete_collection(name)
        except Exception:
            pass

        try:
            collection = self._client.get_or_create_collection(name=name)
            ids: List[str] = []
            docs: List[str] = []
            metas: List[Dict[str, object]] = []
            embs: List[Sequence[float]] = []
            for i, chunk in enumerate(chunks):
                chunk_id = str(chunk.get("chunk_id") or f"chunk_{i}")
                ids.append(f"{record_id}:{chunk_id}")
                docs.append(str(chunk.get("text") or ""))
                metas.append(
                    {
                        "record_id": record_id,
                        "chunk_id": chunk_id,
                        "path": str(chunk.get("path") or ""),
                        "source_type": str(chunk.get("source_type") or "unknown"),
                    }
                )
                embs.append(embeddings[i])

            batch = 200
            for start in range(0, len(ids), batch):
                end = start + batch
                collection.add(
                    ids=ids[start:end],
                    documents=docs[start:end],
                    metadatas=metas[start:end],
                    embeddings=embs[start:end],
                )

            return {"enabled": True, "indexed": len(ids), "collection": name}
        except Exception as e:
            return {"enabled": True, "indexed": 0, "error": str(e), "collection": name}

    def query(self, record_id: str, query_embedding: Sequence[float], top_k: int = 6) -> List[Dict[str, object]]:
        if not self.enabled or self._client is None:
            return []

        name = self._collection_name(record_id)
        try:
            collection = self._client.get_collection(name=name)
            out = collection.query(
                query_embeddings=[list(query_embedding)],
                n_results=max(1, top_k),
                include=["metadatas", "documents", "distances", "ids"],
            )
        except Exception:
            return []

        ids = (out.get("ids") or [[]])[0]
        docs = (out.get("documents") or [[]])[0]
        metas = (out.get("metadatas") or [[]])[0]
        dists = (out.get("distances") or [[]])[0]

        results: List[Dict[str, object]] = []
        for i in range(min(len(ids), len(docs), len(metas), len(dists))):
            meta = metas[i] or {}
            dist = float(dists[i] or 0.0)
            sim = max(0.0, 1.0 - dist)
            results.append(
                {
                    "score": round(sim, 6),
                    "chunk_id": str(meta.get("chunk_id") or ids[i]),
                    "source_type": str(meta.get("source_type") or "vector"),
                    "path": str(meta.get("path") or ""),
                    "text": str(docs[i] or ""),
                    "retrieval_source": "vector",
                }
            )
        return results
