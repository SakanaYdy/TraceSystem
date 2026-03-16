from typing import Dict, List


def normalize_nodes(raw_nodes: List[Dict]) -> List[Dict]:
    normalized: List[Dict] = []
    for node in raw_nodes:
        normalized.append({
            "id": node.get("id"),
            "type": node.get("type") or "unknown",
            "text": node.get("text") or "",
            "span": {
                "file": node.get("file") or "",
                "start_line": int(node.get("start_line") or 0),
                "end_line": int(node.get("end_line") or 0),
                "start_col": int(node.get("start_col") or 0),
                "end_col": int(node.get("end_col") or 0),
            },
            "children": list(node.get("children") or []),
            "lang": node.get("lang") or "unknown",
        })
    return normalized
