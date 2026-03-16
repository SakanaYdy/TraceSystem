import json
import os
from typing import Dict, List, Tuple


def write_json(path: str, payload: Dict):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def write_ir_outputs(output_dir: str, normalized_nodes: List[Dict], parse_report: List[Dict], cpg_nodes: List[Dict], cpg_edges: List[Dict], run_id: str, schema_version: str):
    os.makedirs(output_dir, exist_ok=True)
    write_json(os.path.join(output_dir, "normalized_ast.json"), {
        "schema_version": schema_version,
        "run_id": run_id,
        "nodes": normalized_nodes,
    })
    write_json(os.path.join(output_dir, "parse_report.json"), {
        "schema_version": schema_version,
        "run_id": run_id,
        "languages": parse_report,
    })
    write_json(os.path.join(output_dir, "cpg_nodes.json"), {
        "schema_version": schema_version,
        "run_id": run_id,
        "nodes": cpg_nodes,
    })
    write_json(os.path.join(output_dir, "cpg_edges.json"), {
        "schema_version": schema_version,
        "run_id": run_id,
        "edges": cpg_edges,
    })
    write_json(os.path.join(output_dir, "ir_meta.json"), {
        "schema_version": schema_version,
        "run_id": run_id,
        "outputs": ["normalized_ast.json", "parse_report.json", "cpg_nodes.json", "cpg_edges.json"],
    })
