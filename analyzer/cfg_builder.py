import json
from typing import Dict, List, Optional, Set

class CFGBuilder:
    """
    Builds Control Flow Graph (CFG) edges based on AST nodes.
    Constructs 'FLOWS_TO' edges between statements.
    """
    def __init__(self):
        self.edges: List[Dict] = []
        # Common control flow node types across languages (Tree-sitter based)
        self.control_flow_types = {
            'if_statement', 'for_statement', 'while_statement', 'do_statement',
            'switch_statement', 'try_statement', 'return_statement', 'throw_statement',
            'break_statement', 'continue_statement'
        }
        self.block_types = {
            'block', 'compound_statement', 'method_body', 'function_body'
        }

    def build(self, nodes: List[Dict]) -> List[Dict]:
        self.edges = []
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
        # Sort nodes to approximate execution order (top-down)
        nodes.sort(key=lambda x: (x.get('span', {}).get('start_line', 0), x.get('span', {}).get('start_col', 0)))
        
        # Identify function/method bodies to limit CFG scope (Intra-procedural)
        for node in nodes:
            if self._is_function_body(node):
                self._build_cfg_for_block(node, node_map)

    def _is_function_body(self, node: Dict) -> bool:
        t = node.get('type', '')
        # Check if node is a block that is likely a function body
        # This is a heuristic; ideally we check the parent. 
        # But since we iterate all nodes, we can just treat any 'block' as a scope.
        return t in self.block_types

    def _build_cfg_for_block(self, block_node: Dict, node_map: Dict[str, Dict]):
        children_ids = block_node.get('children', [])
        if not children_ids:
            return

        # Filter children that are statements (ignore comments, etc.)
        statements = []
        for cid in children_ids:
            child = node_map.get(cid)
            if child and self._is_statement(child):
                statements.append(child)

        # Connect sequential statements
        for i in range(len(statements) - 1):
            curr = statements[i]
            next_stmt = statements[i+1]
            
            # Basic sequential flow: curr -> next
            # TODO: Handle control flow divergence (if/loop) more precisely.
            # For this MVP, we connect sequential statements, 
            # and add special handling for returns to NOT flow to next.
            
            if not self._is_terminal(curr):
                self._add_edge(curr['id'], next_stmt['id'])

            # If current is a container (like if/loop), we should also look inside.
            # But since we iterate all blocks recursively (if 'block' is in types), 
            # inner blocks will be handled when the loop reaches them as 'block' nodes.
            # Here we just handle the high-level flow.

    def _is_statement(self, node: Dict) -> bool:
        # Heuristic: anything that's not a comment or purely structural punctuation
        t = node.get('type', '')
        return not (t.endswith('comment') or t in [';', '{', '}'])

    def _is_terminal(self, node: Dict) -> bool:
        t = node.get('type', '')
        return t in ['return_statement', 'throw_statement']

    def _add_edge(self, src: str, dst: str):
        self.edges.append({
            "src": src,
            "dst": dst,
            "type": "FLOWS_TO",
            "confidence": 0.8
        })

def build_cfg(nodes: List[Dict]) -> List[Dict]:
    builder = CFGBuilder()
    return builder.build(nodes)
