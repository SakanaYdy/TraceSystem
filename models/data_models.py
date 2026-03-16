from dataclasses import dataclass, field
import hashlib
from typing import List, Dict, Optional, Set

@dataclass
class AndroidComponent:
    name: str
    type: str  # 'Activity', 'Service', 'Receiver', 'Provider'
    exported: bool = False
    permissions: List[str] = field(default_factory=list)
    lifecycle_methods: List[str] = field(default_factory=list)
    risk_score: int = 0
    risk_reasons: List[str] = field(default_factory=list)

@dataclass
class AndroidModule:
    name: str
    path: str
    components: List[AndroidComponent] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    permissions: List[str] = field(default_factory=list)

@dataclass
class MethodNode:
    name: str
    class_name: str
    package_name: str
    signature: str = ""
    start_line: int = 0
    end_line: int = 0
    file_path: str = ""
    
    @property
    def full_name(self):
        base = f"{self.package_name}.{self.class_name}.{self.name}"
        sig = (self.signature or "").strip()
        if not sig:
            return base
        norm = " ".join(sig.split())
        h = hashlib.sha1(norm.encode("utf-8", errors="ignore")).hexdigest()[:10]
        return f"{base}#{h}"

    @property
    def qualified_name(self):
        return f"{self.package_name}.{self.class_name}.{self.name}"

@dataclass
class TracePath:
    start_node: str
    end_node: str
    nodes: List[str] = field(default_factory=list)

@dataclass
class CallGraph:
    nodes: Dict[str, MethodNode] = field(default_factory=dict) # full_name -> MethodNode
    edges: Dict[str, Set[str]] = field(default_factory=dict) # caller_full_name -> set(callee_full_names)
    reverse_edges: Dict[str, Set[str]] = field(default_factory=dict) # callee_full_name -> set(caller_full_names)
    stats: Dict = field(default_factory=dict)

    def add_node(self, node: MethodNode):
        self.nodes[node.full_name] = node

    def add_edge(self, caller: str, callee: str):
        if caller not in self.edges:
            self.edges[caller] = set()
        self.edges[caller].add(callee)
        
        if callee not in self.reverse_edges:
            self.reverse_edges[callee] = set()
        self.reverse_edges[callee].add(caller)

@dataclass
class ProjectAnalysis:
    project_path: str
    modules: Dict[str, AndroidModule] = field(default_factory=dict)
    global_risks: List[str] = field(default_factory=list)
    call_graph: CallGraph = field(default_factory=CallGraph)
    
    def add_module(self, module: AndroidModule):
        self.modules[module.name] = module
