import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple


TOKEN_PATTERN = re.compile(r"[a-zA-Z_][a-zA-Z0-9_]{1,}|[\u4e00-\u9fff]{1,6}")

CODE_EXTENSIONS = {
    ".py", ".java", ".kt", ".kts", ".js", ".ts", ".tsx", ".jsx", ".dart", ".go", ".rs", ".c", ".cpp", ".h", ".hpp",
}

PY_FUNC_PATTERN = re.compile(r"^\s*(?:async\s+def|def)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(")
JS_FUNC_PATTERN = re.compile(r"^\s*function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(")
ARROW_FUNC_PATTERN = re.compile(r"^\s*(?:const|let|var)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\([^)]*\)\s*=>")
GENERIC_FUNC_PATTERN = re.compile(
    r"^\s*(?:public|private|protected|internal|static|final|abstract|override|suspend|inline|external|virtual|open|sealed|late|fun\s+)?"
    r"[A-Za-z_][\w<>,\[\]?\s]*\s+([A-Za-z_][A-Za-z0-9_]*)\s*\([^;]*\)\s*(?:\{|=>)?\s*$"
)

PY_CLASS_PATTERN = re.compile(r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)\b")
GENERIC_CLASS_PATTERN = re.compile(
    r"^\s*(?:public|private|protected|internal|abstract|final|sealed|open|data\s+)?"
    r"(?:class|interface|object|enum\s+class|struct)\s+([A-Za-z_][A-Za-z0-9_]*)\b"
)

CONTROL_WORDS = {"if", "for", "while", "switch", "catch", "return", "else", "do", "try"}


@dataclass
class RagChunk:
    chunk_id: str
    source_type: str
    path: str
    text: str
    chunk_tag: str = "window"


class KeywordRetriever:
    def __init__(self, chunk_size: int = 900, chunk_overlap: int = 150):
        self.chunk_size = max(300, chunk_size)
        self.chunk_overlap = max(0, min(chunk_overlap, self.chunk_size // 2))

    def tokenize(self, text: str) -> List[str]:
        if not text:
            return []
        tokens = [t.lower() for t in TOKEN_PATTERN.findall(text)]
        expanded: List[str] = []
        for token in tokens:
            expanded.append(token)
            # For long Chinese spans in natural-language queries, add 2-char grams
            # so terms like "登录" are still retrievable from "实现的登录".
            if any("\u4e00" <= ch <= "\u9fff" for ch in token) and len(token) > 2:
                for i in range(0, len(token) - 1):
                    gram = token[i : i + 2]
                    if gram:
                        expanded.append(gram)
        return expanded

    def _is_code_file(self, path: str) -> bool:
        p = str(path or "").lower()
        for ext in CODE_EXTENSIONS:
            if p.endswith(ext):
                return True
        return False

    def _window_chunks(
        self,
        source_type: str,
        path: str,
        text: str,
        chunk_tag: str,
        id_prefix: str = "",
    ) -> List[RagChunk]:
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
                chunk_id = f"{path}:{id_prefix}{idx}" if id_prefix else f"{path}:{idx}"
                chunks.append(
                    RagChunk(
                        chunk_id=chunk_id,
                        source_type=source_type,
                        path=path,
                        text=piece,
                        chunk_tag=chunk_tag,
                    )
                )
            if end >= len(data):
                break
            cursor += max(1, step)
            idx += 1
        return chunks

    def _match_function_name(self, line: str) -> Optional[str]:
        stripped = (line or "").strip()
        if not stripped:
            return None
        if stripped.startswith(("//", "#", "*", "/*")):
            return None
        for keyword in CONTROL_WORDS:
            if stripped.startswith(keyword + " ") or stripped.startswith(keyword + "("):
                return None

        for pattern in (PY_FUNC_PATTERN, JS_FUNC_PATTERN, ARROW_FUNC_PATTERN, GENERIC_FUNC_PATTERN):
            m = pattern.match(stripped)
            if not m:
                continue
            name = (m.group(1) or "").strip()
            if not name or name in CONTROL_WORDS:
                continue
            return name
        return None

    def _match_class_name(self, line: str) -> Optional[str]:
        stripped = (line or "").strip()
        if not stripped:
            return None
        if stripped.startswith(("//", "#", "*", "/*")):
            return None

        for pattern in (PY_CLASS_PATTERN, GENERIC_CLASS_PATTERN):
            m = pattern.match(stripped)
            if m:
                return (m.group(1) or "").strip() or None
        return None

    def _chunk_code_by_class(self, source_type: str, path: str, text: str) -> Tuple[List[RagChunk], List[Tuple[int, int]]]:
        lines = (text or "").splitlines(keepends=True)
        if not lines:
            return [], []

        starts: List[Tuple[int, str]] = []
        for idx, line in enumerate(lines):
            cls = self._match_class_name(line)
            if cls:
                starts.append((idx, cls))

        if not starts:
            return [], []

        is_python = str(path or "").lower().endswith(".py")
        chunks: List[RagChunk] = []
        covered: List[Tuple[int, int]] = []

        for i, (start_idx, cls_name) in enumerate(starts):
            next_start = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
            end_idx = next_start

            if is_python:
                class_indent = len(lines[start_idx]) - len(lines[start_idx].lstrip(" \t"))
                j = start_idx + 1
                while j < len(lines):
                    s = lines[j].strip()
                    if not s:
                        j += 1
                        continue
                    indent = len(lines[j]) - len(lines[j].lstrip(" \t"))
                    if indent <= class_indent and not lines[j].lstrip().startswith(("#", "@")):
                        break
                    j += 1
                end_idx = min(j, next_start)
            else:
                depth = 0
                seen_open = False
                j = start_idx
                while j < len(lines):
                    for ch in lines[j]:
                        if ch == "{":
                            depth += 1
                            seen_open = True
                        elif ch == "}" and seen_open:
                            depth -= 1
                    if seen_open and depth <= 0:
                        end_idx = min(j + 1, next_start)
                        break
                    j += 1

            if end_idx <= start_idx:
                end_idx = next_start

            block = "".join(lines[start_idx:end_idx]).strip()
            if not block:
                continue

            chunks.append(
                RagChunk(
                    chunk_id=f"{path}:cls:{cls_name}:{i}",
                    source_type=source_type,
                    path=path,
                    text=block,
                    chunk_tag="code_class",
                )
            )
            covered.append((start_idx, end_idx))

        return chunks, covered

    def _chunk_code_outside_ranges(
        self,
        source_type: str,
        path: str,
        lines: Sequence[str],
        covered: Sequence[Tuple[int, int]],
    ) -> List[RagChunk]:
        if not lines:
            return []

        mark = [False] * len(lines)
        for s, e in covered:
            for i in range(max(0, s), min(len(lines), e)):
                mark[i] = True

        chunks: List[RagChunk] = []
        start = None
        for i, used in enumerate(mark):
            if not used and start is None:
                start = i
            elif used and start is not None:
                segment = "".join(lines[start:i]).strip()
                if segment:
                    seg_path = f"{path}#outside:{start}-{i}"
                    by_fn = self._chunk_code_by_function(source_type=source_type, path=seg_path, text=segment)
                    if by_fn:
                        chunks.extend(by_fn)
                    else:
                        chunks.extend(self._window_chunks(source_type=source_type, path=seg_path, text=segment, chunk_tag="code_window"))
                start = None

        if start is not None:
            segment = "".join(lines[start:]).strip()
            if segment:
                seg_path = f"{path}#outside:{start}-{len(lines)}"
                by_fn = self._chunk_code_by_function(source_type=source_type, path=seg_path, text=segment)
                if by_fn:
                    chunks.extend(by_fn)
                else:
                    chunks.extend(self._window_chunks(source_type=source_type, path=seg_path, text=segment, chunk_tag="code_window"))

        return chunks

    def _chunk_code_by_function(self, source_type: str, path: str, text: str) -> List[RagChunk]:
        lines = (text or "").splitlines(keepends=True)
        if not lines:
            return []

        starts: List[tuple[int, str]] = []
        for idx, line in enumerate(lines):
            fn = self._match_function_name(line)
            if fn:
                starts.append((idx, fn))

        if not starts:
            return []

        chunks: List[RagChunk] = []
        for i, (start_idx, fn_name) in enumerate(starts):
            next_idx = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
            block = "".join(lines[start_idx:next_idx]).strip()
            if not block:
                continue

            if len(block) <= self.chunk_size:
                chunks.append(
                    RagChunk(
                        chunk_id=f"{path}:fn:{fn_name}:{i}",
                        source_type=source_type,
                        path=path,
                        text=block,
                        chunk_tag="code_function",
                    )
                )
                continue

            chunks.extend(
                self._window_chunks(
                    source_type=source_type,
                    path=path,
                    text=block,
                    chunk_tag="code_function_window",
                    id_prefix=f"fn:{fn_name}:{i}:part:",
                )
            )
        return chunks

    def chunk_text(self, source_type: str, path: str, text: str) -> List[RagChunk]:
        data = text or ""
        if not data.strip():
            return []

        if self._is_code_file(path):
            by_class, covered = self._chunk_code_by_class(source_type=source_type, path=path, text=data)
            if by_class:
                lines = data.splitlines(keepends=True)
                outside_chunks = self._chunk_code_outside_ranges(
                    source_type=source_type,
                    path=path,
                    lines=lines,
                    covered=covered,
                )
                return by_class + outside_chunks

            by_function = self._chunk_code_by_function(source_type=source_type, path=path, text=data)
            if by_function:
                return by_function
            return self._window_chunks(source_type=source_type, path=path, text=data, chunk_tag="code_window")

        return self._window_chunks(source_type=source_type, path=path, text=data, chunk_tag="window")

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
                    "chunk_tag": chunk.chunk_tag,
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
