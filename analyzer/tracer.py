from typing import List, Dict, Set, Optional, Any
from models.data_models import CallGraph, MethodNode, TracePath

class Tracer:
    def __init__(self, call_graph: CallGraph):
        self.call_graph = call_graph
        self.noise_prefixes = ("get", "set", "is", "has")
        self.noise_exact = {
            "toString", "hashCode", "equals", "size", "length", "isEmpty",
            "iterator", "valueOf", "ordinal", "name", "clone", "copy",
            "getId", "getText", "setText", "getContext", "getResources"
        }

    def _simple_name(self, full_name: str) -> str:
        s = str(full_name or "")
        if "(" in s:
            s = s.split("(", 1)[0]
        return s.split(".")[-1] if s else ""

    def _is_noise_method(self, full_name: str) -> bool:
        name = self._simple_name(full_name)
        if not name:
            return False
        if name in self.noise_exact:
            return True
        if name.startswith(self.noise_prefixes) and len(name) <= 12:
            return True
        return False

    def trace_impact(self, target_method_full_name: str, depth: int = 5) -> Dict[str, Any]:
        """
        Finds who calls the target method (Reverse Trace).
        Returns a tree-like structure or list of paths.
        """
        impact_paths = []
        raw_paths = []
        visited = set()
        
        # Simple BFS for impact (reverse edges)
        queue = [(target_method_full_name, [target_method_full_name])] # (current, path)
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) > depth:
                continue
                
            callers = self.call_graph.reverse_edges.get(current, set())
            
            if not callers:
                # End of a chain (Root caller)
                if len(path) > 1:
                    impact_paths.append(" <- ".join(path))
                    raw_paths.append(path)
            
            for caller in callers:
                if self._is_noise_method(caller):
                    continue
                if caller not in path: # Avoid cycles
                    new_path = path + [caller]
                    queue.append((caller, new_path))
                    
        return {
            "target": target_method_full_name,
            "impact_paths": impact_paths,
            "raw_paths": raw_paths
        }

    def trace_execution(self, start_method_full_name: str, depth: int = 5) -> Dict[str, Any]:
        """
        Finds what the target method calls (Forward Trace).
        """
        execution_paths = []
        raw_paths = []
        
        queue = [(start_method_full_name, [start_method_full_name])]
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) > depth:
                continue
                
            callees = self.call_graph.edges.get(current, set())
            
            if not callees:
                if len(path) > 1:
                    execution_paths.append(" -> ".join(path))
                    raw_paths.append(path)
            
            for callee in callees:
                if self._is_noise_method(callee):
                    continue
                if callee not in path:
                    new_path = path + [callee]
                    queue.append((callee, new_path))
                    
        return {
            "start": start_method_full_name,
            "execution_paths": execution_paths,
            "raw_paths": raw_paths
        }

    def find_entry_points(self) -> List[str]:
        """
        Identify potential entry points (methods with no callers, or specific Lifecycle methods).
        """
        entry_points = []
        entry_names = {"onCreate", "onStart", "onResume", "onClick", "onReceive", "onStartCommand", "onHandleIntent"}
        for name, node in self.call_graph.nodes.items():
            if node.name in entry_names:
                entry_points.append(name)
        return entry_points

    def trace_feature(self, description: str, max_paths: int = 10, depth: int = 5) -> Dict:
        """
        Trace paths relevant to a feature description.
        Strategy: Find anchors matching keywords, then trace up/down.
        """
        keywords = [w.lower() for w in description.split() if len(w) > 2]
        if not keywords:
            return {"description": description, "traces": []}
            
        # 1. Find anchors
        anchors = []
        for name, node in self.call_graph.nodes.items():
            if self._is_noise_method(name):
                continue
            simple_name = node.name.lower()
            cls_name = node.class_name.split('.')[-1].split('$')[-1].lower()
            
            score = 0
            for kw in keywords:
                if kw in simple_name: score += 3
                if kw in cls_name: score += 1
            
            if score > 0:
                anchors.append((name, score))
        
        anchors.sort(key=lambda x: x[1], reverse=True)
        # Filter duplicates or too many anchors
        top_anchors = [x[0] for x in anchors[:20]]
        
        results = []
        
        # 2. Trace context for each anchor
        for anchor in top_anchors:
            up = self.trace_impact(anchor, depth=3)
            down = self.trace_execution(anchor, depth=3)
            
            results.append({
                "anchor": anchor,
                "score": next(x[1] for x in anchors if x[0] == anchor),
                "upstream": up.get("impact_paths", [])[:5],
                "downstream": down.get("execution_paths", [])[:5]
            })
            
        return {
            "description": description,
            "traces": results[:max_paths]
        }
