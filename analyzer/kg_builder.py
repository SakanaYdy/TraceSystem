import json
from typing import Dict, List, Any

class KGBuilder:
    """
    Builds a high-level Knowledge Graph (KG) connecting Features, Modules, Files, and Code Entities.
    """
    def __init__(self):
        self.nodes: List[Dict] = []
        self.edges: List[Dict] = []
        self.node_index: Dict[str, Dict] = {}

    def build(self, 
              cpg_nodes: List[Dict], 
              feature_catalog: Dict[str, Any], 
              project_structure: Dict[str, Any]) -> Dict[str, Any]:
        
        self.nodes = []
        self.edges = []
        self.node_index = {}

        # 1. Import CPG Nodes (Code Entities)
        # Filter for high-level entities (File, Class, Method) to keep KG manageable
        # Or import all if we want full granularity. For M10, let's focus on structural entities.
        for node in cpg_nodes:
            kind = node.get("kind", "")
            if kind in ["file", "class_declaration", "method_declaration", "function_definition"]:
                self._add_node(node)

        # 2. Import Modules from Project Structure
        modules = project_structure.get("modules", [])
        for mod in modules:
            mod_id = f"module:{mod.get('name')}"
            self._add_node({
                "id": mod_id,
                "kind": "module",
                "name": mod.get("name"),
                "path": mod.get("path")
            })
            # Link Module -> File
            # This requires file paths to be matched. 
            # Heuristic: check if file path starts with module path
            mod_path = mod.get("path", "")
            if mod_path:
                for node in self.nodes:
                    if node.get("kind") == "file":
                        file_path = node.get("location", {}).get("file", "")
                        # Simple path check
                        if file_path and mod_path in file_path: # simplified check
                            self._add_edge(mod_id, node["id"], "CONTAINS")

        # 3. Import Features from Catalog
        features = feature_catalog.get("features", [])
        for feat in features:
            feat_id = f"feature:{feat.get('id')}"
            self._add_node({
                "id": feat_id,
                "kind": "feature",
                "name": feat.get("name"),
                "description": feat.get("description")
            })
            
            # Link Feature -> Code Anchors
            anchors = feat.get("anchors", [])
            for anchor in anchors:
                # anchor is usually a method signature or name
                # Try to find matching method node in CPG
                target_id = self._find_node_by_signature(anchor)
                if target_id:
                    self._add_edge(feat_id, target_id, "IMPLEMENTED_BY")

        return {
            "nodes": self.nodes,
            "edges": self.edges
        }

    def _add_node(self, node: Dict):
        nid = node.get("id")
        if nid and nid not in self.node_index:
            self.nodes.append(node)
            self.node_index[nid] = node

    def _add_edge(self, src: str, dst: str, rel_type: str):
        self.edges.append({
            "src": src,
            "dst": dst,
            "type": rel_type
        })

    def _find_node_by_signature(self, signature: str) -> str:
        # Heuristic search
        # In CPG, 'signature' field stores the name/text
        for nid, node in self.node_index.items():
            if node.get("kind") in ["method_declaration", "function_definition"]:
                if signature in node.get("signature", ""):
                    return nid
        return ""

def build_kg(cpg_nodes: List[Dict], feature_catalog: Dict, project_structure: Dict) -> Dict:
    builder = KGBuilder()
    return builder.build(cpg_nodes, feature_catalog, project_structure)
