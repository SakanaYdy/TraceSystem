import os
import re
import xml.etree.ElementTree as ET
from typing import List, Dict, Tuple, Optional, Set
from analyzer.tracer import Tracer
from analyzer.llm_client import LLMClient

from analyzer.path_ranker import PathRanker

class IntentAnalyzer:
    def __init__(self, tracer: Tracer, project_root: Optional[str] = None):
        self.tracer = tracer
        self.llm_client = LLMClient()
        self.call_graph = tracer.call_graph
        self.project_root = os.path.abspath(project_root) if project_root else None
        
        # M9: Initialize PathRanker with Call Graph Nodes
        # self.call_graph.nodes is assumed to be Dict[str, MethodNode]
        # PathRanker expects Dict[str, Dict] (node properties)
        # We need to adapt it.
        cg_nodes_dict = {}
        for nid, node in self.call_graph.nodes.items():
            # Convert MethodNode to Dict if it's an object
            if hasattr(node, '__dict__'):
                cg_nodes_dict[nid] = node.__dict__
            else:
                cg_nodes_dict[nid] = node # Assume it's already dict
        self.path_ranker = PathRanker(cg_nodes_dict)

        self._file_text_cache: Dict[str, str] = {}
        self._strings_cache: Optional[Dict[str, Dict[str, str]]] = None

    def analyze_intents(self, entry_points: List[str]) -> Dict[str, str]:
        """
        Analyzes the intent of given entry points.
        Returns map: entry_point -> intent_description
        """
        results = {}
        
        # Limit to 3 entry points for MVP to save API tokens and time
        for ep in entry_points[:3]:
            print(f"    - Analyzing intent for: {ep}")
            
            # 1. Get Forward Trace (Increased depth for better context)
            trace_res = self.tracer.trace_execution(ep, depth=8)
            paths = trace_res.get('execution_paths', [])
            
            if not paths:
                results[ep] = "No execution path found (Empty method?)"
                continue
                
            # 2. Construct Prompt Context
            # Filter and format paths
            formatted_paths = []
            for p in paths[:10]: # Analyze top 10 paths
                # Basic filtering: simplify standard android/java calls to reduce token usage and noise
                # But keep them if they are key lifecycle or component interactions
                # For now, we pass the full path but maybe we can clean it up in the prompt or here.
                # Let's keep it simple: pass the raw paths but ensure we have enough depth.
                formatted_paths.append(p)

            trace_context = "\n".join(formatted_paths)
            
            # 3. Call LLM
            explanation = self.llm_client.generate_explanation(trace_context)
            results[ep] = explanation
            
        return results

    def analyze_intent_query(
        self,
        query: str,
        initial_anchors: Optional[List[str]] = None,
        ui_text_hits: Optional[List[Dict]] = None,
        strict_anchors: bool = False,
        anchor_limit: int = 5,
        enable_llm: bool = True,
    ) -> Dict:
        def _resolve_existing_method(m: str) -> str:
            if not m:
                return ""
            m = str(m).strip()
            if m in self.call_graph.nodes:
                return m
            suffix = "." + m.split(".")[-1]
            candidates = [n for n in self.call_graph.nodes.keys() if n.endswith(suffix)]
            if not candidates:
                return ""
            if len(candidates) == 1:
                return candidates[0]
            prefix = m.rsplit(".", 1)[0]
            for c in candidates:
                if prefix and prefix in c:
                    return c
            return sorted(candidates)[0]

        terms = self._expand_query_terms(query)

        merged_ui_hits: List[Dict] = []
        seen_ui: Set[Tuple[str, str, str, str]] = set()

        def _add_ui(items: List[Dict]):
            for h in items or []:
                t = str(h.get("type", "") or "")
                n = str(h.get("name", "") or "")
                v = str(h.get("value", "") or "")
                fp = str(h.get("file_path", "") or "")
                k = (t, n, v, fp)
                if k in seen_ui:
                    continue
                seen_ui.add(k)
                merged_ui_hits.append({
                    "type": t,
                    "name": n,
                    "value": v,
                    "file_path": fp,
                })

        _add_ui(ui_text_hits or [])
        _add_ui(self._find_ui_text_hits(terms))

        anchors: List[str] = []
        for a in (initial_anchors or []):
            r = _resolve_existing_method(a)
            if r:
                anchors.append(r)
        if not strict_anchors or not anchors:
            anchors.extend(self._find_anchor_methods(terms, ui_text_hits=merged_ui_hits))

        dedup_anchors: List[str] = []
        seen_anchor: Set[str] = set()
        for a in anchors:
            if a in seen_anchor:
                continue
            seen_anchor.add(a)
            dedup_anchors.append(a)
        anchors = dedup_anchors
        anchor_results = []

        lim = int(anchor_limit or 0)
        if lim <= 0:
            lim = 5
        for anchor in anchors[:lim]:
            upstream_paths = self._find_upstream_paths(anchor, max_paths=3, max_depth=8)
            downstream_paths = self._find_downstream_paths(anchor, max_paths=3, max_depth=10)

            node_labels: Dict[str, Dict] = {}
            self._collect_labels(node_labels, [anchor])
            for p in upstream_paths:
                self._collect_labels(node_labels, p)
            for p in downstream_paths:
                self._collect_labels(node_labels, p)

            path_summaries = self._summarize_paths(
                anchor=anchor,
                upstream_paths=upstream_paths,
                downstream_paths=downstream_paths,
                node_labels=node_labels
            )

            llm_markdown = ""
            if enable_llm:
                llm_input = self._build_llm_input(query, anchor, upstream_paths, downstream_paths)
                llm_markdown = self.llm_client.generate_explanation(llm_input)

            node_evidence: Dict[str, Dict] = {}
            self._collect_evidence(node_evidence, [anchor])
            for p in upstream_paths:
                self._collect_evidence(node_evidence, p)
            for p in downstream_paths:
                self._collect_evidence(node_evidence, p)

            anchor_results.append({
                "anchor": anchor,
                "anchor_location": self._format_location(anchor),
                "anchor_signature": self._format_signature(anchor),
                "upstream_paths": [" -> ".join(p) for p in upstream_paths],
                "downstream_paths": [" -> ".join(p) for p in downstream_paths],
                "upstream_paths_nodes": upstream_paths,
                "downstream_paths_nodes": downstream_paths,
                "node_evidence": node_evidence,
                "node_labels": node_labels,
                "path_summaries": path_summaries,
                "llm_markdown": llm_markdown
            })

        return {
            "query": query,
            "terms": terms,
            "ui_text_hits": merged_ui_hits,
            "anchors": anchor_results
        }

    def _expand_query_terms(self, query: str) -> List[str]:
        q = (query or "").strip().lower()
        terms = []
        for t in q.replace("：", " ").replace(":", " ").replace("，", " ").replace(",", " ").split():
            if t:
                terms.append(t)
        if any(k in q for k in ["登录", "login", "signin", "sign-in", "auth"]):
            terms.extend(["login", "loginactivity", "userservice.login", "signin", "auth", "password", "email", "username"])
        if any(k in q for k in ["注册", "register", "signup", "sign-up"]):
            terms.extend(["register", "registeractivity", "userservice.register", "signup", "user.set"])
        if any(k in q for k in ["任务", "todo", "task"]):
            terms.extend(["task", "add", "create", "update", "delete"])
        uniq = []
        seen = set()
        for t in terms:
            if t not in seen:
                seen.add(t)
                uniq.append(t)
        return uniq

    def _find_anchor_methods(self, terms: List[str], ui_text_hits: Optional[List[Dict]] = None) -> List[str]:
        file_scores = self._build_file_scores(terms, ui_text_hits or [])
        scored: List[Tuple[int, str]] = []
        for full_name, node in self.call_graph.nodes.items():
            hay = full_name.lower()
            score = 0
            matched = False
            for t in terms:
                if t and t in hay:
                    score += 2
                    matched = True
                sig = (node.signature or "").lower()
                if t and t in sig:
                    score += 1
                    matched = True

            if node.file_path:
                score += file_scores.get(node.file_path, 0)

            node_tags = self._classify_node(full_name).get("tags", [])
            if any(tag in node_tags for tag in ["network", "db", "storage"]) and matched:
                score += 2
            if node.name.lower() in ["login", "signin", "register"]:
                if matched:
                    score += 3
            if score > 0:
                scored.append((score, full_name))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [n for _, n in scored]

    def _is_entry_point(self, method_full_name: str) -> bool:
        node = self.call_graph.nodes.get(method_full_name)
        if not node:
            return False
        if node.name in ["onCreate", "onStart", "onResume", "onClick"]:
            return True
        callers = self.call_graph.reverse_edges.get(method_full_name, set())
        return len(callers) == 0

    def _is_sink(self, method_full_name: str) -> bool:
        info = self._classify_node(method_full_name)
        tags = info.get("tags", []) or []
        if any(t in tags for t in ["network", "db", "storage", "ui_writeback", "ui_navigation", "ui_update"]):
            return True
        s = method_full_name.lower()
        if any(k in s for k in ["database", "sqlite", "dao", "repository", "insert", "update", "delete", "query"]):
            return True
        if any(k in s for k in ["http", "api", "retrofit", "okhttp", "request", "response", "client"]):
            return True
        if any(k in s for k in ["sharedpreferences", "preference", "token", "session"]):
            return True
        return False

    def _find_upstream_paths(self, anchor: str, max_paths: int, max_depth: int) -> List[List[str]]:
        # Use Tracer to find paths, then rank them
        trace_res = self.tracer.trace_impact(anchor, depth=max_depth)
        raw_paths = trace_res.get("raw_paths", [])
        
        # Filter for entry points
        valid_paths = []
        for p in raw_paths:
            # trace_impact returns [anchor, ..., caller] (reverse trace?)
            # Tracer.trace_impact returns [current, ..., root] logic:
            # queue = [(target, [target])] -> new_path = path + [caller]
            # So path is [target, caller1, caller2, ..., root]
            # But the requirement usually is [root, ..., anchor].
            # Let's check Tracer logic:
            # impact_paths.append(" <- ".join(path))
            # So path[0] is target/anchor. path[-1] is root.
            # We want [root, ..., anchor].
            ordered_p = list(reversed(p))
            if self._is_entry_point(ordered_p[0]):
                valid_paths.append(ordered_p)
        
        if not valid_paths:
            return []

        # Rank paths
        # Query terms are not easily available here without passing them down.
        # For now, rank by structural importance.
        ranked = self.path_ranker.rank_paths(valid_paths)
        return [r["path"] for r in ranked[:max_paths]]

    def _find_downstream_paths(self, anchor: str, max_paths: int, max_depth: int) -> List[List[str]]:
        # Use Tracer
        trace_res = self.tracer.trace_execution(anchor, depth=max_depth)
        raw_paths = trace_res.get("raw_paths", [])
        
        # Filter for sinks
        valid_paths = []
        for p in raw_paths:
            # trace_execution path: [start, callee1, callee2...]
            if self._is_sink(p[-1]):
                valid_paths.append(p)
        
        if not valid_paths:
            # If no sink reached, maybe return the longest paths or just top ranked
            # For now, let's keep all and let ranker decide
            valid_paths = raw_paths

        ranked = self.path_ranker.rank_paths(valid_paths)
        return [r["path"] for r in ranked[:max_paths]]

    def _format_location(self, method_full_name: str) -> str:
        node = self.call_graph.nodes.get(method_full_name)
        if not node or not node.file_path or not node.start_line:
            return ""
        return f"{node.file_path}:{node.start_line}"

    def _format_signature(self, method_full_name: str) -> str:
        node = self.call_graph.nodes.get(method_full_name)
        if not node or not node.signature:
            return ""
        return node.signature

    def _collect_evidence(self, evidence: Dict[str, Dict], nodes: List[str]):
        for n in nodes:
            if n in evidence:
                continue
            node = self.call_graph.nodes.get(n)
            if not node:
                evidence[n] = {
                    "file_path": "",
                    "start_line": 0,
                    "end_line": 0,
                    "signature": ""
                }
                continue
            evidence[n] = {
                "file_path": node.file_path,
                "start_line": node.start_line,
                "end_line": node.end_line,
                "signature": node.signature
            }

    def _collect_labels(self, labels: Dict[str, Dict], nodes: List[str]):
        for n in nodes:
            if n in labels:
                continue
            labels[n] = self._classify_node(n)

    def _build_llm_input(self, query: str, anchor: str, upstream_paths: List[List[str]], downstream_paths: List[List[str]]) -> str:
        def _fmt_path(p: List[str]) -> str:
            parts = []
            for m in p:
                info = self._classify_node(m)
                layer = info.get("layer", "")
                tags = ",".join(info.get("tags", []) or [])
                if tags:
                    parts.append(f"{m} [{layer}|{tags}]")
                else:
                    parts.append(f"{m} [{layer}]")
            return " -> ".join(parts)

        up = "\n".join([_fmt_path(p) for p in upstream_paths]) if upstream_paths else "(无)"
        down = "\n".join([_fmt_path(p) for p in downstream_paths]) if downstream_paths else "(无)"
        anchor_loc = self._format_location(anchor)
        return (
            f"需求：{query}\n"
            f"锚点：{anchor} ({anchor_loc})\n\n"
            f"上游触发链（标注层级/标签）：\n{up}\n\n"
            f"下游执行链（标注层级/标签）：\n{down}\n"
        )

    def _classify_node(self, method_full_name: str) -> Dict:
        node = self.call_graph.nodes.get(method_full_name)
        if not node:
            return {"layer": "Unknown", "tags": [], "reason": "node_missing"}

        cls = (node.class_name or "")
        pkg = (node.package_name or "")
        name = (node.name or "")
        sig = (node.signature or "")

        cls_l = cls.lower()
        pkg_l = pkg.lower()
        name_l = name.lower()
        sig_l = sig.lower()

        tags: List[str] = []
        layer = "Business"
        reason = "default"

        if cls.endswith("Activity") or cls.endswith("Fragment") or cls.endswith("Dialog") or "activity" in cls_l or "fragment" in cls_l:
            layer = "UI"
            reason = "class_ui"
        if cls.endswith("ViewModel") or "viewmodel" in cls_l or ".viewmodel" in pkg_l:
            layer = "ViewModel"
            reason = "class_viewmodel"
        if any(x in cls_l for x in ["presenter", "controller"]) or any(x in pkg_l for x in [".presenter", ".controller"]):
            layer = "UI"
            reason = "class_presenter_controller"
        if any(x in cls_l for x in ["usecase", "interactor"]) or any(x in pkg_l for x in [".domain", ".usecase"]):
            layer = "Domain"
            reason = "class_domain"
        if any(x in cls_l for x in ["repository", "datasource"]) or ".repository" in pkg_l:
            layer = "Repository"
            reason = "class_repository"

        if name in ["onCreate", "onStart", "onResume", "onClick", "onItemClick"] or name_l.startswith("on"):
            tags.append("ui_event")
            if layer == "Business":
                layer = "UI"
                reason = "method_ui_event"

        if any(k in sig_l for k in ["@get", "@post", "@put", "@delete", "retrofit", "okhttp", "httpurlconnection", "call<", "suspend fun"]):
            tags.append("network")
            layer = "Data"
            reason = "signature_network"
        if any(k in method_full_name.lower() for k in ["retrofit", "okhttp", "http", ".api.", "apiservice"]):
            if "network" not in tags:
                tags.append("network")
                layer = "Data"
                reason = "name_network"

        if any(k in sig_l for k in ["room", "sqlite", "cursor", "contentresolver", "dao"]) or any(k in method_full_name.lower() for k in [".dao.", "sqlite", "room", "database"]):
            tags.append("db")
            layer = "Data"
            reason = "signature_db"

        if any(k in sig_l for k in ["sharedpreferences", "datastore", "mmkv"]) or any(k in method_full_name.lower() for k in ["sharedpreferences", "preference", "token", "session"]):
            tags.append("storage")
            layer = "Data"
            reason = "signature_storage"

        if any(k in name_l for k in ["settext", "notifydatasetchanged", "postvalue", "setvalue", "show", "render", "updateui"]):
            tags.append("ui_update")
        if any(k in name_l for k in ["startactivity", "navigate", "nav", "finish"]):
            tags.append("ui_navigation")

        if any(k in tags for k in ["ui_update", "ui_navigation"]) and layer == "UI":
            tags.append("ui_writeback")

        if "auth" in method_full_name.lower() or "token" in method_full_name.lower() or "password" in method_full_name.lower():
            tags.append("auth")

        dedup: List[str] = []
        seen: Set[str] = set()
        for t in tags:
            if t not in seen:
                seen.add(t)
                dedup.append(t)
        return {"layer": layer, "tags": dedup, "reason": reason}

    def _summarize_paths(
        self,
        anchor: str,
        upstream_paths: List[List[str]],
        downstream_paths: List[List[str]],
        node_labels: Dict[str, Dict]
    ) -> Dict:
        def _first_by_tag(path: List[str], tag: str) -> Optional[str]:
            for m in path:
                info = node_labels.get(m) or {}
                tags = info.get("tags", []) or []
                if tag in tags:
                    return m
            return None

        def _segment(path: List[str]) -> List[Dict[str, List[str]]]:
            segments: List[Dict[str, List[str]]] = []
            cur_layer = None
            cur_nodes: List[str] = []
            for m in path:
                info = node_labels.get(m) or {}
                layer = info.get("layer", "Unknown")
                if cur_layer is None:
                    cur_layer = layer
                    cur_nodes = [m]
                    continue
                if layer != cur_layer:
                    segments.append({"layer": cur_layer, "nodes": cur_nodes})
                    cur_layer = layer
                    cur_nodes = [m]
                else:
                    cur_nodes.append(m)
            if cur_layer is not None:
                segments.append({"layer": cur_layer, "nodes": cur_nodes})
            return segments

        summaries: Dict[str, List[Dict]] = {"upstream": [], "downstream": []}
        for p in upstream_paths:
            summaries["upstream"].append({
                "entry": p[0] if p else "",
                "segments": _segment(p),
                "ui_event": _first_by_tag(p, "ui_event")
            })
        for p in downstream_paths:
            summaries["downstream"].append({
                "exit": p[-1] if p else "",
                "segments": _segment(p),
                "network": _first_by_tag(p, "network"),
                "db": _first_by_tag(p, "db"),
                "storage": _first_by_tag(p, "storage"),
                "writeback": _first_by_tag(p, "ui_writeback") or _first_by_tag(p, "ui_update") or _first_by_tag(p, "ui_navigation")
            })
        return summaries

    def _get_file_text(self, file_path: str) -> str:
        if file_path in self._file_text_cache:
            return self._file_text_cache[file_path]
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                s = f.read().lower()
        except Exception:
            s = ""
        self._file_text_cache[file_path] = s
        return s

    def _build_file_scores(self, terms: List[str], ui_text_hits: List[Dict]) -> Dict[str, int]:
        if not terms:
            return {}

        string_keys: Set[str] = set()
        for hit in ui_text_hits:
            if hit.get("type") == "string" and hit.get("name"):
                string_keys.add(str(hit.get("name")))

        unique_files: Set[str] = set()
        for node in self.call_graph.nodes.values():
            if node.file_path:
                unique_files.add(node.file_path)

        scores: Dict[str, int] = {}
        for fp in unique_files:
            text = self._get_file_text(fp)
            score = 0
            for t in terms:
                if t and t in text:
                    score += 1
            for k in string_keys:
                if k and k.lower() in text and ("r.string." + k.lower()) in text:
                    score += 2
            if score:
                scores[fp] = score
        return scores

    def _load_strings(self) -> Dict[str, Dict[str, str]]:
        if self._strings_cache is not None:
            return self._strings_cache
        out: Dict[str, Dict[str, str]] = {}
        if not self.project_root:
            self._strings_cache = out
            return out

        try:
            for root, _, files in os.walk(self.project_root):
                base = os.path.basename(root).lower()
                if base.startswith("values") and any(f.endswith(".xml") for f in files):
                    for fn in files:
                        if not fn.endswith(".xml"):
                            continue
                        fp = os.path.join(root, fn)
                        if os.path.basename(fp).lower() != "strings.xml":
                            continue
                        try:
                            tree = ET.parse(fp)
                            r = tree.getroot()
                            for elem in r.findall("string"):
                                name = elem.get("name")
                                value = (elem.text or "").strip()
                                if name:
                                    out[name] = {"value": value, "file_path": fp}
                        except Exception:
                            continue
        except Exception:
            out = {}

        self._strings_cache = out
        return out

    def _find_ui_text_hits(self, terms: List[str]) -> List[Dict]:
        if not self.project_root or not terms:
            return []
        hits: List[Dict] = []
        strings = self._load_strings()
        if strings:
            for name, meta in strings.items():
                name_l = name.lower()
                val_l = (meta.get("value") or "").lower()
                for t in terms:
                    if not t:
                        continue
                    if t in name_l or (t in val_l and val_l):
                        hits.append({
                            "type": "string",
                            "name": name,
                            "value": meta.get("value", ""),
                            "file_path": meta.get("file_path", "")
                        })
                        break

        direct_terms = [t for t in terms if t and any(c >= "\u4e00" for c in t)]
        if direct_terms:
            res_root = os.path.join(self.project_root, "app", "src", "main", "res")
            if os.path.exists(res_root):
                for root, _, files in os.walk(res_root):
                    for fn in files:
                        if not fn.endswith(".xml"):
                            continue
                        fp = os.path.join(root, fn)
                        if "layout" not in os.path.basename(root).lower():
                            continue
                        try:
                            txt = self._get_file_text(fp)
                            for t in direct_terms:
                                if t in txt:
                                    hits.append({"type": "layout", "name": "", "value": t, "file_path": fp})
                                    break
                        except Exception:
                            continue
        return hits[:30]
