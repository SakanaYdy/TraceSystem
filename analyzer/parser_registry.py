import os
import uuid
from typing import Dict, List, Tuple, Optional


DEFAULT_LANGUAGE_MAP = {
    ".java": "java",
    ".kt": "kotlin",
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".go": "go",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".c": "c",
    ".h": "c",
    ".hpp": "cpp",
}


def build_file_index(project_root: str, include_exts: Optional[List[str]] = None) -> List[str]:
    include_set = set(include_exts or [])
    out: List[str] = []
    for root, dirs, files in os.walk(project_root):
        dirs[:] = [d for d in dirs if d not in {".git", ".gradle", "build", "dist", "out", "node_modules"}]
        for fn in files:
            ext = os.path.splitext(fn)[1].lower()
            if include_set and ext not in include_set:
                continue
            if ext in DEFAULT_LANGUAGE_MAP:
                out.append(os.path.join(root, fn))
    return out


def _simple_file_node(file_path: str, language: str) -> Dict:
    return {
        "id": str(uuid.uuid4()),
        "type": "file",
        "text": os.path.basename(file_path),
        "file": file_path,
        "start_line": 1,
        "end_line": 1,
        "start_col": 0,
        "end_col": 0,
        "children": [],
        "lang": language,
    }


class LanguageAdapter:
    def __init__(self, language: str, extensions: List[str]):
        self.language = language
        self.extensions = extensions
        self._parser = None
        try:
            from tree_sitter_languages import get_parser
            self._parser = get_parser(language)
        except Exception:
            self._parser = None

    def parse_file(self, file_path: str) -> Tuple[List[Dict], Optional[str]]:
        if not self._parser:
            return [_simple_file_node(file_path, self.language)], None
        try:
            with open(file_path, "rb") as f:
                source = f.read()
            tree = self._parser.parse(source)
            root = tree.root_node
            nodes: List[Dict] = []
            stack = [(root, None)]
            while stack:
                node, parent_id = stack.pop()
                node_id = str(uuid.uuid4())
                text = ""
                if node.child_count == 0:
                    try:
                        text = source[node.start_byte:node.end_byte].decode("utf-8", errors="ignore")
                        if len(text) > 200:
                            text = text[:200]
                    except Exception:
                        text = ""
                record = {
                    "id": node_id,
                    "type": node.type,
                    "text": text,
                    "file": file_path,
                    "start_line": node.start_point[0] + 1,
                    "end_line": node.end_point[0] + 1,
                    "start_col": node.start_point[1],
                    "end_col": node.end_point[1],
                    "children": [],
                    "lang": self.language,
                }
                nodes.append(record)
                if parent_id:
                    parent = next((n for n in nodes if n["id"] == parent_id), None)
                    if parent is not None:
                        parent["children"].append(node_id)
                for child in reversed(node.children):
                    stack.append((child, node_id))
            if not nodes:
                nodes = [_simple_file_node(file_path, self.language)]
            return nodes, None
        except Exception as e:
            return [_simple_file_node(file_path, self.language)], str(e)


class ParserRegistry:
    def __init__(self):
        self.adapters: Dict[str, LanguageAdapter] = {}
        self.register_defaults()

    def register_defaults(self):
        lang_exts: Dict[str, List[str]] = {}
        for ext, lang in DEFAULT_LANGUAGE_MAP.items():
            lang_exts.setdefault(lang, []).append(ext)
        for lang, exts in lang_exts.items():
            self.register(lang, exts)

    def register(self, language: str, extensions: List[str]):
        self.adapters[language] = LanguageAdapter(language, extensions)

    def parse_project(self, project_root: str, language_set: Optional[List[str]] = None) -> Tuple[List[Dict], List[Dict]]:
        include_exts = []
        if language_set:
            for ext, lang in DEFAULT_LANGUAGE_MAP.items():
                if lang in language_set:
                    include_exts.append(ext)
        files = build_file_index(project_root, include_exts or None)
        report: Dict[str, Dict] = {}
        nodes: List[Dict] = []
        for fp in files:
            ext = os.path.splitext(fp)[1].lower()
            lang = DEFAULT_LANGUAGE_MAP.get(ext, "unknown")
            adapter = self.adapters.get(lang)
            if not adapter:
                adapter = LanguageAdapter(lang, [ext])
                self.adapters[lang] = adapter
            rep = report.setdefault(lang, {"language": lang, "file_count": 0, "success_count": 0, "fail_count": 0, "errors": []})
            rep["file_count"] += 1
            parsed, err = adapter.parse_file(fp)
            nodes.extend(parsed)
            if err:
                rep["fail_count"] += 1
                rep["errors"].append({"file": fp, "message": err})
            else:
                rep["success_count"] += 1
        return nodes, list(report.values())
