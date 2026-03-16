import os
import re
from typing import List, Dict, Optional, Tuple, Set
from models.data_models import CallGraph, MethodNode, AndroidModule

class CallGraphBuilder:
    def __init__(self):
        self.call_graph = CallGraph()
        # method_name -> List[MethodNode] (to handle methods with same name in diff classes)
        self.method_index: Dict[str, List[MethodNode]] = {}
        self.class_index: Dict[str, Set[str]] = {}
        self.class_hierarchy: Dict[str, Set[str]] = {}  # Parent -> Set[Children]
        self.class_parents: Dict[str, Set[str]] = {}
        self._method_loc_index: Dict[Tuple[str, int, str, str], str] = {}
        self._ts_parsers: Dict[str, object] = {}
        self._ast_enabled = False
        self._stats: Dict[str, object] = {
            "files_total": 0,
            "files_ast_attempted": 0,
            "files_ast_ok": 0,
            "files_ast_fail": 0,
            "files_regex_used": 0,
            "methods_indexed": 0,
            "calls_total": 0,
            "calls_external": 0,
            "calls_internal": 0,
            "edges_added": 0,
            "calls_internal_unresolved": 0,
            "calls_found": 0,
            "calls_unresolved": 0,
            "calls_ambiguous": 0,
            "edges_by_resolution": {},
        }
        try:
            from tree_sitter_languages import get_parser
            self._ts_parsers["java"] = get_parser("java")
            self._ts_parsers["kotlin"] = get_parser("kotlin")
        except Exception:
            self._ts_parsers = {}
        self._ast_enabled = bool(self._ts_parsers)

    def build(self, modules: List[AndroidModule]):
        """
        Builds the call graph from the provided modules.
        1. Index all methods.
        2. Scan method bodies for calls.
        """
        self.call_graph = CallGraph()
        self.method_index = {}
        self.class_index = {}
        self._method_loc_index = {}
        self._stats = {
            "files_total": 0,
            "files_ast_attempted": 0,
            "files_ast_ok": 0,
            "files_ast_fail": 0,
            "files_regex_used": 0,
            "methods_indexed": 0,
            "calls_total": 0,
            "calls_external": 0,
            "calls_internal": 0,
            "edges_added": 0,
            "calls_internal_unresolved": 0,
            "calls_found": 0,
            "calls_unresolved": 0,
            "calls_ambiguous": 0,
            "edges_by_resolution": {},
        }

        print("  - Indexing methods...")
        for module in modules:
            self._index_module(module)
            
        print(f"  - Indexed {len(self.call_graph.nodes)} methods.")
        
        print("  - Extracting calls...")
        for module in modules:
            self._extract_calls_in_module(module)

        total = int(self._stats.get("files_total") or 0)
        ast_attempted = int(self._stats.get("files_ast_attempted") or 0)
        ast_ok = int(self._stats.get("files_ast_ok") or 0)
        ast_fail = int(self._stats.get("files_ast_fail") or 0)
        regex_used = int(self._stats.get("files_regex_used") or 0)
        self._stats["calls_found"] = int(self._stats.get("calls_internal") or 0)
        self._stats["calls_unresolved"] = int(self._stats.get("calls_internal_unresolved") or 0)
        denom_total = max(1, total)
        denom_ast = max(1, ast_attempted)
        ast_parse_rate = round(ast_ok / denom_ast, 4) if (self._ast_enabled and ast_attempted > 0) else "n/a"
        ast_fail_rate = round(ast_fail / denom_ast, 4) if (self._ast_enabled and ast_attempted > 0) else "n/a"
        self.call_graph.stats = {
            **self._stats,
            "ast_enabled": self._ast_enabled,
            "ast_parse_rate": ast_parse_rate,
            "ast_fail_rate": ast_fail_rate,
            "regex_fallback_rate": round(regex_used / denom_total, 4),
        }

        return self.call_graph

    def _find_overrides(self, target: MethodNode) -> List[MethodNode]:
        overrides = []
        if not target:
            return []
            
        simple_cls = target.class_name.split('.')[-1].split('$')[-1]
        queue = [simple_cls]
        visited = {simple_cls}
        
        while queue:
            current_cls = queue.pop(0)
            children = self.class_hierarchy.get(current_cls, set())
            for child in children:
                if child in visited:
                    continue
                visited.add(child)
                queue.append(child)
                
                candidates = self.method_index.get(target.name, [])
                for c in candidates:
                    c_simple = c.class_name.split('.')[-1].split('$')[-1]
                    if c_simple == child:
                         overrides.append(c)
        return overrides

    def _index_module(self, module: AndroidModule):
        source_files = self._find_source_files(module.path)
        for file_path in source_files:
            self._index_file(file_path)

    def _find_source_files(self, module_path: str) -> List[str]:
        src_dir = os.path.join(module_path, 'src', 'main')
        files = []
        if os.path.exists(src_dir):
            for root, _, filenames in os.walk(src_dir):
                for f in filenames:
                    if f.endswith('.java') or f.endswith('.kt'):
                        files.append(os.path.join(root, f))
        return files

    def _record_inheritance(self, child: str, parent: str):
        if not child or not parent:
            return
        if parent not in self.class_hierarchy:
            self.class_hierarchy[parent] = set()
        self.class_hierarchy[parent].add(child)
        if child not in self.class_parents:
            self.class_parents[child] = set()
        self.class_parents[child].add(parent)

    def _normalize_type_name(self, name: str) -> str:
        s = (name or "").strip()
        if not s:
            return ""
        s = s.split("<", 1)[0]
        s = s.split("(", 1)[0]
        s = s.replace("?", "").replace("extends", " ").replace("super", " ")
        s = " ".join(s.split()).strip()
        if "." in s:
            s = s.split(".")[-1]
        return s

    def _extract_parents_from_decl_text(self, text: str, lang: str) -> List[str]:
        if not text:
            return []
        head = text.split("{", 1)[0]
        parents: List[str] = []
        if lang == "java":
            m = re.search(r"\bextends\s+([A-Za-z0-9_\.<>]+)", head)
            if m:
                parents.append(self._normalize_type_name(m.group(1)))
            m = re.search(r"\bimplements\s+([A-Za-z0-9_\.<> ,]+)", head)
            if m:
                for p in (m.group(1) or "").split(","):
                    parents.append(self._normalize_type_name(p))
        else:
            m = re.search(r":\s*([A-Za-z0-9_\.<> ,]+)", head)
            if m:
                for p in (m.group(1) or "").split(","):
                    parents.append(self._normalize_type_name(p))
        return [p for p in parents if p]

    def _collect_descendants(self, parent: str) -> Set[str]:
        if not parent:
            return set()
        out: Set[str] = set()
        queue = [parent]
        while queue:
            cur = queue.pop(0)
            for ch in self.class_hierarchy.get(cur, set()) or set():
                if ch in out:
                    continue
                out.add(ch)
                queue.append(ch)
        return out

    def _index_file(self, file_path: str):
        ext = os.path.splitext(file_path)[1].lower()
        lang = "java" if ext == ".java" else ("kotlin" if ext == ".kt" else "")
        self._stats["files_total"] = int(self._stats.get("files_total") or 0) + 1
        if lang and lang in self._ts_parsers:
            self._stats["files_ast_attempted"] = int(self._stats.get("files_ast_attempted") or 0) + 1
            try:
                ok = self._index_file_ast(file_path, lang)
                if ok:
                    self._stats["files_ast_ok"] = int(self._stats.get("files_ast_ok") or 0) + 1
                    return
                self._stats["files_ast_fail"] = int(self._stats.get("files_ast_fail") or 0) + 1
            except Exception:
                self._stats["files_ast_fail"] = int(self._stats.get("files_ast_fail") or 0) + 1
        self._stats["files_regex_used"] = int(self._stats.get("files_regex_used") or 0) + 1
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                
            content = "".join(lines)
            
            # 1. Identify Package
            package_match = re.search(r'package\s+([\w\.]+)', content)
            package_name = package_match.group(1) if package_match else ""
            
            # 2. Identify Class & Inheritance
            class_match = re.search(r'(?:public|private|protected|abstract|static|\s)*class\s+(\w+)(?:\s+extends\s+(\w+))?(?:\s+implements\s+([\w,\s]+))?', content)
            interface_match = re.search(r'(?:public|private|protected|abstract|static|\s)*interface\s+(\w+)(?:\s+extends\s+([\w,\s]+))?', content)

            class_name = None
            if class_match:
                class_name = class_match.group(1)
                parent = class_match.group(2)
                if parent:
                    self._record_inheritance(class_name, parent)
                interfaces = class_match.group(3)
                if interfaces:
                    for iface in interfaces.split(','):
                        self._record_inheritance(class_name, iface.strip())
            elif interface_match:
                class_name = interface_match.group(1)
                parents = interface_match.group(2)
                if parents:
                    for p in parents.split(','):
                        self._record_inheritance(class_name, p.strip())
            
            if not class_name:
                # Try simple fallback if complex regex fails
                simple_match = re.search(r'class\s+(\w+)', content)
                if simple_match:
                    class_name = simple_match.group(1)
                else:
                    return

            if class_name:
                self._index_class(package_name, class_name)
            
            # 3. Identify Methods
            # Regex for Java/Kotlin method definition
            # Java: public void methodName(...) {
            # Kotlin: fun methodName(...) {
            # This is a heuristic regex, not a full parser
            method_pattern = re.compile(r'(?:public|private|protected|static|\s)*[\w<>\[\]]+\s+(\w+)\s*\([^)]*\)\s*(?:\{|throws|:)')
            kt_method_pattern = re.compile(r'fun\s+(\w+)\s*\(')
            
            created_nodes: List[MethodNode] = []
            for i, line in enumerate(lines):
                m_java = method_pattern.search(line)
                m_kt = kt_method_pattern.search(line)
                
                method_name = None
                if m_java:
                    method_name = m_java.group(1)
                elif m_kt:
                    method_name = m_kt.group(1)
                    
                if method_name:
                    # Ignore control structures if matched by mistake
                    if method_name in ['if', 'for', 'while', 'switch', 'catch']:
                        continue
                        
                    node = MethodNode(
                        name=method_name,
                        class_name=class_name,
                        package_name=package_name,
                        signature=self._extract_signature(lines, i),
                        file_path=file_path,
                        start_line=i + 1
                    )
                    
                    self.call_graph.add_node(node)
                    self._stats["methods_indexed"] = int(self._stats.get("methods_indexed") or 0) + 1
                    created_nodes.append(node)
                    
                    if method_name not in self.method_index:
                        self.method_index[method_name] = []
                    self.method_index[method_name].append(node)
                    self._method_loc_index[(file_path, node.start_line, class_name, method_name)] = node.full_name

            created_nodes.sort(key=lambda n: n.start_line)
            for idx, node in enumerate(created_nodes):
                next_start = created_nodes[idx + 1].start_line if idx + 1 < len(created_nodes) else len(lines) + 1
                node.end_line = max(node.start_line, next_start - 1)

        except Exception as e:
            print(f"Error indexing file {file_path}: {e}")

    def _extract_signature(self, lines: List[str], start_index: int) -> str:
        max_lines = 6
        parts: List[str] = []

        for i in range(max(0, start_index - 3), start_index):
            s = lines[i].strip()
            if s.startswith("@"):
                parts.append(s)

        for i in range(start_index, min(start_index + max_lines, len(lines))):
            s = lines[i].strip()
            if not s:
                continue
            parts.append(s)
            if '{' in s or ')' in s:
                break
        return " ".join(parts)

    def _extract_calls_in_module(self, module: AndroidModule):
        source_files = self._find_source_files(module.path)
        for file_path in source_files:
            self._extract_calls_in_file(file_path)

    def _extract_calls_in_file(self, file_path: str):
        ext = os.path.splitext(file_path)[1].lower()
        lang = "java" if ext == ".java" else ("kotlin" if ext == ".kt" else "")
        if lang and lang in self._ts_parsers:
            try:
                ok = self._extract_calls_in_file_ast(file_path, lang)
                if ok:
                    return
            except Exception:
                pass
        # We need to know which method we are currently in to establish Caller -> Callee
        # This is hard with just regex line-by-line.
        # MVP Strategy: 
        # 1. Re-read file, track current method based on start_line recorded in index.
        # 2. Inside a method, scan for words that match any method name in our index.
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                
            # Sort methods in this file by start line
            current_file_methods = [n for n in self.call_graph.nodes.values() if n.file_path == file_path]
            current_file_methods.sort(key=lambda x: x.start_line)
            
            reflect_cache: Dict[str, str] = {}
            for i, line in enumerate(lines):
                line_num = i + 1
                
                # Determine current method
                # Simple heuristic: we are in method X if line_num >= X.start_line and line_num < NextMethod.start_line
                caller_node = None
                for j in range(len(current_file_methods)):
                    m = current_file_methods[j]
                    next_m_start = current_file_methods[j+1].start_line if j + 1 < len(current_file_methods) else 999999
                    
                    if m.start_line <= line_num < next_m_start:
                        caller_node = m
                        break
                
                if not caller_node:
                    continue

                class_for_name = re.search(r"Class\.forName\(\s*\"([A-Za-z0-9_\.]+)\"\s*\)", line)
                if class_for_name:
                    reflect_cache[caller_node.full_name] = class_for_name.group(1).split(".")[-1]

                reflect_method = re.search(r"get(?:Declared)?Method\(\s*\"([A-Za-z_][A-Za-z0-9_]*)\"", line)
                if reflect_method:
                    target_cls = reflect_cache.get(caller_node.full_name, "")
                    if target_cls:
                        candidates = self.method_index.get(reflect_method.group(1), [])
                        for c in candidates:
                            if c.class_name.split("$")[-1] == target_cls:
                                self.call_graph.add_edge(caller_node.full_name, c.full_name)
                                self._stats["edges_added"] = int(self._stats.get("edges_added") or 0) + 1
                                self._bump_edge_reason("reflection_method")

                if "startActivity" in line or "startActivityForResult" in line:
                    m = re.search(r"\b([A-Za-z_][A-Za-z0-9_]*)\.class\b", line)
                    if m:
                        cls = m.group(1)
                        candidates = self.method_index.get("onCreate", [])
                        for c in candidates:
                            if c.class_name.split("$")[-1] == cls:
                                self.call_graph.add_edge(caller_node.full_name, c.full_name)
                                self._stats["edges_added"] = int(self._stats.get("edges_added") or 0) + 1
                                self._bump_edge_reason("framework_intent")
                    
                # Scan line for calls
                # Look for word(...) pattern
                calls = re.findall(r'(\w+)\s*\(', line)
                for callee_name in calls:
                    if callee_name == caller_node.name: 
                        continue # Ignore recursion for now or simple self-matches

                    self._stats["calls_total"] = int(self._stats.get("calls_total") or 0) + 1

                    if callee_name in self.method_index:
                        self._stats["calls_internal"] = int(self._stats.get("calls_internal") or 0) + 1
                        candidates = self.method_index[callee_name]
                        
                        # Resolution Strategy (Heuristic):
                        # 1. Prefer same class
                        # 2. Prefer same package
                        # 3. Pick first (MVP fallback)
                        
                        target, reason, ambiguous = self._resolve_target(
                            candidates=candidates,
                            caller=caller_node,
                            callee_name=callee_name,
                            qualifier=None,
                            arg_count=None,
                            imports_map=None,
                        )
                        if ambiguous:
                            self._stats["calls_ambiguous"] = int(self._stats.get("calls_ambiguous") or 0) + 1
                        if target:
                            self._stats["edges_added"] = int(self._stats.get("edges_added") or 0) + 1
                            self._bump_edge_reason(reason)
                            self.call_graph.add_edge(caller_node.full_name, target.full_name)
                            
                            # Add overrides (CHA)
                            for ov in self._find_overrides(target):
                                self.call_graph.add_edge(caller_node.full_name, ov.full_name)
                        else:
                            self._stats["calls_internal_unresolved"] = int(self._stats.get("calls_internal_unresolved") or 0) + 1
                    else:
                        self._stats["calls_external"] = int(self._stats.get("calls_external") or 0) + 1

        except Exception as e:
            print(f"Error extracting calls in {file_path}: {e}")

    def _bump_edge_reason(self, reason: str):
        if not reason:
            return
        m = self._stats.get("edges_by_resolution") or {}
        m[reason] = int(m.get(reason) or 0) + 1
        self._stats["edges_by_resolution"] = m

    def _index_class(self, package_name: str, class_name: str):
        if not class_name:
            return
        key = str(class_name)
        full = f"{package_name}.{class_name}" if package_name else class_name
        if key not in self.class_index:
            self.class_index[key] = set()
        self.class_index[key].add(full)

    def _node_text(self, src: bytes, node) -> str:
        try:
            return src[node.start_byte:node.end_byte].decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def _infer_var_types(self, src: bytes, method_node, lang: str) -> Dict[str, str]:
        try:
            txt = src[method_node.start_byte:method_node.end_byte].decode("utf-8", errors="ignore")
        except Exception:
            return {}
        if not txt:
            return {}

        out: Dict[str, str] = {}
        if lang == "java":
            for m in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_<>\.]*)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*new\s+([A-Za-z_][A-Za-z0-9_<>\.]*)\s*\(", txt):
                t = (m.group(1) or "").strip() or (m.group(3) or "").strip()
                v = (m.group(2) or "").strip()
                if not t or not v:
                    continue
                t = t.split("<", 1)[0].rsplit(".", 1)[-1]
                out[v] = t
            for m in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_<>\.]*)\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:[;=,])", txt):
                t = (m.group(1) or "").strip()
                v = (m.group(2) or "").strip()
                if not t or not v:
                    continue
                t = t.split("<", 1)[0].rsplit(".", 1)[-1]
                if v not in out:
                    out[v] = t
        else:
            for m in re.finditer(r"\b(?:lateinit\s+)?(?:val|var)\s+([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([A-Za-z_][A-Za-z0-9_<>\.]*)", txt):
                v = (m.group(1) or "").strip()
                t = (m.group(2) or "").strip()
                if not t or not v:
                    continue
                t = t.split("<", 1)[0].rsplit(".", 1)[-1]
                out[v] = t
            for m in re.finditer(r"\b(?:val|var)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([A-Za-z_][A-Za-z0-9_<>\.]*)\s*\(", txt):
                v = (m.group(1) or "").strip()
                t = (m.group(2) or "").strip()
                if not t or not v:
                    continue
                t = t.split("<", 1)[0].rsplit(".", 1)[-1]
                if v not in out:
                    out[v] = t

        return out

    def _ts_header_java(self, src: bytes, root) -> Tuple[str, Dict[str, str]]:
        package_name = ""
        imports: Dict[str, str] = {}
        stack = [root]
        while stack:
            n = stack.pop()
            t = getattr(n, "type", "")
            if t == "package_declaration":
                txt = self._node_text(src, n)
                m = re.search(r"package\s+([\w\.]+)", txt)
                if m:
                    package_name = m.group(1)
            elif t == "import_declaration":
                txt = self._node_text(src, n)
                txt = txt.replace("import", " ").replace("static", " ").replace(";", " ")
                target = " ".join(txt.split()).strip()
                if target:
                    simple = target.split(".")[-1]
                    if simple:
                        imports[simple] = target
            for c in getattr(n, "named_children", []) or []:
                stack.append(c)
        return package_name, imports

    def _ts_header_kotlin(self, src: bytes, root) -> Tuple[str, Dict[str, str]]:
        package_name = ""
        imports: Dict[str, str] = {}
        stack = [root]
        while stack:
            n = stack.pop()
            t = getattr(n, "type", "")
            if t in {"package_header", "package_declaration"}:
                txt = self._node_text(src, n)
                m = re.search(r"package\s+([\w\.]+)", txt)
                if m:
                    package_name = m.group(1)
            elif t in {"import_header", "import_declaration"}:
                txt = self._node_text(src, n)
                txt = txt.replace("import", " ").replace(";", " ")
                target = " ".join(txt.split()).strip()
                if target:
                    simple = target.split(".")[-1]
                    if simple:
                        imports[simple] = target
            for c in getattr(n, "named_children", []) or []:
                stack.append(c)
        return package_name, imports

    def _index_file_ast(self, file_path: str, lang: str) -> bool:
        parser = self._ts_parsers.get(lang)
        if not parser:
            return False
        try:
            with open(file_path, "rb") as f:
                src = f.read()
        except Exception:
            return False
        if not src:
            return False
        tree = parser.parse(src)
        root = tree.root_node
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
        except Exception:
            lines = []

        if lang == "java":
            package_name, imports_map = self._ts_header_java(src, root)
            class_node_types = {"class_declaration", "interface_declaration", "enum_declaration"}
            method_node_types = {"method_declaration"}
        else:
            package_name, imports_map = self._ts_header_kotlin(src, root)
            class_node_types = {"class_declaration", "object_declaration"}
            method_node_types = {"function_declaration"}

        file_base = os.path.splitext(os.path.basename(file_path))[0]
        stack: List[Tuple[object, List[str]]] = [(root, [])]
        while stack:
            n, cls_stack = stack.pop()
            t = getattr(n, "type", "")

            next_cls_stack = cls_stack
            if t in class_node_types:
                name_node = getattr(n, "child_by_field_name", lambda _k: None)("name")
                cls_name = self._node_text(src, name_node).strip() if name_node else ""
                if cls_name:
                    next_cls_stack = cls_stack + [cls_name]
                    self._index_class(package_name, "$".join(next_cls_stack))
                    decl_text = self._node_text(src, n)
                    for p in self._extract_parents_from_decl_text(decl_text, lang):
                        self._record_inheritance(cls_name, p)

            if t in method_node_types:
                name_node = getattr(n, "child_by_field_name", lambda _k: None)("name")
                method_name = self._node_text(src, name_node).strip() if name_node else ""
                if method_name and method_name not in ["if", "for", "while", "switch", "catch"]:
                    class_name = "$".join(next_cls_stack) if next_cls_stack else file_base
                    start_line = int(getattr(n, "start_point", (0, 0))[0]) + 1
                    end_line = int(getattr(n, "end_point", (0, 0))[0]) + 1
                    sig = ""
                    if lines and start_line > 0:
                        sig = self._extract_signature(lines, max(0, start_line - 1))
                    node = MethodNode(
                        name=method_name,
                        class_name=class_name,
                        package_name=package_name,
                        signature=sig,
                        file_path=file_path,
                        start_line=start_line,
                        end_line=end_line,
                    )
                    self.call_graph.add_node(node)
                    self._stats["methods_indexed"] = int(self._stats.get("methods_indexed") or 0) + 1
                    if method_name not in self.method_index:
                        self.method_index[method_name] = []
                    self.method_index[method_name].append(node)
                    self._method_loc_index[(file_path, node.start_line, class_name, method_name)] = node.full_name

            for c in reversed(getattr(n, "named_children", []) or []):
                stack.append((c, next_cls_stack))

        return True

    def _extract_calls_in_file_ast(self, file_path: str, lang: str) -> bool:
        parser = self._ts_parsers.get(lang)
        if not parser:
            return False
        try:
            with open(file_path, "rb") as f:
                src = f.read()
        except Exception:
            return False
        if not src:
            return False
        tree = parser.parse(src)
        root = tree.root_node

        if lang == "java":
            package_name, imports_map = self._ts_header_java(src, root)
            class_node_types = {"class_declaration", "interface_declaration", "enum_declaration"}
            method_node_types = {"method_declaration"}
            invocation_types = {"method_invocation", "super_method_invocation"}
        else:
            package_name, imports_map = self._ts_header_kotlin(src, root)
            class_node_types = {"class_declaration", "object_declaration"}
            method_node_types = {"function_declaration"}
            invocation_types = {"call_expression"}

        file_base = os.path.splitext(os.path.basename(file_path))[0]
        extracted_any = False

        stack: List[Tuple[object, List[str]]] = [(root, [])]
        while stack:
            n, cls_stack = stack.pop()
            t = getattr(n, "type", "")

            next_cls_stack = cls_stack
            if t in class_node_types:
                name_node = getattr(n, "child_by_field_name", lambda _k: None)("name")
                cls_name = self._node_text(src, name_node).strip() if name_node else ""
                if cls_name:
                    next_cls_stack = cls_stack + [cls_name]

            if t in method_node_types:
                name_node = getattr(n, "child_by_field_name", lambda _k: None)("name")
                method_name = self._node_text(src, name_node).strip() if name_node else ""
                if not method_name:
                    for c0 in getattr(n, "named_children", []) or []:
                        ct = getattr(c0, "type", "")
                        if ct in {"simple_identifier", "identifier"}:
                            method_name = self._node_text(src, c0).strip()
                            break
                if method_name:
                    class_name = "$".join(next_cls_stack) if next_cls_stack else file_base
                    start_line = int(getattr(n, "start_point", (0, 0))[0]) + 1
                    caller_key = self._method_loc_index.get((file_path, start_line, class_name, method_name), "")
                    caller_node = self.call_graph.nodes.get(caller_key) if caller_key else None
                    if caller_node:
                        invocations = self._collect_invocations(src, n, invocation_types, lang)
                        for callee_name, qualifier, arg_count in invocations:
                            if not callee_name or callee_name == caller_node.name:
                                continue
                            self._stats["calls_total"] = int(self._stats.get("calls_total") or 0) + 1
                            candidates = self.method_index.get(callee_name) or []
                            if not candidates:
                                self._stats["calls_external"] = int(self._stats.get("calls_external") or 0) + 1
                                continue
                            self._stats["calls_internal"] = int(self._stats.get("calls_internal") or 0) + 1
                            target, reason, ambiguous = self._resolve_target(
                                candidates=candidates,
                                caller=caller_node,
                                callee_name=callee_name,
                                qualifier=qualifier,
                                arg_count=arg_count,
                                imports_map=imports_map,
                            )
                            if ambiguous:
                                self._stats["calls_ambiguous"] = int(self._stats.get("calls_ambiguous") or 0) + 1
                            if target:
                                self._stats["edges_added"] = int(self._stats.get("edges_added") or 0) + 1
                                self._bump_edge_reason(reason)
                                self.call_graph.add_edge(caller_node.full_name, target.full_name)
                                
                                # Add overrides (CHA)
                                for ov in self._find_overrides(target):
                                    self.call_graph.add_edge(caller_node.full_name, ov.full_name)
                            else:
                                self._stats["calls_internal_unresolved"] = int(self._stats.get("calls_internal_unresolved") or 0) + 1
                        extracted_any = True

            for c in reversed(getattr(n, "named_children", []) or []):
                stack.append((c, next_cls_stack))

        return extracted_any

    def _collect_invocations(self, src: bytes, method_node, invocation_types: Set[str], lang: str) -> List[Tuple[str, Optional[str], Optional[int]]]:
        out: List[Tuple[str, Optional[str], Optional[int]]] = []
        var_types = self._infer_var_types(src, method_node, lang)
        stack = [method_node]
        while stack:
            n = stack.pop()
            t = getattr(n, "type", "")
            if t in invocation_types:
                if lang == "java":
                    name_node = getattr(n, "child_by_field_name", lambda _k: None)("name")
                    callee_name = self._node_text(src, name_node).strip() if name_node else ""
                    obj_node = getattr(n, "child_by_field_name", lambda _k: None)("object")
                    qualifier = self._node_text(src, obj_node).strip() if obj_node else None
                    if qualifier:
                        q = qualifier.split(".")[-1].strip()
                        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", q) and q in var_types:
                            qualifier = var_types.get(q)
                    arg_count = None
                    args_node = getattr(n, "child_by_field_name", lambda _k: None)("arguments")
                    if args_node:
                        arg_count = sum(1 for c in (getattr(args_node, "named_children", []) or []) if getattr(c, "type", "") != ",")
                    if callee_name:
                        out.append((callee_name, qualifier, arg_count))
                else:
                    callee_name = ""
                    qualifier = None
                    arg_count = None
                    callee_node = getattr(n, "child_by_field_name", lambda _k: None)("callee")
                    if callee_node:
                        callee_name = self._node_text(src, callee_node).strip()
                    args_node = getattr(n, "child_by_field_name", lambda _k: None)("arguments")
                    if args_node:
                        arg_count = sum(1 for c in (getattr(args_node, "named_children", []) or []) if getattr(c, "type", "") != ",")
                    if not callee_name:
                        ids = []
                        for c0 in getattr(n, "named_children", []) or []:
                            ct = getattr(c0, "type", "")
                            if ct in {"simple_identifier", "identifier"}:
                                ids.append(self._node_text(src, c0).strip())
                        if ids:
                            callee_name = ids[-1]
                    if callee_name and "." in callee_name and not qualifier:
                        parts = [p for p in callee_name.split(".") if p]
                        if len(parts) >= 2:
                            qualifier = ".".join(parts[:-1])
                            callee_name = parts[-1]
                    if qualifier:
                        q = qualifier.split(".")[-1].strip()
                        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", q) and q in var_types:
                            qualifier = var_types.get(q)
                    if callee_name:
                        out.append((callee_name, qualifier, arg_count))

            for c in getattr(n, "named_children", []) or []:
                stack.append(c)
        return out

    def _resolve_target(
        self,
        candidates: List[MethodNode],
        caller: MethodNode,
        callee_name: str,
        qualifier: Optional[str],
        arg_count: Optional[int],
        imports_map: Optional[Dict[str, str]],
    ) -> Tuple[Optional[MethodNode], str, bool]:
        if not candidates:
            return None, "", False

        pool: List[MethodNode] = candidates[:]
        reason = "fallback_first"

        if qualifier:
            q = qualifier.split(".")[-1].strip()
            if q == "this":
                q = caller.class_name.split("$")[-1]
            if q == "super":
                parent_set = self.class_parents.get(caller.class_name.split("$")[-1], set())
                if parent_set:
                    narrowed = [c for c in pool if c.class_name.split("$")[-1] in parent_set]
                    if narrowed:
                        if len(narrowed) < len(pool):
                            reason = "super_class"
                        pool = narrowed
            if q and q != "super":
                narrowed = [c for c in pool if c.class_name.split("$")[-1] == q]
                if narrowed:
                    if len(narrowed) < len(pool):
                        reason = "qualified"
                    pool = narrowed
                elif imports_map and q in imports_map:
                    full = imports_map.get(q) or ""
                    pkg = full.rsplit(".", 1)[0] if "." in full else ""
                    cls = full.split(".")[-1]
                    narrowed = [c for c in pool if c.class_name.split("$")[-1] == cls and (not pkg or c.package_name == pkg)]
                    if narrowed:
                        if len(narrowed) < len(pool):
                            reason = "qualified_import"
                        pool = narrowed
                else:
                    descendants = self._collect_descendants(q)
                    if descendants:
                        narrowed = [c for c in pool if c.class_name.split("$")[-1] in descendants]
                        if narrowed:
                            if len(narrowed) < len(pool):
                                reason = "qualified_subtype"
                            pool = narrowed

        if arg_count is not None:
            by_arity = [c for c in pool if self._signature_param_count(getattr(c, "signature", "") or "") == arg_count]
            if by_arity:
                if len(by_arity) < len(pool):
                    reason = "arg_count"
                pool = by_arity

        same_class = [c for c in pool if c.class_name == caller.class_name and c.package_name == caller.package_name]
        if same_class:
            if len(same_class) < len(pool):
                reason = "same_class"
            pool = same_class

        same_pkg = [c for c in pool if c.package_name == caller.package_name]
        if same_pkg:
            if len(same_pkg) < len(pool):
                reason = "same_package"
            pool = same_pkg

        ambiguous = len(pool) > 1
        pool.sort(key=lambda x: (x.package_name, x.class_name, x.start_line, x.signature))
        return pool[0] if pool else None, reason, ambiguous

    def _signature_param_count(self, sig: str) -> Optional[int]:
        if not sig:
            return None
        m = re.search(r"\((.*)\)", sig)
        if not m:
            return None
        inside = (m.group(1) or "").strip()
        if not inside:
            return 0
        depth_angle = 0
        depth_paren = 0
        depth_brack = 0
        count = 1
        for ch in inside:
            if ch == "<":
                depth_angle += 1
            elif ch == ">":
                depth_angle = max(0, depth_angle - 1)
            elif ch == "(":
                depth_paren += 1
            elif ch == ")":
                depth_paren = max(0, depth_paren - 1)
            elif ch == "[":
                depth_brack += 1
            elif ch == "]":
                depth_brack = max(0, depth_brack - 1)
            elif ch == "," and depth_angle == 0 and depth_paren == 0 and depth_brack == 0:
                count += 1
        return count
