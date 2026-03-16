import argparse
import json
import os
import re
import sys
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple


_THIS_DIR = os.path.abspath(os.path.dirname(__file__))
_ROOT_DIR = os.path.abspath(os.path.join(_THIS_DIR, ".."))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from analyzer.call_graph_builder import CallGraphBuilder
from analyzer.project_parser import ProjectParser
from analyzer.tracer import Tracer


def _now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _md_escape_cell(s: str) -> str:
    if s is None:
        return ""
    return str(s).replace("|", "\\|").replace("\n", " ").strip()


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


class UnusedInfoFilter:
    def __init__(self, project_root: str):
        self.project_root = os.path.abspath(project_root)
        self._last_call_graph = None

    def analyze(self) -> Dict:
        parser = ProjectParser(self.project_root)
        modules = parser.parse_modules()

        call_graph = CallGraphBuilder().build(modules)
        self._last_call_graph = call_graph
        tracer = Tracer(call_graph)
        entry_points = set(tracer.find_entry_points() or [])
        entry_points |= self._component_entry_points(modules, call_graph)
        entry_points |= self._heuristic_entry_points(call_graph)

        nodes = getattr(call_graph, "nodes", {}) or {}
        edges = getattr(call_graph, "edges", {}) or {}
        reverse_edges = getattr(call_graph, "reverse_edges", {}) or {}

        reachable = self._reachable(entry_points, edges)
        unreachable_methods = sorted([n for n in nodes.keys() if n not in reachable])

        never_called = sorted([n for n in nodes.keys() if not (reverse_edges.get(n) or set())])
        potentially_unused_methods = [n for n in never_called if n not in entry_points]

        unused_classes = self._unused_classes(
            call_graph=call_graph,
            potentially_unused_methods=set(potentially_unused_methods),
            entry_points=entry_points,
        )

        file_summary = self._file_summary(call_graph, potentially_unused_methods=set(potentially_unused_methods))

        return {
            "generated_at": _now_text(),
            "target": self.project_root,
            "call_graph": {
                "methods": len(nodes),
                "edges": sum(len(v) for v in edges.values()),
                "stats": getattr(call_graph, "stats", {}) or {},
            },
            "entry_points": sorted(entry_points),
            "findings": {
                "unreachable_methods": unreachable_methods,
                "potentially_unused_methods": sorted(potentially_unused_methods),
                "potentially_unused_classes": unused_classes,
                "file_summary": file_summary,
            },
            "limits": {
                "note": "结果基于静态调用图与启发式入口点，可能存在误报/漏报。",
            },
        }

    def _component_entry_points(self, modules, call_graph) -> Set[str]:
        nodes = getattr(call_graph, "nodes", {}) or {}
        by_simple: Dict[str, List[str]] = {}
        for full, node in nodes.items():
            cls = str(getattr(node, "class_name", "") or "")
            if not cls:
                continue
            simple = cls.split("$", 1)[0].split(".")[-1]
            by_simple.setdefault(simple, []).append(full)

        type_to_methods = {
            "Activity": {"onCreate", "onStart", "onResume", "onCreateView", "onClick", "onItemClick"},
            "Service": {"onCreate", "onStartCommand", "onHandleIntent", "onBind"},
            "Receiver": {"onReceive"},
            "Provider": {"onCreate"},
        }

        out: Set[str] = set()
        for m in modules or []:
            for comp in getattr(m, "components", []) or []:
                name = str(getattr(comp, "name", "") or "")
                simple = name.split(".")[-1].lstrip(".").strip()
                if not simple:
                    continue
                methods = type_to_methods.get(str(getattr(comp, "type", "") or ""), set())
                if not methods:
                    continue
                for full in by_simple.get(simple, []) or []:
                    node = nodes.get(full)
                    if not node:
                        continue
                    if str(getattr(node, "name", "") or "") in methods:
                        out.add(full)
        return out

    def _heuristic_entry_points(self, call_graph) -> Set[str]:
        nodes = getattr(call_graph, "nodes", {}) or {}

        names = {
            "onCreate",
            "onStart",
            "onResume",
            "onPause",
            "onStop",
            "onDestroy",
            "onCreateView",
            "onViewCreated",
            "onActivityCreated",
            "onClick",
            "onItemClick",
            "onOptionsItemSelected",
            "onReceive",
            "onStartCommand",
        }

        out: Set[str] = set()
        for full, node in nodes.items():
            n = str(getattr(node, "name", "") or "")
            if n in names:
                out.add(full)
        return out

    def write_reports(self, output_dir: str) -> Dict[str, str]:
        out_dir = os.path.abspath(output_dir)
        os.makedirs(out_dir, exist_ok=True)

        result = self.analyze()

        json_path = os.path.join(out_dir, "unused_report.json")
        md_path = os.path.join(out_dir, "unused_report.md")

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        self._write_markdown(md_path, result, call_graph=self._last_call_graph)
        return {"json": json_path, "markdown": md_path}

    def _reachable(self, entry_points: Set[str], edges: Dict[str, Set[str]]) -> Set[str]:
        reached: Set[str] = set()
        queue: List[str] = [e for e in entry_points if e]
        for e in queue:
            reached.add(e)
        while queue:
            cur = queue.pop(0)
            for nxt in (edges.get(cur) or set()):
                if nxt in reached:
                    continue
                reached.add(nxt)
                queue.append(nxt)
        return reached

    def _unused_classes(self, call_graph, potentially_unused_methods: Set[str], entry_points: Set[str]) -> List[Dict]:
        nodes = getattr(call_graph, "nodes", {}) or {}

        classes: Dict[Tuple[str, str], List[str]] = {}
        for full_name, node in nodes.items():
            pkg = str(getattr(node, "package_name", "") or "")
            cls = str(getattr(node, "class_name", "") or "")
            if not cls:
                continue
            key = (pkg, cls)
            classes.setdefault(key, []).append(full_name)

        out: List[Dict] = []
        for (pkg, cls), methods in classes.items():
            if not methods:
                continue
            has_entry = any(m in entry_points for m in methods)
            if has_entry:
                continue
            if any(m not in potentially_unused_methods for m in methods):
                continue
            sample = nodes.get(sorted(methods)[0])
            file_path = getattr(sample, "file_path", "") if sample else ""
            start_line = getattr(sample, "start_line", 0) if sample else 0
            out.append({
                "class": f"{pkg}.{cls}" if pkg else cls,
                "methods_count": len(methods),
                "location": {"file_path": file_path, "start_line": start_line},
            })

        out.sort(key=lambda x: (-(int(x.get("methods_count") or 0)), str(x.get("class") or "")))
        return out

    def _file_summary(self, call_graph, potentially_unused_methods: Set[str]) -> List[Dict]:
        nodes = getattr(call_graph, "nodes", {}) or {}
        files: Dict[str, Dict[str, object]] = {}
        for full_name, node in nodes.items():
            fp = str(getattr(node, "file_path", "") or "")
            if not fp:
                continue
            info = files.setdefault(fp, {"file_path": fp, "methods_total": 0, "methods_potentially_unused": 0})
            info["methods_total"] = int(info.get("methods_total") or 0) + 1
            if full_name in potentially_unused_methods:
                info["methods_potentially_unused"] = int(info.get("methods_potentially_unused") or 0) + 1

        out: List[Dict] = []
        for fp, info in files.items():
            total = int(info.get("methods_total") or 0)
            unused = int(info.get("methods_potentially_unused") or 0)
            out.append({
                "file_path": fp,
                "methods_total": total,
                "methods_potentially_unused": unused,
                "ratio": round(unused / max(1, total), 4),
            })

        out.sort(key=lambda x: (-(float(x.get("ratio") or 0.0)), -(int(x.get("methods_potentially_unused") or 0)), str(x.get("file_path") or "")))
        return out

    def _write_markdown(self, path: str, result: Dict, call_graph):
        target = str(result.get("target") or "")
        generated_at = str(result.get("generated_at") or "")
        findings = result.get("findings") or {}

        with open(path, "w", encoding="utf-8") as f:
            f.write("# 无用信息筛除报告 (Unused Info Filter)\n\n")
            f.write(f"- 生成时间: `{_md_escape_cell(generated_at)}`\n")
            f.write(f"- Target: `{_md_escape_cell(target)}`\n\n")

            cg = result.get("call_graph") or {}
            f.write("## 1. 摘要\n\n")
            f.write("| Metric | Value |\n")
            f.write("|--------|-------|\n")
            f.write(f"| CallGraph Methods | {int(cg.get('methods') or 0)} |\n")
            f.write(f"| CallGraph Edges | {int(cg.get('edges') or 0)} |\n")
            f.write(f"| Entry Points | {len(result.get('entry_points') or [])} |\n")
            f.write(f"| Unreachable Methods | {len(findings.get('unreachable_methods') or [])} |\n")
            f.write(f"| Potentially Unused Methods | {len(findings.get('potentially_unused_methods') or [])} |\n")
            f.write(f"| Potentially Unused Classes | {len(findings.get('potentially_unused_classes') or [])} |\n")
            f.write("\n")

            f.write("## 2. Potentially Unused Classes (Top)\n\n")
            pcs = findings.get("potentially_unused_classes") or []
            if pcs:
                f.write("| Class | Methods | Location |\n")
                f.write("|-------|---------|----------|\n")
                for it in pcs[:30]:
                    loc = it.get("location") or {}
                    fp = str(loc.get("file_path") or "")
                    ln = int(loc.get("start_line") or 0)
                    link = _link_file(fp, ln, text=f"{fp}:{ln}") if fp and ln else ""
                    f.write(f"| `{_md_escape_cell(str(it.get('class') or ''))}` | {int(it.get('methods_count') or 0)} | {link} |\n")
                f.write("\n")
            else:
                f.write("(No candidates)\n\n")

            f.write("## 3. Potentially Unused Methods (Top)\n\n")
            pum = findings.get("potentially_unused_methods") or []
            if pum:
                for m in pum[:60]:
                    f.write(f"- {_method_link(call_graph, m)}\n")
                f.write("\n")
            else:
                f.write("(No candidates)\n\n")

            f.write("## 4. Unreachable Methods From Entry Points (Top)\n\n")
            um = findings.get("unreachable_methods") or []
            if um:
                for m in um[:60]:
                    f.write(f"- {_method_link(call_graph, m)}\n")
                f.write("\n")
            else:
                f.write("(No candidates)\n\n")

            f.write("## 5. File Summary (Top)\n\n")
            fs = findings.get("file_summary") or []
            if fs:
                f.write("| File | Total | Potentially Unused | Ratio |\n")
                f.write("|------|-------|-------------------|-------|\n")
                for it in fs[:30]:
                    fp = str(it.get("file_path") or "")
                    link = _link_file(fp, None, text=fp) if fp else ""
                    f.write(f"| {link} | {int(it.get('methods_total') or 0)} | {int(it.get('methods_potentially_unused') or 0)} | {it.get('ratio')} |\n")
                f.write("\n")
            else:
                f.write("(No data)\n\n")


def _default_output_dir(project_root: str) -> str:
    return os.path.join(os.path.abspath(os.path.dirname(__file__)), "..", "output")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--output", default=None)
    args = ap.parse_args()

    out_dir = args.output or _default_output_dir(args.target)
    reporter = UnusedInfoFilter(args.target)
    paths = reporter.write_reports(out_dir)
    print("Unused filter reports saved:")
    print("  -", paths["json"])
    print("  -", paths["markdown"])


if __name__ == "__main__":
    main()
