import os
import re
from typing import Dict, List, Sequence


TOKEN_PATTERN = re.compile(r"[a-zA-Z_][a-zA-Z0-9_]{1,}|[\u4e00-\u9fff]{1,8}")


class Neo4jGraphStore:
    def __init__(self):
        self.enabled = False
        self.error_message = ""
        self._driver = None

        uri = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
        user = os.environ.get("NEO4J_USER", "neo4j")
        password = os.environ.get("NEO4J_PASSWORD", "Aa1783760364")

        try:
            from neo4j import GraphDatabase  # type: ignore

            self._driver = GraphDatabase.driver(uri, auth=(user, password) if password else None)
            self.enabled = True
        except Exception as e:
            self.enabled = False
            self.error_message = str(e)

    def close(self) -> None:
        if self._driver is not None:
            try:
                self._driver.close()
            except Exception:
                pass

    def rebuild_project(self, record_id: str, chunks: Sequence[Dict[str, object]]) -> Dict[str, object]:
        if not self.enabled or self._driver is None:
            return {"enabled": False, "indexed": 0, "error": self.error_message}

        try:
            with self._driver.session() as session:
                session.run("MATCH (c:Chunk {record_id:$rid}) DETACH DELETE c", rid=record_id)
                session.run("MATCH (d:Document {record_id:$rid}) DETACH DELETE d", rid=record_id)
                session.run("MERGE (p:Project {id:$rid})", rid=record_id)

                for i, chunk in enumerate(chunks):
                    path = str(chunk.get("path") or "")
                    source_type = str(chunk.get("source_type") or "unknown")
                    chunk_id = str(chunk.get("chunk_id") or f"chunk_{i}")
                    text = str(chunk.get("text") or "")
                    doc_id = f"{record_id}:{path}"
                    full_chunk_id = f"{record_id}:{chunk_id}"

                    session.run(
                        """
                        MERGE (p:Project {id:$rid})
                        MERGE (d:Document {id:$doc_id})
                        SET d.path = $path, d.source_type = $source_type, d.record_id = $rid
                        MERGE (c:Chunk {id:$chunk_id})
                        SET c.text = $text, c.record_id = $rid
                        MERGE (p)-[:HAS_DOC]->(d)
                        MERGE (d)-[:HAS_CHUNK]->(c)
                        """,
                        rid=record_id,
                        doc_id=doc_id,
                        path=path,
                        source_type=source_type,
                        chunk_id=full_chunk_id,
                        text=text,
                    )

            return {"enabled": True, "indexed": len(chunks)}
        except Exception as e:
            return {"enabled": True, "indexed": 0, "error": str(e)}

    def query_related(self, record_id: str, query: str, top_k: int = 6) -> List[Dict[str, object]]:
        if not self.enabled or self._driver is None:
            return []

        tokens = [t.lower() for t in TOKEN_PATTERN.findall(query) if len(t.strip()) >= 2][:6]
        if not tokens:
            return []

        try:
            with self._driver.session() as session:
                rows = session.run(
                    """
                    MATCH (p:Project {id:$rid})-[:HAS_DOC]->(d:Document)-[:HAS_CHUNK]->(c:Chunk)
                    WHERE any(t IN $tokens WHERE toLower(c.text) CONTAINS t OR toLower(d.path) CONTAINS t)
                    RETURN d.path AS path, d.source_type AS source_type, c.id AS chunk_id, c.text AS text
                    LIMIT $limit
                    """,
                    rid=record_id,
                    tokens=tokens,
                    limit=max(1, top_k),
                )

                out: List[Dict[str, object]] = []
                for row in rows:
                    text = str(row.get("text") or "")
                    score = 0.0
                    low_text = text.lower()
                    low_path = str(row.get("path") or "").lower()
                    for token in tokens:
                        if token in low_text:
                            score += 1.4
                        if token in low_path:
                            score += 1.8
                    out.append(
                        {
                            "score": round(score, 6),
                            "chunk_id": str(row.get("chunk_id") or ""),
                            "source_type": str(row.get("source_type") or "graph"),
                            "path": str(row.get("path") or ""),
                            "text": text,
                            "retrieval_source": "graph",
                        }
                    )
                out.sort(key=lambda x: float(x.get("score") or 0.0), reverse=True)
                return out
        except Exception:
            return []
