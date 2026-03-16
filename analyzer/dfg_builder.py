import json
from typing import Dict, List, Optional, Set

class DFGBuilder:
    """
    Builds Data Flow Graph (DFG) edges based on AST nodes.
    Currently implements a simplified intra-procedural Def-Use chain analysis.
    """
    def __init__(self):
        self.edges: List[Dict] = []

    def build(self, nodes: List[Dict]) -> List[Dict]:
        """
        Build Data Flow Graph edges (Def-Use chains).
        Returns a list of edge dictionaries.
        """
        self.edges = []
        # Group nodes by file to process intra-procedural flow
        files: Dict[str, List[Dict]] = {}
        node_map: Dict[str, Dict] = {n['id']: n for n in nodes if n.get('id')}
        
        for n in nodes:
            file_path = n.get('span', {}).get('file', '')
            if file_path:
                files.setdefault(file_path, []).append(n)

        for file_path, file_nodes in files.items():
            self._process_file(file_nodes, node_map)
            
        return self.edges

    def _process_file(self, nodes: List[Dict], node_map: Dict[str, Dict]):
        # Simple top-down scan for variable definitions and usages
        # This is a heuristic approach, assuming sequential execution.
        
        # Sort nodes by position
        nodes.sort(key=lambda x: (x.get('span', {}).get('start_line', 0), x.get('span', {}).get('start_col', 0)))
        
        # Track definitions: var_name -> node_id
        current_scope_defs: Dict[str, str] = {} 
        
        for node in nodes:
            node_type = node.get('type', '')
            text = node.get('text', '')
            node_id = node.get('id')
            
            if not node_id:
                continue

            # 1. Check for Definition (Assignment)
            if self._is_definition(node):
                var_name = self._extract_variable_name(node, node_map)
                # print(f"DEBUG: Found def candidate {node_type} text='{text[:20]}' -> var='{var_name}'")
                if var_name:
                    current_scope_defs[var_name] = node_id
                    
            # 2. Check for Usage (Identifier)
            elif self._is_usage(node):
                var_name = text.strip()
                if not var_name:
                    # If identifier text is empty (parser limitation), check children?
                    # Identifiers are usually leaves. If leaf text is missing, we are stuck.
                    # But wait, parser_registry extracts text for LEAVES. Identifier IS a leaf.
                    # So identifier text should be there.
                    pass
                
                if var_name and var_name in current_scope_defs:
                    # print(f"DEBUG: Found usage {var_name} linked to {current_scope_defs[var_name]}")
                    def_node_id = current_scope_defs[var_name]
                    # Create DFG edge: Definition -> Usage
                    if def_node_id != node_id: # Avoid self-loop if logic is loose
                        self.edges.append({
                            "src": def_node_id,
                            "dst": node_id,
                            "type": "DATAFLOW",
                            "label": var_name
                        })

    def _is_definition(self, node: Dict) -> bool:
        # Heuristic for assignment/definition nodes across languages
        t = node.get('type', '')
        return t in [
            'assignment_expression', 'variable_declarator', 'local_variable_declaration', 
            'assignment', 'short_var_declaration', 'field_declaration'
        ]

    def _extract_variable_name(self, node: Dict, node_map: Dict[str, Dict]) -> Optional[str]:
        # Try to find the first identifier child
        children_ids = node.get('children', [])
        for cid in children_ids:
            child = node_map.get(cid)
            if child and child.get('type') == 'identifier':
                # Return the text of the identifier
                return child.get('text', '').strip()
        
        # Fallback to text parsing if no child identifier found (e.g. if structure is flat)
        text = node.get('text', '')
        if '=' in text:
            left_side = text.split('=')[0].strip()
            return left_side.split()[-1]
            
        return None

    def _is_usage(self, node: Dict) -> bool:
        return node.get('type') == 'identifier'

def build_dfg(nodes: List[Dict]) -> List[Dict]:
    builder = DFGBuilder()
    return builder.build(nodes)
