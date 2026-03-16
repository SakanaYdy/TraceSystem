import hashlib
import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple


def _now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _md_escape(s: str) -> str:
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
    return f"[{_md_escape(label)}]({uri})"


def _method_display(method_full_name: str) -> str:
    if not method_full_name:
        return ""
    parts = method_full_name.split(".")
    if len(parts) >= 2:
        return parts[-2] + "." + parts[-1]
    return method_full_name


def _safe_slug(s: str, max_len: int = 64) -> str:
    if not s:
        return "unknown"
    raw = str(s).strip()
    t = re.sub(r"\s+", "_", raw)
    t = re.sub(r"[^0-9a-zA-Z_\-\.]+", "_", t)
    t = re.sub(r"_+", "_", t).strip("_")
    if not t:
        h = hashlib.md5(raw.encode("utf-8")).hexdigest()[:10]
        t = f"q_{h}"
    if len(t) > max_len:
        h = hashlib.md5(t.encode("utf-8")).hexdigest()[:8]
        t = t[: max_len - 9] + "_" + h
    return t


def _node_id(method_full_name: str) -> str:
    h = hashlib.md5((method_full_name or "").encode("utf-8")).hexdigest()[:10]
    return f"n_{h}"


def _mermaid_escape_label(s: str) -> str:
    if s is None:
        return ""
    t = str(s)
    t = t.replace('"', "'")
    t = t.replace("[", "(").replace("]", ")")
    return t


def _layer_class(layer: str) -> str:
    l = (layer or "").strip().lower()
    if l in {"ui", "viewmodel"}:
        return "ui"
    if l in {"domain", "business"}:
        return "business"
    if l in {"repository", "data"}:
        return "data"
    return "unknown"


def build_mermaid_for_anchor(item: Dict) -> Tuple[str, List[str]]:
    anchor = item.get("anchor", "") or ""
    upstream = item.get("upstream_paths_nodes", []) or []
    downstream = item.get("downstream_paths_nodes", []) or []
    labels = item.get("node_labels", {}) or {}
    evidence = item.get("node_evidence", {}) or {}

    nodes: Set[str] = set()
    edges: Set[Tuple[str, str]] = set()

    def _add_path(p: List[str]):
        if not p:
            return
        for m in p:
            nodes.add(m)
        for a, b in zip(p, p[1:]):
            edges.add((a, b))

    for p in upstream:
        _add_path(p)
    for p in downstream:
        _add_path(p)
    if anchor:
        nodes.add(anchor)

    lines: List[str] = []
    lines.append("```mermaid")
    lines.append("flowchart TD")
    lines.append("  classDef ui fill:#E3F2FD,stroke:#1E88E5,stroke-width:1px;")
    lines.append("  classDef business fill:#E8F5E9,stroke:#43A047,stroke-width:1px;")
    lines.append("  classDef data fill:#FFF3E0,stroke:#FB8C00,stroke-width:1px;")
    lines.append("  classDef unknown fill:#F5F5F5,stroke:#616161,stroke-width:1px;")

    for m in sorted(nodes):
        nid = _node_id(m)
        lb = labels.get(m, {}) or {}
        layer = lb.get("layer", "") or ""
        tags = lb.get("tags", []) or []
        tag_txt = ",".join([t for t in tags if t]) if tags else ""
        short = _method_display(m)
        if tag_txt:
            label = f"{short}\\n{layer} | {tag_txt}"
        elif layer:
            label = f"{short}\\n{layer}"
        else:
            label = short
        lines.append(f'  {nid}["{_mermaid_escape_label(label)}"]')
        cls = _layer_class(layer)
        lines.append(f"  class {nid} {cls}")

    for a, b in sorted(edges):
        lines.append(f"  {_node_id(a)} --> {_node_id(b)}")

    if anchor:
        lines.append(f"  style {_node_id(anchor)} fill:#FFF9C4,stroke:#F57F17,stroke-width:3px;")

    lines.append("```")

    node_rows: List[str] = []
    node_rows.append("| Layer | Tags | Method | Location | Signature |")
    node_rows.append("|-------|------|--------|----------|-----------|")
    for m in sorted(nodes):
        lb = labels.get(m, {}) or {}
        ev = evidence.get(m, {}) or {}
        layer = _md_escape(lb.get("layer", "") or "")
        tags = ",".join(lb.get("tags", []) or [])
        fp = ev.get("file_path") or ""
        line = ev.get("start_line") or 0
        loc = _link_file(fp, line, text=f"{fp}:{line}") if fp and line else ""
        sig = _md_escape(ev.get("signature", "") or "")
        node_rows.append(
            f"| `{layer}` | `{_md_escape(tags)}` | `{_md_escape(m)}` | {loc} | `{sig}` |"
        )

    return "\n".join(lines), node_rows


def write_intent_query_viz(result: Dict, out_dir: str) -> Dict[str, str]:
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    anchors = result.get("anchors", []) or []
    query = result.get("query", "") or ""
    query_slug = _safe_slug(query or "intent_query")

    index_path = os.path.join(out_dir, f"index_{query_slug}.md")
    files: Dict[str, str] = {"index": index_path}

    with open(index_path, "w", encoding="utf-8") as f:
        f.write("# 意图链可视化 (Intent Chain Visualization)\n\n")
        f.write(f"- 生成时间: `{_now_text()}`\n")
        f.write(f"- 需求/意图: `{_md_escape(query)}`\n\n")
        if not anchors:
            f.write("(无候选锚点)\n")
            return files
        f.write("## 锚点列表\n\n")
        for idx, item in enumerate(anchors, start=1):
            anchor = item.get("anchor", "") or ""
            anchor_slug = _safe_slug(_method_display(anchor) or f"anchor_{idx}")
            p = os.path.join(out_dir, f"{idx:02d}_{anchor_slug}.md")
            files[anchor] = p
            f.write(f"- {idx}. [{_md_escape(_method_display(anchor))}]({os.path.basename(p)})\n")

    for idx, item in enumerate(anchors, start=1):
        anchor = item.get("anchor", "") or ""
        anchor_slug = _safe_slug(_method_display(anchor) or f"anchor_{idx}")
        p = os.path.join(out_dir, f"{idx:02d}_{anchor_slug}.md")

        mermaid, node_table = build_mermaid_for_anchor(item)
        with open(p, "w", encoding="utf-8") as f:
            f.write(f"# 锚点 {idx}: {_md_escape(_method_display(anchor))}\n\n")
            f.write(f"- 生成时间: `{_now_text()}`\n")
            f.write(f"- 需求/意图: `{_md_escape(query)}`\n")
            f.write(f"- 锚点方法: `{_md_escape(anchor)}`\n\n")
            f.write("## Mermaid 图\n\n")
            f.write(mermaid + "\n\n")
            f.write("## 节点索引\n\n")
            f.write("\n".join(node_table) + "\n")

    return files
