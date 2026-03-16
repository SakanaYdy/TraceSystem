from typing import List, Dict, Set, Tuple
import math

class PathRanker:
    """
    Ranks execution paths based on structural importance, data flow relevance,
    and semantic similarity to the user query (if provided).
    
    Implements M9: Graph-based Path Ranking.
    """
    def __init__(self, call_graph_nodes: Dict[str, Dict]):
        self.nodes = call_graph_nodes
        # Critical tags that increase path score
        self.critical_tags = {
            "network": 2.0,
            "db": 2.0,
            "storage": 1.5,
            "ui_writeback": 1.5,
            "auth": 1.5,
            "crypto": 1.5
        }
        # Noise tags that decrease path score
        self.noise_tags = {
            "log": 0.5,
            "util": 0.8,
            "wrapper": 0.8
        }

    def rank_paths(self, paths: List[List[str]], query_terms: List[str] = None) -> List[Dict]:
        """
        Scoring logic:
        Score = (StructuralScore + SemanticScore) / (PathLength ^ 0.5)
        
        StructuralScore: Sum of node weights (critical nodes boost score).
        SemanticScore: Overlap between query terms and node signatures.
        """
        ranked = []
        for path in paths:
            if not path:
                continue
            
            struct_score = 0.0
            semantic_score = 0.0
            
            for node_id in path:
                node = self.nodes.get(node_id, {})
                
                # 1. Structural Score
                node_score = 1.0 # Base score
                tags = self._get_node_tags(node)
                for tag in tags:
                    if tag in self.critical_tags:
                        node_score *= self.critical_tags[tag]
                    elif tag in self.noise_tags:
                        node_score *= self.noise_tags[tag]
                struct_score += node_score
                
                # 2. Semantic Score (if query provided)
                if query_terms:
                    sig = str(node.get("signature", "")).lower()
                    name = str(node.get("name", "")).lower()
                    for term in query_terms:
                        if term in name:
                            semantic_score += 2.0
                        elif term in sig:
                            semantic_score += 1.0

            # 3. Length Penalty (Prefer shorter, concise paths, but not too short)
            # We use sqrt(length) to penalize very long paths but not linearly.
            length = len(path)
            length_factor = math.sqrt(length) if length > 0 else 1.0
            
            final_score = (struct_score + semantic_score) / length_factor
            
            ranked.append({
                "path": path,
                "score": round(final_score, 2),
                "details": {
                    "struct": round(struct_score, 2),
                    "semantic": round(semantic_score, 2),
                    "length": length
                }
            })
            
        # Sort by score descending
        ranked.sort(key=lambda x: x["score"], reverse=True)
        return ranked

    def _get_node_tags(self, node: Dict) -> List[str]:
        # This assumes 'tags' are populated in CPG/CallGraph nodes
        # If not, we might need to re-derive them or use FeatureDiscovery logic.
        # For now, safe get.
        return node.get("tags", [])
