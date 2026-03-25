import argparse
import os
import json
import dataclasses
import hashlib
import uuid
from datetime import datetime
from analyzer.project_parser import ProjectParser
from analyzer.static_analyzer import StaticAnalyzer
from analyzer.risk_model import RiskModel
from analyzer.call_graph_builder import CallGraphBuilder
from analyzer.tracer import Tracer
from analyzer.bug_localizer import BugLocalizer
from analyzer.intent_analyzer import IntentAnalyzer
from analyzer.feature_discovery import FeatureDiscoverer
from analyzer.parser_registry import ParserRegistry
from analyzer.ast_normalizer import normalize_nodes
from analyzer.cpg_builder import build_cpg
from analyzer.ir_store import write_ir_outputs
from models.data_models import ProjectAnalysis, AndroidModule, AndroidComponent
from visualization.intent_chain_viz import write_intent_query_viz

# Helper to convert dataclasses to JSON
from typing import Dict, List, Optional, Tuple, Any

def _now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def _md_escape_cell(s: str) -> str:
    if s is None:
        return ""
    return str(s).replace("|", "\\|").replace("\n", " ").strip()

def _shorten(s: str, limit: int = 160) -> str:
    if not s:
        return ""
    s = str(s).strip()
    if len(s) <= limit:
        return s
    return s[:limit] + "..."

def _file_uri(file_path: str, line: Optional[int] = None) -> str:
    if not file_path:
        return ""
    p = str(file_path).replace("\\", "/")
    if re.match(r"^[a-zA-Z]:/", p):
        p = "file:///" + p
    else:
        p = "file://" + p
    p = p.replace(" ", "%20")
    if line and line > 0:
        return f"{p}#L{line}"
    return p

def _link_file(file_path: str, line: Optional[int] = None, text: Optional[str] = None) -> str:
    uri = _file_uri(file_path, line=line)
    if not uri:
        return ""
    label = text if text is not None else (f"{file_path}:{line}" if line else file_path)
    return f"[{_md_escape_cell(label)}]({uri})"

def _method_display(method_full_name: str) -> str:
    if not method_full_name:
        return ""
    parts = method_full_name.split(".")
    if len(parts) >= 2:
        return parts[-2] + "." + parts[-1]
    return method_full_name

def _method_link(call_graph, method_full_name: str, prefer_short: bool = True) -> str:
    if not method_full_name:
        return ""
    text = _method_display(method_full_name) if prefer_short else method_full_name
    node = getattr(call_graph, "nodes", {}).get(method_full_name) if call_graph else None
    if node and getattr(node, "file_path", "") and getattr(node, "start_line", 0):
        return f"[{_md_escape_cell(text)}]({_file_uri(node.file_path, node.start_line)})"
    return f"`{_md_escape_cell(text)}`"

def _resolve_method_ref(call_graph, ref: str) -> str:
    m = (ref or "").strip()
    if not m or not call_graph:
        return m
    nodes = getattr(call_graph, "nodes", {}) or {}
    if m in nodes:
        return m
    direct = [k for k in nodes.keys() if k.split("#", 1)[0] == m]
    if direct:
        return sorted(direct)[0]
    cls_method = m.rsplit(".", 1)
    if len(cls_method) == 2:
        cls_part, method_part = cls_method
        method_part = method_part.split("#", 1)[0]
        candidates = [
            k for k in nodes.keys()
            if k.split("#", 1)[0].endswith("." + method_part) and (("." + cls_part + ".") in (k.split("#", 1)[0] + "."))
        ]
        if candidates:
            return sorted(candidates)[0]
    return m

def _strip_markdown_fence(s: str) -> str:
    if not s:
        return ""
    t = s.strip()
    if t.startswith("```"):
        lines = t.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        return "\n".join(lines).strip()
    return t

def _normalize_heading_levels(markdown: str, base_level: int) -> str:
    if not markdown:
        return ""
    base_level = max(1, min(6, int(base_level)))
    out_lines: List[str] = []
    heading_re = re.compile(r"^(#{1,6})\s+")
    shift = base_level - 1
    for line in markdown.splitlines():
        m = heading_re.match(line)
        if m:
            level = len(m.group(1))
            new_level = min(6, level + shift)
            out_lines.append("#" * new_level + line[m.end(1):])
        else:
            out_lines.append(line)
    return "\n".join(out_lines).strip()

import re

def main():
    parser = argparse.ArgumentParser(description='Android Legacy System Agent - V1')
    parser.add_argument('--target', required=True, help='Path to the Android project root')
    parser.add_argument('--output', required=True, help='Path to output directory')
    parser.add_argument('--trace', help='Method full name to trace (Impact Analysis)', default=None)
    parser.add_argument('--bug_report', help='Method full name where crash occurred (V3)', default=None)
    parser.add_argument('--stacktrace_file', default=None, help='Path to a stacktrace text file (V3)')
    parser.add_argument('--stacktrace_text', default=None, help='Raw stacktrace text (V3)')
    parser.add_argument('--no_git_evidence', action='store_true', help='Disable Git evidence for V3')
    parser.add_argument('--git_commit_limit', type=int, default=100, help='Max git commits to scan per file (V3)')
    parser.add_argument('--discover_features', action='store_true', help='Discover user-visible features (V0)')
    parser.add_argument('--feature', default=None, help='Analyze a specific feature by name (V4)')
    parser.add_argument('--bundle_feature_chains', action='store_true', help='Bundle feature chains for all discovered features (V4)')
    parser.add_argument('--bundle_feature_chains_llm', action='store_true', help='Enable LLM analysis when bundling feature chains (V4)')
    parser.add_argument('--intent', action='store_true', help='Analyze intent of entry points (V4)')
    parser.add_argument('--intent_query', default=None, help='Analyze intent chain for a specific requirement (V4)')
    args = parser.parse_args()

    project_path = os.path.abspath(args.target)
    output_path = os.path.abspath(args.output)
    run_id = uuid.uuid4().hex
    schema_version = "v2"
    
    if not os.path.exists(project_path):
        print(f"Error: Target path {project_path} does not exist.")
        return

    if not os.path.exists(output_path):
        os.makedirs(output_path)

    print(f"Starting analysis on: {project_path}")
    
    # 1. Project Parsing
    print("Phase 1: Parsing Project Structure...")
    project_parser = ProjectParser(project_path)
    modules = project_parser.parse_modules()
    
    project_analysis = ProjectAnalysis(project_path=project_path)
    for m in modules:
        project_analysis.add_module(m)
        print(f"  - Found module: {m.name} with {len(m.components)} components")

    print("Phase 1.5: Building Normalized AST & CPG...")
    registry = ParserRegistry()
    raw_nodes, parse_report = registry.parse_project(project_path)
    normalized_nodes = normalize_nodes(raw_nodes)
    cpg_nodes, cpg_edges = build_cpg(normalized_nodes)
    write_ir_outputs(output_path, normalized_nodes, parse_report, cpg_nodes, cpg_edges, run_id, schema_version)

    # 2. Static Analysis
    print("Phase 2: Static Analysis...")
    static_analyzer = StaticAnalyzer()
    for m in modules:
        static_analyzer.analyze_module(m)

    # 3. Risk Modeling
    print("Phase 3: Risk Modeling...")
    risk_model = RiskModel()
    risk_model.evaluate(project_analysis)

    # 3.5 Call Graph & Tracing (V2)
    print("Phase 3.5: Building Call Graph (V2)...")
    cg_builder = CallGraphBuilder()
    call_graph = cg_builder.build(modules)
    project_analysis.call_graph = call_graph

    call_graph_edges = []
    for caller, callees in call_graph.edges.items():
        for callee in callees:
            call_graph_edges.append({
                "caller": caller,
                "callee": callee,
                "confidence": 0.5,
                "evidence": "heuristic",
            })
    with open(os.path.join(output_path, "call_graph_edges_v2.json"), "w", encoding="utf-8") as f:
        json.dump({
            "schema_version": schema_version,
            "run_id": run_id,
            "edges": call_graph_edges
        }, f, indent=2, ensure_ascii=False)
    
    tracer = Tracer(call_graph)
    trace_results = {}
    feature_catalog = None
    selected_feature = None

    if args.discover_features or args.feature or args.bundle_feature_chains:
        print("Phase 3.55: Discovering Features (V0)...")
        discoverer = FeatureDiscoverer(project_root=project_path, modules=modules, call_graph=call_graph)
        feature_catalog = discoverer.discover()
        paths = discoverer.write_reports(feature_catalog, output_path)
        print(f"  - Feature catalog saved to {paths.get('json','')}")
        print(f"  - Feature catalog saved to {paths.get('md','')}")
        if paths.get("story"):
            print(f"  - User scenarios saved to {paths.get('story','')}")

        if args.feature:
            feats = feature_catalog.get("features", []) if feature_catalog else []
            q = str(args.feature or "").strip().lower()
            candidates = [f for f in feats if q and q in str(f.get("name", "")).lower()]
            if not candidates and q:
                def _anchor_blob(it: Dict) -> str:
                    return " ".join([str(a or "").lower() for a in (it.get("anchors", []) or [])])

                if any(k in q for k in ["登录", "login", "signin", "sign-in", "auth"]):
                    candidates = [f for f in feats if ".login" in _anchor_blob(f) or "userservice.login" in _anchor_blob(f)]
                elif any(k in q for k in ["注册", "register", "signup", "sign-up"]):
                    candidates = [f for f in feats if ".register" in _anchor_blob(f) or "userservice.register" in _anchor_blob(f)]
            if not candidates:
                candidates = feats
            if candidates:
                candidates.sort(key=lambda x: (str(x.get("name", "")) != str(args.feature or ""), len(str(x.get("name", "")))))
                selected_feature = candidates[0]
    
    # V3: Bug Localization
    bug_candidates = []
    stacktrace_summary = None
    if args.bug_report:
        crash_method = _resolve_method_ref(call_graph, args.bug_report)
        print(f"Phase 3.6: Localizing Bug (V3) for crash at: {crash_method}...")
        localizer = BugLocalizer(tracer, project_root=project_path)
        bug_candidates = localizer.localize(
            crash_method,
            stack_methods=[],
            enable_git_evidence=(not args.no_git_evidence),
            git_commit_limit=args.git_commit_limit
        )
        print(f"  - Found {len(bug_candidates)} candidate causes.")
    elif args.stacktrace_file or args.stacktrace_text:
        print("Phase 3.6: Localizing Bug (V3) from StackTrace...")
        localizer = BugLocalizer(tracer, project_root=project_path)
        raw = ""
        if args.stacktrace_text:
            raw = args.stacktrace_text
        elif args.stacktrace_file and os.path.exists(args.stacktrace_file):
            try:
                with open(args.stacktrace_file, "r", encoding="utf-8", errors="ignore") as f:
                    raw = f.read()
            except Exception:
                raw = ""
        stack_methods = localizer.parse_stacktrace(raw)
        crash_method = stack_methods[0] if stack_methods else ""
        if crash_method:
            bug_candidates = localizer.localize(
                crash_method,
                stack_methods=stack_methods,
                enable_git_evidence=(not args.no_git_evidence),
                git_commit_limit=args.git_commit_limit
            )
        stacktrace_summary = {
            "crash_method": crash_method,
            "stack_methods": stack_methods,
            "stacktrace_file": args.stacktrace_file or ""
        }
        print(f"  - Parsed {len(stack_methods)} stack methods, crash: {crash_method}")
        print(f"  - Found {len(bug_candidates)} candidate causes.")

    # V4: Intent Analysis
    intent_results = {}
    if args.intent:
        print("Phase 3.7: Analyzing Intents (V4)...")
        intent_analyzer = IntentAnalyzer(tracer, project_root=project_path)
        # Find entry points first
        entry_points = tracer.find_entry_points()
        print(f"  - Found {len(entry_points)} entry points, analyzing top 3...")
        intent_results = intent_analyzer.analyze_intents(entry_points)

    intent_query_result = None
    if args.intent_query or args.feature:
        query = args.intent_query or (selected_feature.get("name") if selected_feature else args.feature)
        print(f"Phase 3.8: Analyzing Intent Chain (V4) for query: {query}...")
        intent_analyzer = IntentAnalyzer(tracer, project_root=project_path)

        initial_anchors = []
        ui_text_hits = None
        if selected_feature:
            initial_anchors = selected_feature.get("anchors", []) or []
            feat_name = str(selected_feature.get("name", "") or "").strip().lower()
            if initial_anchors and feat_name:
                method_names = [((a.split(".")[-1].split("#", 1)[0]).strip().lower() if a else "") for a in initial_anchors]
                if any(k in feat_name for k in ["登录", "login", "signin"]):
                    filtered = [a for a, m in zip(initial_anchors, method_names) if m in {"login", "signin"}]
                    if filtered:
                        initial_anchors = filtered
                elif any(k in feat_name for k in ["注册", "register", "signup"]):
                    filtered = [a for a, m in zip(initial_anchors, method_names) if m in {"register", "signup"}]
                    if filtered:
                        initial_anchors = filtered
                elif any(k in feat_name for k in ["退出", "logout", "signout"]):
                    filtered = [a for a, m in zip(initial_anchors, method_names) if m in {"logout", "signout"}]
                    if filtered:
                        initial_anchors = filtered
            ui = selected_feature.get("ui_evidence", {}) or {}
            ui_text_hits = [{
                "type": "layout",
                "name": ui.get("view_id", "") or "",
                "value": ui.get("text", "") or "",
                "file_path": ui.get("layout_file", "") or "",
            }]

        intent_query_result = intent_analyzer.analyze_intent_query(
            str(query or ""),
            initial_anchors=initial_anchors,
            ui_text_hits=ui_text_hits,
        )

    if args.trace:
        trace_target = _resolve_method_ref(call_graph, args.trace)
        print(f"  - Tracing impact for: {trace_target}")
        trace_results = tracer.trace_impact(trace_target)
    elif not args.bug_report and not args.intent and not args.intent_query and not args.stacktrace_file and not args.stacktrace_text and not args.bundle_feature_chains:
        # Auto-trace entry points if no specific target
        print("  - No specific task specified, running default V2 trace...")
        entry_points = tracer.find_entry_points()
        print(f"  - Found {len(entry_points)} potential entry points.")
        # Trace first 5 entry points forward
        for ep in entry_points[:5]:
            res = tracer.trace_execution(ep)
            trace_results[ep] = res

    # 4. Generate Reports
    print("Phase 4: Generating Reports...")
    
    # JSON Output
    json_path = os.path.join(output_path, 'project_structure.json')
    # Use default=lambda o: ... to handle sets in JSON
    def set_default(obj):
        if isinstance(obj, set):
            try:
                return sorted(list(obj))
            except Exception:
                return list(obj)
        if dataclasses.is_dataclass(obj):
            return dataclasses.asdict(obj)
        return str(obj)

    payload = {
        "schema_version": schema_version,
        "run_id": run_id,
        "project_analysis": project_analysis,
    }
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(payload, f, default=set_default, indent=2, ensure_ascii=False, sort_keys=True)
    print(f"  - JSON report saved to {json_path}")

    # Markdown Report
    md_path = os.path.join(output_path, 'risk_report.md')
    generate_markdown_report(project_analysis, md_path)
    print(f"  - Markdown report saved to {md_path}")
    
    # Trace Report
    trace_path = os.path.join(output_path, 'trace_report.md')
    generate_trace_report(trace_results, bug_candidates, trace_path, call_graph=call_graph, stacktrace_summary=stacktrace_summary)
    print(f"  - Trace & Bug report saved to {trace_path}")

    # Intent Report (V4) - Separate file
    if intent_results:
        intent_path = os.path.join(output_path, 'intent_report.md')
        generate_intent_report(intent_results, intent_path, call_graph=call_graph)
        print(f"  - Intent Analysis report saved to {intent_path}")
    
    if intent_query_result:
        if selected_feature:
            feature_dir = os.path.join(output_path, "feature_chains")
            os.makedirs(feature_dir, exist_ok=True)
            feature_id = selected_feature.get("id", "feature")
            feature_name = selected_feature.get("name", "")
            feature_path = os.path.join(feature_dir, f"{feature_id}.md")
            extra = [
                f"- Feature: `{_md_escape_cell(feature_name)}`",
                f"- Screen: `{_md_escape_cell(selected_feature.get('screen',''))}`",
            ]
            ui = selected_feature.get("ui_evidence", {}) or {}
            if ui.get("layout_file"):
                extra.append(f"- UI: {_link_file(ui.get('layout_file',''), None, text=os.path.basename(ui.get('layout_file','')))} / `{_md_escape_cell(ui.get('view_id',''))}` / `{_md_escape_cell(ui.get('text',''))}`")
            generate_intent_query_report(
                intent_query_result,
                feature_path,
                title="# 用户需求链报告 (Feature Chain Report)",
                extra_header_lines=extra,
                call_graph=call_graph,
            )
            print(f"  - Feature Chain report saved to {feature_path}")

            viz_dir = os.path.join(output_path, "visualization", "feature_chains", str(feature_id))
            index = write_intent_query_viz(intent_query_result, viz_dir).get("index", "")
            if index:
                print(f"  - Feature Chain visualization saved to {index}")
        else:
            intent_query_path = os.path.join(output_path, 'intent_query_report.md')
            generate_intent_query_report(intent_query_result, intent_query_path, call_graph=call_graph)
            print(f"  - Intent Chain report saved to {intent_query_path}")
            viz_dir = os.path.join(output_path, "visualization", "intent_query")
            index = write_intent_query_viz(intent_query_result, viz_dir).get("index", "")
            if index:
                print(f"  - Intent Chain visualization saved to {index}")
    
    if args.bundle_feature_chains and feature_catalog:
        bundle_report = os.path.join(output_path, "feature_chains_bundle.md")
        viz_dir = os.path.join(output_path, "visualization")
        os.makedirs(viz_dir, exist_ok=True)
        bundle_viz = os.path.join(viz_dir, "feature_chains_bundle.md")
        generate_feature_chains_bundle(
            feature_catalog=feature_catalog,
            tracer=tracer,
            output_report_path=bundle_report,
            output_viz_path=bundle_viz,
            call_graph=call_graph,
            project_root=project_path,
            enable_llm=bool(args.bundle_feature_chains_llm),
        )
        print(f"  - Feature Chains bundle report saved to {bundle_report}")
        print(f"  - Feature Chains bundle visualization saved to {bundle_viz}")

        full_code_bundle = os.path.join(output_path, "feature_chains_full_code_bundle.md")
        generate_feature_full_code_bundle(
            feature_catalog=feature_catalog,
            tracer=tracer,
            output_path=full_code_bundle,
            call_graph=call_graph,
            project_root=project_path,
        )
        print(f"  - Feature Chains full code bundle saved to {full_code_bundle}")

        index_docs_path = os.path.join(output_path, "feature_chain_index_docs.jsonl")
        generate_feature_chain_index_docs(
            feature_catalog=feature_catalog,
            tracer=tracer,
            output_path=index_docs_path,
            call_graph=call_graph,
            project_root=project_path,
        )
        print(f"  - Feature Chain index docs saved to {index_docs_path}")

    print("Analysis Complete.")


def _bundle_ui_hits(feature: Dict) -> List[Dict]:
    ui = (feature or {}).get("ui_evidence", {}) or {}
    fp = (ui.get("layout_file", "") or "").strip()
    if not fp:
        return []
    return [{
        "type": "layout",
        "name": ui.get("view_id", "") or "",
        "value": ui.get("text", "") or ui.get("hint", "") or ui.get("content_desc", "") or "",
        "file_path": fp,
    }]


def _format_chain_links(call_graph, nodes: List[str]) -> str:
    seq = [n for n in (nodes or []) if n]
    if not seq:
        return "`(空)`"
    return " -> ".join([_method_link(call_graph, m, prefer_short=True) for m in seq])


def _safe_mermaid_id(raw: str) -> str:
    t = (raw or "").strip()
    if not t:
        return "id_" + hashlib.md5(b"unknown").hexdigest()[:10]
    return "id_" + hashlib.md5(t.encode("utf-8")).hexdigest()[:10]


def _detect_code_lang(file_path: str) -> str:
    ext = os.path.splitext(str(file_path or ""))[1].lower()
    if ext == ".java":
        return "java"
    if ext == ".kt":
        return "kotlin"
    if ext == ".xml":
        return "xml"
    if ext == ".py":
        return "python"
    if ext in {".js", ".jsx"}:
        return "javascript"
    if ext in {".ts", ".tsx"}:
        return "typescript"
    if ext == ".json":
        return "json"
    if ext == ".md":
        return "markdown"
    return "text"


def _read_file_lines_cached(file_path: str, cache: Dict[str, List[str]]) -> List[str]:
    fp = os.path.abspath(str(file_path or ""))
    if not fp:
        return []
    if fp in cache:
        return cache[fp]
    try:
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    except Exception:
        lines = []
    cache[fp] = lines
    return lines


def _extract_method_code_block(node, file_lines_cache: Dict[str, List[str]]) -> str:
    if not node:
        return ""
    fp = str(getattr(node, "file_path", "") or "")
    if not fp:
        return ""
    start_line = int(getattr(node, "start_line", 0) or 0)
    end_line = int(getattr(node, "end_line", 0) or 0)
    if start_line <= 0:
        return ""

    lines = _read_file_lines_cached(fp, file_lines_cache)
    if not lines:
        return ""

    n = len(lines)
    start_idx = max(0, min(n - 1, start_line - 1))
    if end_line <= 0:
        end_idx = min(n - 1, start_idx + 200)
    else:
        end_idx = max(start_idx, min(n - 1, end_line - 1))

    block = "".join(lines[start_idx:end_idx + 1]).rstrip("\n")
    if not block:
        return ""
    return block


def _collect_anchor_chain_nodes(anchor_item: Dict) -> List[str]:
    seq: List[str] = []
    for m in (anchor_item.get("upstream_paths_nodes", []) or []):
        for n in (m or []):
            if n:
                seq.append(n)
    anchor = str(anchor_item.get("anchor", "") or "")
    if anchor:
        seq.append(anchor)
    for m in (anchor_item.get("downstream_paths_nodes", []) or []):
        for n in (m or []):
            if n:
                seq.append(n)

    out: List[str] = []
    seen = set()
    for n in seq:
        if n in seen:
            continue
        seen.add(n)
        out.append(n)
    return out


def _write_chain_full_code_blocks(
    f,
    call_graph,
    nodes: List[str],
    file_lines_cache: Dict[str, List[str]],
):
    f.write("### 链路函数完整代码块（去重汇总）\n\n")
    if not nodes:
        f.write("(无)\n\n")
        return

    wrote = 0
    for idx, m in enumerate(nodes, start=1):
        node = (getattr(call_graph, "nodes", {}) or {}).get(m) if call_graph else None
        if not node:
            continue
        code = _extract_method_code_block(node, file_lines_cache)
        if not code:
            continue
        fp = str(getattr(node, "file_path", "") or "")
        st = int(getattr(node, "start_line", 0) or 0)
        ed = int(getattr(node, "end_line", 0) or 0)
        lang = _detect_code_lang(fp)

        f.write(f"#### {idx}. {_method_link(call_graph, m, prefer_short=False)}\n\n")
        if fp and st > 0:
            f.write(f"- 位置: {_link_file(fp, st, text=f'{fp}:{st}')}")
            if ed > 0:
                f.write(f" ~ `{ed}`")
            f.write("\n")
        f.write("\n")
        f.write(f"```{lang}\n{code}\n```\n\n")
        wrote += 1

    if wrote == 0:
        f.write("(无可提取代码块)\n\n")


def generate_feature_full_code_bundle(
    feature_catalog: Dict,
    tracer,
    output_path: str,
    call_graph=None,
    project_root: str = "",
):
    feats = (feature_catalog or {}).get("features", []) or []
    feats = [x for x in feats if x]
    feats.sort(key=lambda x: (str(x.get("screen", "")), str(x.get("name", "")), str((x.get("ui_evidence", {}) or {}).get("view_id", ""))))

    intent_analyzer = IntentAnalyzer(tracer, project_root=project_root)
    file_lines_cache: Dict[str, List[str]] = {}

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# 功能需求调用链完整代码汇总\n\n")
        f.write(f"- 生成时间: `{_now_text()}`\n")
        f.write(f"- Target: `{_md_escape_cell((feature_catalog or {}).get('project_root','') or project_root)}`\n")
        f.write(f"- 功能数量: `{len(feats)}`\n\n")

        f.write("## 目录\n\n")
        for i, feat in enumerate(feats, start=1):
            name = _md_escape_cell(feat.get("name", "") or "")
            screen = _md_escape_cell(feat.get("screen", "") or "")
            f.write(f"- {i}. `{name}` / `{screen}`\n")
        f.write("\n")

        for i, feat in enumerate(feats, start=1):
            name = feat.get("name", "") or ""
            screen = feat.get("screen", "") or ""
            ui = feat.get("ui_evidence", {}) or {}
            anchors = (feat.get("anchors", []) or [])[:3]

            f.write(f"## {i}. {name}\n\n")
            f.write(f"- 页面: `{_md_escape_cell(screen)}`\n")
            if ui.get("layout_file"):
                f.write(
                    f"- UI证据: {_link_file(ui.get('layout_file',''), None, text=os.path.basename(ui.get('layout_file','')))} / "
                    f"`{_md_escape_cell(ui.get('view_id',''))}` / `{_md_escape_cell(ui.get('text',''))}`\n"
                )
            f.write("\n")

            if not anchors:
                f.write("(无锚点，无法生成调用链代码块)\n\n---\n")
                continue

            res = intent_analyzer.analyze_intent_query(
                str(name),
                initial_anchors=anchors,
                ui_text_hits=_bundle_ui_hits(feat),
                strict_anchors=True,
                anchor_limit=1,
                enable_llm=False,
            )
            a0 = ((res or {}).get("anchors", []) or [])
            if not a0:
                f.write("(锚点解析为空，无法生成调用链代码块)\n\n---\n")
                continue

            nodes = _collect_anchor_chain_nodes(a0[0])
            _write_chain_full_code_blocks(
                f=f,
                call_graph=call_graph,
                nodes=nodes,
                file_lines_cache=file_lines_cache,
            )
            f.write("---\n")


def generate_feature_chain_index_docs(
    feature_catalog: Dict,
    tracer,
    output_path: str,
    call_graph=None,
    project_root: str = "",
):
    """Write RAG-friendly JSONL docs: one method code block per line with rich metadata."""
    feats = (feature_catalog or {}).get("features", []) or []
    feats = [x for x in feats if x]
    feats.sort(key=lambda x: (str(x.get("screen", "")), str(x.get("name", "")), str((x.get("ui_evidence", {}) or {}).get("view_id", ""))))

    intent_analyzer = IntentAnalyzer(tracer, project_root=project_root)
    file_lines_cache: Dict[str, List[str]] = {}

    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        for feat in feats:
            feature_name = str(feat.get("name", "") or "")
            screen = str(feat.get("screen", "") or "")
            ui = feat.get("ui_evidence", {}) or {}
            view_id = str(ui.get("view_id", "") or "")
            ui_text = str(ui.get("text", "") or "")
            anchors = (feat.get("anchors", []) or [])[:3]
            if not anchors:
                continue

            res = intent_analyzer.analyze_intent_query(
                str(feature_name),
                initial_anchors=anchors,
                ui_text_hits=_bundle_ui_hits(feat),
                strict_anchors=True,
                anchor_limit=1,
                enable_llm=False,
            )
            a0s = ((res or {}).get("anchors", []) or [])
            if not a0s:
                continue

            a0 = a0s[0]
            nodes = _collect_anchor_chain_nodes(a0)
            for order, method_full in enumerate(nodes, start=1):
                node = (getattr(call_graph, "nodes", {}) or {}).get(method_full) if call_graph else None
                if not node:
                    continue

                code = _extract_method_code_block(node, file_lines_cache)
                if not code:
                    continue

                file_path = str(getattr(node, "file_path", "") or "")
                start_line = int(getattr(node, "start_line", 0) or 0)
                end_line = int(getattr(node, "end_line", 0) or 0)
                signature = str(getattr(node, "signature", "") or "")
                lang = _detect_code_lang(file_path)
                rel_path = os.path.relpath(file_path, project_root).replace("\\", "/") if (file_path and project_root and os.path.exists(file_path)) else file_path

                text = (
                    f"功能:{feature_name}\n"
                    f"页面:{screen}\n"
                    f"控件:{view_id}\n"
                    f"文案:{ui_text}\n"
                    f"方法:{method_full}\n"
                    f"签名:{signature}\n"
                    f"位置:{rel_path}:{start_line}-{end_line}\n"
                    f"代码语言:{lang}\n"
                    "代码:\n"
                    f"{code}"
                )

                rec = {
                    "doc_type": "feature_chain_method_code",
                    "feature_id": str(feat.get("id", "") or ""),
                    "feature_name": feature_name,
                    "screen": screen,
                    "view_id": view_id,
                    "ui_text": ui_text,
                    "anchor": str(a0.get("anchor", "") or ""),
                    "method_order": order,
                    "method_full_name": method_full,
                    "method_signature": signature,
                    "file_path": file_path,
                    "path": rel_path,
                    "start_line": start_line,
                    "end_line": end_line,
                    "language": lang,
                    "text": text,
                    "code": code,
                }
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def generate_feature_chains_bundle(
    feature_catalog: Dict,
    tracer,
    output_report_path: str,
    output_viz_path: str,
    call_graph=None,
    project_root: str = "",
    enable_llm: bool = False,
):
    feats = (feature_catalog or {}).get("features", []) or []
    feats = [f for f in feats if f]
    feats.sort(key=lambda x: (str(x.get("screen", "")), str(x.get("name", "")), str((x.get("ui_evidence", {}) or {}).get("view_id", ""))))

    intent_analyzer = IntentAnalyzer(tracer, project_root=project_root)
    bundle_items: List[Dict] = []

    for f in feats:
        anchors = (f.get("anchors", []) or [])
        anchors = [a for a in anchors if a]
        if not anchors:
            bundle_items.append({"feature": f, "result": None})
            continue

        res = intent_analyzer.analyze_intent_query(
            str(f.get("name", "") or ""),
            initial_anchors=anchors[:3],
            ui_text_hits=_bundle_ui_hits(f),
            strict_anchors=True,
            anchor_limit=1,
            enable_llm=enable_llm,
        )
        bundle_items.append({"feature": f, "result": res})

    out_dir = os.path.dirname(os.path.abspath(output_report_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    viz_dir = os.path.dirname(os.path.abspath(output_viz_path))
    if viz_dir:
        os.makedirs(viz_dir, exist_ok=True)

    with open(output_report_path, "w", encoding="utf-8") as f:
        f.write("# 用户需求链汇总报告 (Bundled Feature Chains)\n\n")
        f.write(f"- 生成时间: `{_now_text()}`\n")
        f.write(f"- Target: `{_md_escape_cell((feature_catalog or {}).get('project_root','') or project_root)}`\n")
        f.write(f"- Features: `{len(bundle_items)}`\n")
        f.write(f"- LLM: `{'on' if enable_llm else 'off'}`\n\n")

        f.write("## 目录\n\n")
        for i, it in enumerate(bundle_items, start=1):
            feat = it.get("feature", {}) or {}
            name = _md_escape_cell(feat.get("name", "") or "")
            anchor = ((feat.get("anchors", []) or [])[:1] or [""])[0]
            anchor_txt = _md_escape_cell(_method_display(anchor)) if anchor else "(no anchor)"
            f.write(f"- {i}. `{name}`（{anchor_txt}）\n")
        f.write("\n")

        for i, it in enumerate(bundle_items, start=1):
            feat = it.get("feature", {}) or {}
            res = it.get("result")
            name = feat.get("name", "") or ""
            screen = feat.get("screen", "") or ""
            ui = feat.get("ui_evidence", {}) or {}
            view_id = ui.get("view_id", "") or ""
            text = ui.get("text", "") or ""
            layout_fp = ui.get("layout_file", "") or ""

            f.write(f"## {i}. {name}\n\n")
            f.write(f"- Screen: `{_md_escape_cell(screen)}`\n")
            if layout_fp:
                f.write(f"- UI: {_link_file(layout_fp, None, text=os.path.basename(layout_fp))} / `{_md_escape_cell(view_id)}` / `{_md_escape_cell(text)}`\n")
            f.write("\n")

            if not res or not (res.get("anchors", []) or []):
                f.write("- 未能定位到可追踪的关键锚点（仅识别到交互入口）\n\n")
                continue

            a0 = (res.get("anchors", []) or [])[0] or {}
            anchor_full = a0.get("anchor", "") or ""
            f.write(f"- 触发锚点: {_method_link(call_graph, anchor_full, prefer_short=False)}\n")
            if a0.get("anchor_signature"):
                f.write(f"- 签名: `{_md_escape_cell(_shorten(a0.get('anchor_signature','') or '', 220))}`\n")
            f.write("\n")

            ups = (a0.get("upstream_paths_nodes", []) or [])
            dns = (a0.get("downstream_paths_nodes", []) or [])
            if ups:
                f.write("### 上游触发链（静态推断）\n\n")
                for p in ups[:3]:
                    f.write(f"- { _format_chain_links(call_graph, p) }\n")
                f.write("\n")
            if dns:
                f.write("### 下游执行链（静态推断）\n\n")
                for p in dns[:3]:
                    f.write(f"- { _format_chain_links(call_graph, p) }\n")
                f.write("\n")

            ps = a0.get("path_summaries", {}) or {}
            if ps:
                f.write("### 分层概览\n\n")
                up_s = (ps.get("upstream", []) or [])
                dn_s = (ps.get("downstream", []) or [])
                if up_s:
                    f.write("- 上游：\n")
                    for k in up_s[:2]:
                        entry = k.get("entry", "") or ""
                        ui_event = k.get("ui_event", "") or ""
                        segs = k.get("segments", []) or []
                        f.write(f"  - entry=`{_md_escape_cell(_method_display(entry))}` ui_event=`{_md_escape_cell(_method_display(ui_event))}` 分层=`{_md_escape_cell(','.join([s.get('layer','') for s in segs if s.get('layer')]))}`\n")
                if dn_s:
                    f.write("- 下游：\n")
                    for k in dn_s[:2]:
                        exit_m = k.get("exit", "") or ""
                        segs = k.get("segments", []) or []
                        f.write(f"  - exit=`{_md_escape_cell(_method_display(exit_m))}` 分层=`{_md_escape_cell(','.join([s.get('layer','') for s in segs if s.get('layer')]))}`\n")
                f.write("\n")

            if enable_llm and a0.get("llm_markdown"):
                f.write("### AI 深度解读\n\n")
                f.write(_normalize_heading_levels(_strip_markdown_fence(a0.get("llm_markdown", "") or ""), base_level=4) + "\n\n")

            f.write("---\n")

    with open(output_viz_path, "w", encoding="utf-8") as f:
        f.write("# 用户需求链可视化汇总 (Bundled Feature Chain Visualization)\n\n")
        f.write(f"- 生成时间: `{_now_text()}`\n")
        f.write(f"- Target: `{_md_escape_cell((feature_catalog or {}).get('project_root','') or project_root)}`\n\n")

        f.write("## 目录\n\n")
        for i, it in enumerate(bundle_items, start=1):
            feat = it.get("feature", {}) or {}
            name = _md_escape_cell(feat.get("name", "") or "")
            f.write(f"- {i}. [{name}](#{_safe_mermaid_id(str(i) + ':' + name)})\n")
        f.write("\n")

        for i, it in enumerate(bundle_items, start=1):
            feat = it.get("feature", {}) or {}
            res = it.get("result")
            name = feat.get("name", "") or ""
            anchor_id = _safe_mermaid_id(str(i) + ":" + str(name))

            f.write(f"## {name}\n")
            f.write(f"<a id=\"{anchor_id}\"></a>\n\n")

            if not res or not (res.get("anchors", []) or []):
                f.write("(无可视化链路：未定位到锚点)\n\n")
                continue

            a0 = (res.get("anchors", []) or [])[0] or {}
            ups = (a0.get("upstream_paths_nodes", []) or [])
            dns = (a0.get("downstream_paths_nodes", []) or [])
            up0 = (ups[0] if ups else [])
            dn0 = (dns[0] if dns else [])
            chain = []
            for n in (up0 or []):
                if n and (not chain or chain[-1] != n):
                    chain.append(n)
            for n in (dn0 or []):
                if n and (not chain or chain[-1] != n):
                    chain.append(n)
            if not chain:
                f.write("(无可视化链路：链为空)\n\n")
                continue

            f.write("```mermaid\n")
            f.write("flowchart TD\n")
            for idx, m in enumerate(chain):
                node_id = f"N{idx}"
                label = _method_display(m)
                f.write(f"  {node_id}[\"{_md_escape_cell(label)}\"]\n")
            for idx in range(len(chain) - 1):
                f.write(f"  N{idx} --> N{idx+1}\n")
            f.write("```\n\n")

            f.write("**节点位置**\n")
            for idx, m in enumerate(chain):
                f.write(f"- {idx+1}. {_method_link(call_graph, m, prefer_short=False)}\n")
            f.write("\n---\n")

def generate_intent_report(intent_results: Dict, path: str, call_graph=None):
    with open(path, 'w', encoding='utf-8') as f:
        f.write("# 入口点意图分析报告 (Intent Analysis Report)\n\n")
        f.write(f"- 生成时间: `{_now_text()}`\n")
        f.write("\n")
        
        for ep, intent in intent_results.items():
            f.write(f"## 入口点: {_method_link(call_graph, ep, prefer_short=False)}\n\n")
            node = getattr(call_graph, "nodes", {}).get(ep) if call_graph else None
            if node and getattr(node, "file_path", ""):
                f.write(f"- 位置: {_link_file(node.file_path, node.start_line, text=f'{node.file_path}:{node.start_line}')}\n")
            f.write("\n")
            f.write(_normalize_heading_levels(_strip_markdown_fence(intent), base_level=3) + "\n\n")
            f.write("---\n")

def generate_intent_query_report(
    result: Dict,
    path: str,
    title: str = "# 目标式意图链报告 (Intent Chain Report)",
    extra_header_lines: Optional[List[str]] = None,
    call_graph=None,
):
    file_lines_cache: Dict[str, List[str]] = {}
    with open(path, 'w', encoding='utf-8') as f:
        f.write((title or "# 目标式意图链报告 (Intent Chain Report)").rstrip() + "\n\n")
        f.write(f"- 生成时间: `{_now_text()}`\n")
        f.write(f"- 需求/意图: `{_md_escape_cell(result.get('query',''))}`\n\n")
        if extra_header_lines:
            for line in extra_header_lines:
                if line:
                    f.write(str(line).rstrip() + "\n")
            f.write("\n")

        anchors = result.get("anchors", [])
        if anchors:
            f.write("## 目录 (Anchors)\n\n")
            for idx, item in enumerate(anchors):
                anchor = item.get("anchor", "")
                f.write(f"- {idx+1}. `{_md_escape_cell(_method_display(anchor))}`\n")
            f.write("\n")

        ui_text_hits = result.get("ui_text_hits", []) or []
        if ui_text_hits:
            f.write("## UI 文本命中 (Evidence)\n\n")
            f.write("| Type | Name | Value | File |\n")
            f.write("|------|------|-------|------|\n")
            for h in ui_text_hits[:30]:
                t = h.get("type", "")
                n = _md_escape_cell(h.get("name", "") or "")
                v = _md_escape_cell(h.get("value", "") or "")
                fp = h.get("file_path", "") or ""
                fp_cell = _link_file(fp, None, text=fp) if fp else ""
                f.write(f"| `{_md_escape_cell(t)}` | `{n}` | `{v}` | {fp_cell} |\n")
            f.write("\n")

        f.write("## 结果概览\n\n")
        f.write(f"- 候选锚点数量: `{len(anchors)}`\n\n")
        
        for idx, item in enumerate(anchors):
            anchor_full = item.get("anchor", "")
            anchor_loc = item.get("anchor_location", "")
            anchor_sig_raw = item.get("anchor_signature", "") or ""
            anchor_sig = _md_escape_cell(anchor_sig_raw)

            anchor_file = ""
            anchor_line = 0
            if anchor_loc and ":" in anchor_loc:
                parts = anchor_loc.rsplit(":", 1)
                anchor_file = parts[0]
                try:
                    anchor_line = int(parts[1])
                except Exception:
                    anchor_line = 0

            f.write(f"## {idx+1}. 锚点: `{_md_escape_cell(_method_display(anchor_full))}`\n\n")
            if anchor_file:
                f.write(f"- 方法: `{_md_escape_cell(anchor_full)}`\n")
                f.write(f"- 位置: {_link_file(anchor_file, anchor_line, text=anchor_loc)}\n")
            else:
                f.write(f"- 方法: `{_md_escape_cell(anchor_full)}`\n")
                f.write(f"- 位置: `{_md_escape_cell(anchor_loc)}`\n")
            if item.get("anchor_signature"):
                f.write(f"- 签名: `{anchor_sig}`\n")
            f.write("\n")

            evidence = item.get("node_evidence", {}) or {}
            labels = item.get("node_labels", {}) or {}
            path_summaries = item.get("path_summaries", {}) or {}

            def _fmt_sig(sig: str) -> str:
                if not sig:
                    return ""
                return _md_escape_cell(_shorten(sig, 180))

            def _fmt_tags(tags: List[str]) -> str:
                if not tags:
                    return ""
                return _md_escape_cell(_shorten(",".join(tags), 80))

            def _node_link(m: str) -> str:
                ev = evidence.get(m, {}) or {}
                fp = ev.get("file_path") or ""
                line = ev.get("start_line") or 0
                return _link_file(fp, line, text=_method_display(m)) if fp and line else f"`{_md_escape_cell(_method_display(m))}`"

            def _loc_link(m: str) -> str:
                ev = evidence.get(m, {}) or {}
                fp = ev.get("file_path") or ""
                line = ev.get("start_line") or 0
                if fp and line:
                    return _link_file(fp, line, text=f"{fp}:{line}")
                return ""

            def _write_segments(title: str, seg_items: List[Dict], key_fields: List[str]):
                f.write(f"### {title}\n\n")
                if not seg_items:
                    f.write("(无)\n\n")
                    return
                for i, it in enumerate(seg_items):
                    f.write(f"#### 链路 {i+1}\n\n")
                    for k in key_fields:
                        if it.get(k):
                            f.write(f"- **{k}**: `{_md_escape_cell(it.get(k))}`\n")
                    segs = it.get("segments", []) or []
                    if segs:
                        f.write("- **分层**: ")
                        parts = []
                        for seg in segs:
                            layer = seg.get("layer", "")
                            nodes = seg.get("nodes", []) or []
                            if nodes:
                                parts.append(f"{layer}({len(nodes)})")
                        f.write(" / ".join(parts) + "\n\n")
                    else:
                        f.write("\n")

            def _write_path_table(title: str, paths_nodes: List[List[str]], paths_text: List[str]):
                f.write(f"### {title}\n\n")
                if paths_nodes:
                    for i, p in enumerate(paths_nodes):
                        chain = " -> ".join(p)
                        f.write(f"#### 链路 {i+1}\n\n")
                        f.write(f"`{chain}`\n\n")
                        f.write("| Step | Layer | Tags | Method | Location | Signature |\n")
                        f.write("|------|-------|------|--------|----------|-----------|\n")
                        for step_idx, m in enumerate(p, start=1):
                            ev = evidence.get(m, {}) or {}
                            lb = labels.get(m, {}) or {}
                            loc = _loc_link(m)
                            sig = _fmt_sig(ev.get("signature", ""))
                            layer = _md_escape_cell(lb.get("layer", "") or "")
                            tags = _fmt_tags(lb.get("tags", []) or [])
                            f.write(f"| {step_idx} | `{layer}` | `{tags}` | {_node_link(m)} | {loc} | `{sig}` |\n")
                        f.write("\n")
                elif paths_text:
                    for p in paths_text:
                        f.write(f"- `{p}`\n")
                    f.write("\n")
                else:
                    f.write("(无)\n\n")

            f.write("### 链路分层概览\n\n")
            _write_segments(
                "上游触发链分层 (UI/入口 → 锚点)",
                (path_summaries.get("upstream", []) or []),
                ["entry", "ui_event"]
            )
            _write_segments(
                "下游执行链分层 (锚点 → 业务/数据/回写)",
                (path_summaries.get("downstream", []) or []),
                ["exit", "network", "db", "storage", "writeback"]
            )

            _write_path_table("上游触发链 (UI/入口 → 锚点)", item.get("upstream_paths_nodes", []), item.get("upstream_paths", []))
            _write_path_table("下游执行链 (锚点 → 业务/数据/回写)", item.get("downstream_paths_nodes", []), item.get("downstream_paths", []))

            nodes_for_code = _collect_anchor_chain_nodes(item)
            _write_chain_full_code_blocks(
                f=f,
                call_graph=call_graph,
                nodes=nodes_for_code,
                file_lines_cache=file_lines_cache,
            )

            f.write("### AI 深度解读\n\n")
            f.write(_normalize_heading_levels(_strip_markdown_fence(item.get("llm_markdown", "") or ""), base_level=4) + "\n\n")
            f.write("---\n")

def generate_trace_report(results: Dict, bug_candidates: List[Dict], path: str, call_graph=None, stacktrace_summary: Dict = None):
    with open(path, 'w', encoding='utf-8') as f:
        f.write("# 追踪与定位报告 (Trace Report)\n\n")
        f.write(f"- 生成时间: `{_now_text()}`\n\n")

        if not stacktrace_summary and not bug_candidates and not results:
            f.write("## 0. 说明\n\n")
            f.write("- 本次运行未指定 `--trace` / `--bug_report` / `--stacktrace_*`，因此无追踪与定位内容。\n\n")
            return
        
        # Section 1: Bug Localization (V3)
        if stacktrace_summary:
            f.write("## 0. StackTrace Evidence (V3)\n")
            f.write(f"- Crash Method (inferred): `{_md_escape_cell(stacktrace_summary.get('crash_method',''))}`\n")
            if stacktrace_summary.get("stacktrace_file"):
                f.write(f"- StackTrace File: `{_md_escape_cell(stacktrace_summary.get('stacktrace_file',''))}`\n")
            f.write("\n")
            methods = stacktrace_summary.get("stack_methods", []) or []
            if methods:
                f.write("| Frame | Method | Location |\n")
                f.write("|-------|--------|----------|\n")
                for i, m in enumerate(methods[:20]):
                    node = getattr(call_graph, "nodes", {}).get(m) if call_graph else None
                    loc = ""
                    if node and getattr(node, "file_path", "") and getattr(node, "start_line", 0):
                        loc = _link_file(node.file_path, node.start_line, text=f"{node.file_path}:{node.start_line}")
                    f.write(f"| {i} | {_method_link(call_graph, m, prefer_short=False)} | {loc} |\n")
                f.write("\n")
            else:
                f.write("(No stack methods parsed)\n\n")

        if bug_candidates:
            f.write("## 1. Bug Localization Report (V3)\n")
            f.write("| Rank | Candidate | Location | Score | Distance | StackFrame | GitCommits | Signature | Reasons |\n")
            f.write("|------|-----------|----------|-------|----------|-----------|-----------|-----------|---------|\n")
            for i, cand in enumerate(bug_candidates):
                reasons = _md_escape_cell(", ".join(cand.get("reasons", []) or []))
                location = ""
                if cand.get("file_path") and cand.get("start_line"):
                    location = _link_file(cand["file_path"], cand["start_line"], text=f"{cand['file_path']}:{cand['start_line']}")
                signature = _md_escape_cell(_shorten(cand.get("signature") or "", 160))
                sf = cand.get("stack_min_frame", -1)
                sf_txt = "" if sf is None or sf < 0 else str(sf)
                gc = cand.get("git_commits", 0)
                f.write(f"| {i+1} | {_method_link(call_graph, cand.get('name',''), prefer_short=False)} | {location} | {cand.get('score',0)} | {cand.get('distance',0)} | {sf_txt} | {gc} | `{signature}` | {reasons} |\n")
            f.write("\n")

        # Trace Results (V2)
        if results:
             f.write("## 2. Execution Traces (V2)\n\n")
             # If results is a dict of results (multiple entry points)
             if isinstance(results, dict) and 'target' not in results and 'start' not in results:
                  for key, res in results.items():
                      _write_single_trace(f, res, call_graph=call_graph)
             else:
                  _write_single_trace(f, results, call_graph=call_graph)

def _write_single_trace(f, res, call_graph=None):
    def _write_path(path_nodes: List[str]):
        if not path_nodes:
            return
        chain = " -> ".join([_method_display(x) for x in path_nodes])
        f.write(f"`{_md_escape_cell(chain)}`\n\n")
        f.write("| Step | Method | Location | Signature |\n")
        f.write("|------|--------|----------|-----------|\n")
        for idx, m in enumerate(path_nodes, start=1):
            node = getattr(call_graph, "nodes", {}).get(m) if call_graph else None
            loc = ""
            sig = ""
            if node:
                if getattr(node, "file_path", "") and getattr(node, "start_line", 0):
                    loc = _link_file(node.file_path, node.start_line, text=f"{node.file_path}:{node.start_line}")
                sig = _md_escape_cell(_shorten(getattr(node, "signature", "") or "", 120))
            f.write(f"| {idx} | {_method_link(call_graph, m, prefer_short=False)} | {loc} | `{sig}` |\n")
        f.write("\n")

    if 'target' in res:
        f.write(f"### Impact Analysis: {_method_link(call_graph, res.get('target',''), prefer_short=False)}\n\n")
        f.write("**Upstream Callers (Reverse Trace)**\n\n")
        if res['impact_paths']:
            for p in (res.get('impact_paths') or [])[:10]:
                nodes = [x.strip() for x in p.split(" <- ") if x.strip()]
                nodes = list(reversed(nodes))
                _write_path(nodes)
        else:
            f.write("No upstream callers found (or max depth reached).\n")
    
    if 'start' in res:
        f.write(f"### Execution Trace: {_method_link(call_graph, res.get('start',''), prefer_short=False)}\n\n")
        f.write("**Downstream Calls (Forward Trace)**\n\n")
        if res['execution_paths']:
            for p in (res.get('execution_paths') or [])[:10]:
                nodes = [x.strip() for x in p.split(" -> ") if x.strip()]
                _write_path(nodes)
        else:
            f.write("No downstream calls found.\n")
    f.write("\n")

def generate_markdown_report(project: ProjectAnalysis, path: str):
    with open(path, 'w', encoding='utf-8') as f:
        f.write("# 风险评估报告 (Risk Report)\n\n")
        f.write(f"- 生成时间: `{_now_text()}`\n")
        f.write(f"- Target: `{_md_escape_cell(project.project_path)}`\n\n")

        modules = list(project.modules.values())
        total_components = sum(len(m.components) for m in modules)
        cg_nodes = len(getattr(project.call_graph, "nodes", {}) or {})
        cg_edges = sum(len(v) for v in (getattr(project.call_graph, "edges", {}) or {}).values())
        cg_stats = getattr(project.call_graph, "stats", {}) or {}

        f.write("## 1. 摘要\n\n")
        f.write("| Metric | Value |\n")
        f.write("|--------|-------|\n")
        f.write(f"| Modules | {len(modules)} |\n")
        f.write(f"| Components | {total_components} |\n")
        f.write(f"| CallGraph Methods | {cg_nodes} |\n")
        f.write(f"| CallGraph Edges | {cg_edges} |\n")
        if cg_stats:
            f.write(f"| CallGraph Files Total | {int(cg_stats.get('files_total') or 0)} |\n")
            f.write(f"| CallGraph AST Parse Rate | {cg_stats.get('ast_parse_rate','')} |\n")
            f.write(f"| CallGraph AST Fail Rate | {cg_stats.get('ast_fail_rate','')} |\n")
            f.write(f"| CallGraph Regex Fallback Rate | {cg_stats.get('regex_fallback_rate','')} |\n")
            f.write(f"| CallGraph Calls Total | {int(cg_stats.get('calls_total') or 0)} |\n")
            f.write(f"| CallGraph Calls Internal | {int(cg_stats.get('calls_internal') or cg_stats.get('calls_found') or 0)} |\n")
            f.write(f"| CallGraph Calls External | {int(cg_stats.get('calls_external') or 0)} |\n")
            f.write(f"| CallGraph Calls Internal Unresolved | {int(cg_stats.get('calls_internal_unresolved') or cg_stats.get('calls_unresolved') or 0)} |\n")
            f.write(f"| CallGraph Calls Ambiguous | {int(cg_stats.get('calls_ambiguous') or 0)} |\n")
            internal_calls = int(cg_stats.get('calls_internal') or cg_stats.get('calls_found') or 0)
            ambiguous_calls = int(cg_stats.get('calls_ambiguous') or 0)
            denom = max(1, internal_calls)
            f.write(f"| CallGraph Ambiguity Rate (Internal) | {round(ambiguous_calls / denom, 4)} |\n")
            eb = cg_stats.get("edges_by_resolution") or {}
            if isinstance(eb, dict) and eb:
                parts = [f"{k}={int(eb.get(k) or 0)}" for k in sorted(eb.keys())]
                f.write(f"| CallGraph Resolution Breakdown | {_md_escape_cell(', '.join(parts))} |\n")
        f.write("\n")
        
        f.write("## 2. Global Risks\n")
        if project.global_risks:
            for r in project.global_risks:
                f.write(f"- {_md_escape_cell(r)}\n")
        else:
            f.write("(No global risks detected)\n")
        f.write("\n")

        comp_rows: List[Tuple[int, str, str, str, str, str]] = []
        class_to_loc: Dict[str, Tuple[str, int]] = {}
        for full_name, node in (getattr(project.call_graph, "nodes", {}) or {}).items():
            cls = getattr(node, "class_name", "") or ""
            if not cls:
                continue
            if cls not in class_to_loc:
                class_to_loc[cls] = (getattr(node, "file_path", "") or "", getattr(node, "start_line", 0) or 0)

        for module in modules:
            for comp in module.components:
                if comp.risk_score <= 0:
                    continue
                class_simple = (comp.name or "").split(".")[-1].lstrip(".")
                fp, ln = class_to_loc.get(class_simple, ("", 0))
                loc = _link_file(fp, ln, text=f"{fp}:{ln}") if fp and ln else ""
                reasons = _md_escape_cell("; ".join(comp.risk_reasons or []))
                comp_rows.append((comp.risk_score, module.name, comp.name, comp.type, loc, reasons))

        f.write("## 3. 高风险组件 (Score > 0)\n\n")
        if comp_rows:
            comp_rows.sort(key=lambda x: x[0], reverse=True)
            f.write("| Score | Module | Component | Type | Source | Reasons |\n")
            f.write("|-------|--------|-----------|------|--------|---------|\n")
            for score, mod_name, comp_name, comp_type, loc, reasons in comp_rows[:30]:
                f.write(f"| {score} | `{_md_escape_cell(mod_name)}` | `{_md_escape_cell(comp_name)}` | `{_md_escape_cell(comp_type)}` | {loc} | {reasons} |\n")
            f.write("\n")
        else:
            f.write("(No high-risk components found)\n\n")
        
        f.write("## 4. 模块明细\n\n")
        for name, module in project.modules.items():
            f.write(f"### Module: `{_md_escape_cell(name)}`\n\n")
            f.write(f"- Path: `{_md_escape_cell(module.path)}`\n")
            f.write(f"- Permissions: `{_md_escape_cell(', '.join(module.permissions) if module.permissions else 'None')}`\n\n")
            
            # Sort components by risk score
            sorted_comps = sorted(module.components, key=lambda c: c.risk_score, reverse=True)
            
            f.write("| Component | Type | Score | Reasons |\n")
            f.write("|-----------|------|-------|---------|\n")
            for comp in sorted_comps:
                reasons = _md_escape_cell("; ".join(comp.risk_reasons or []))
                f.write(f"| `{_md_escape_cell(comp.name)}` | `{_md_escape_cell(comp.type)}` | {comp.risk_score} | {reasons} |\n")
            f.write("\n")

if __name__ == "__main__":
    main()
