from typing import Dict, List, Tuple


def build_cpg(normalized_nodes: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    nodes: List[Dict] = []
    edges: List[Dict] = []
    for node in normalized_nodes:
        nodes.append({
            "id": node.get("id"),
            "kind": node.get("type"),
            "signature": node.get("text") or "",
            "location": node.get("span") or {},
            "lang": node.get("lang") or "unknown",
        })
        for child in node.get("children") or []:
            edges.append({
                "src": node.get("id"),
                "dst": child,
                "type": "CONTAINS",
                "confidence": 0.5,
            })
    return nodes, edges
