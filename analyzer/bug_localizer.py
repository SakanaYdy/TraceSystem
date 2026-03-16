import os
import re
import subprocess
from typing import List, Dict, Tuple, Optional
from analyzer.tracer import Tracer
from models.data_models import CallGraph, MethodNode

class BugLocalizer:
    def __init__(self, tracer: Tracer, project_root: Optional[str] = None):
        self.tracer = tracer
        self.call_graph = tracer.call_graph
        self.project_root = os.path.abspath(project_root) if project_root else None
        self._git_root = self._find_git_root(self.project_root) if self.project_root else None
        self._git_file_commit_cache: Dict[str, int] = {}

    def parse_stacktrace(self, stacktrace_text: str, max_frames: int = 30) -> List[str]:
        if not stacktrace_text:
            return []

        frames: List[str] = []
        pattern = re.compile(r'^\s*at\s+([\w\.$]+)\.([$\w<>]+)\s*\(', re.IGNORECASE)
        for line in stacktrace_text.splitlines():
            m = pattern.search(line)
            if not m:
                continue
            cls = m.group(1)
            method = m.group(2)

            if method.startswith("access$") or method.startswith("lambda$"):
                continue

            cls = cls.split("$", 1)[0]
            full = f"{cls}.{method}"
            frames.append(full)
            if len(frames) >= max_frames:
                break

        resolved: List[str] = []
        for full in frames:
            direct = [n for n in self.call_graph.nodes.keys() if (n.split("#", 1)[0] == full)]
            if direct:
                resolved.append(sorted(direct)[0])
                continue
            cls_method = full.rsplit(".", 1)
            if len(cls_method) != 2:
                continue
            cls_part, method_part = cls_method
            candidates = [
                n for n in self.call_graph.nodes.keys()
                if (n.split("#", 1)[0].endswith("." + method_part)) and (("." + cls_part + ".") in (n.split("#", 1)[0] + "."))
            ]
            if candidates:
                resolved.append(sorted(candidates)[0])

        return resolved

    def localize(
        self,
        crash_method: str,
        stack_methods: Optional[List[str]] = None,
        enable_git_evidence: bool = True,
        git_commit_limit: int = 100
    ) -> List[Dict]:
        """
        Identifies potential root causes for a crash at `crash_method`.
        Returns a list of candidate methods with scores and reasons.
        """
        stack_methods = stack_methods or []
        stack_methods = [m for m in stack_methods if m in self.call_graph.nodes]

        crash_targets: List[Tuple[str, int]] = []
        if crash_method:
            crash_targets.append((crash_method, 0))
        for i, m in enumerate(stack_methods[:6]):
            if m != crash_method:
                crash_targets.append((m, i + 1))

        paths: List[Tuple[str, int]] = []
        for target, frame_idx in crash_targets:
            trace_result = self.tracer.trace_impact(target, depth=8)
            for p in trace_result.get("impact_paths", []) or []:
                paths.append((p, frame_idx))
        
        candidates = {} # method_full_name -> score info
        
        if not paths:
            # If no paths found (maybe it's a root itself or isolated), return itself
            candidates[crash_method] = {
                "name": crash_method,
                "score": 10,
                "reasons": ["Crash Point (No upstream callers found)"],
                "distance": 0,
                "stack_hits": 1 if crash_method in stack_methods else 0,
                "stack_min_frame": 0 if crash_method in stack_methods else -1
            }
        
        for path_str, frame_idx in paths:
            # Path is "Caller <- ... <- CrashMethod" (from tracer output format)
            # Actually Tracer.trace_impact returns "RootCaller -> ... -> Target" string representation? 
            # Let's check Tracer.trace_impact implementation.
            # It returns "Caller <- ... <- Target".
            # So the FIRST element in the string split is the furthest upstream.
            
            nodes = path_str.split(" <- ")
            # Nodes are [CrashMethod, DirectCaller, ..., RootCaller] due to Tracer implementation
            
            # Distance from crash (CrashMethod is index 0)
            for i, node_name in enumerate(nodes):
                distance = i
                
                if node_name not in candidates:
                    candidates[node_name] = {
                        "name": node_name,
                        "score": 0,
                        "reasons": [],
                        "distance": distance,
                        "stack_hits": 0,
                        "stack_min_frame": -1
                    }
                
                # Scoring Logic
                score = 0
                reasons = []
                
                # Factor 1: Distance decay
                # Usually root cause is not immediately at crash, but not too far. 
                # Let's say distance 1-3 is sweet spot.
                if 1 <= distance <= 3:
                    score += 5
                    reasons.append("Proximity to crash (Distance 1-3)")
                elif distance > 3:
                    score += 2
                    reasons.append("Upstream logic")
                elif distance == 0:
                    score += 3
                    reasons.append("Crash Point")

                # Factor 2: Complexity/Risk (Mocked based on name keywords for now)
                # In real V3, we would look up Component risk score
                if "Activity" in node_name or "Service" in node_name:
                    score += 2
                    reasons.append("Component Boundary")
                
                if "Logic" in node_name or "Manager" in node_name or "Helper" in node_name:
                    score += 3
                    reasons.append("Business Logic Module")

                if frame_idx > 0:
                    bonus = max(0, 5 - frame_idx)
                    if bonus:
                        score += bonus
                        reasons.append(f"StackTrace Context (Frame {frame_idx})")

                if node_name in stack_methods:
                    candidates[node_name]["stack_hits"] += 1
                    candidates[node_name]["stack_min_frame"] = (
                        frame_idx if candidates[node_name]["stack_min_frame"] < 0
                        else min(candidates[node_name]["stack_min_frame"], frame_idx)
                    )
                    score += 6
                    reasons.append("Appears in StackTrace")

                # Update candidate
                candidates[node_name]["score"] += score
                candidates[node_name]["reasons"].extend(reasons)
                # Deduplicate reasons
                candidates[node_name]["reasons"] = list(set(candidates[node_name]["reasons"]))

        for cand in candidates.values():
            node = self.call_graph.nodes.get(cand["name"])
            if node:
                cand["file_path"] = node.file_path
                cand["start_line"] = node.start_line
                cand["end_line"] = node.end_line
                cand["signature"] = node.signature
            else:
                cand["file_path"] = ""
                cand["start_line"] = 0
                cand["end_line"] = 0
                cand["signature"] = ""

            cand["git_commits"] = 0
            if enable_git_evidence and self._git_root and cand.get("file_path"):
                cand["git_commits"] = self._get_git_commit_count(cand["file_path"], limit=git_commit_limit)
                if cand["git_commits"] >= 10:
                    cand["score"] += 3
                    cand["reasons"].append("High Change Frequency (Git)")
                elif cand["git_commits"] >= 5:
                    cand["score"] += 1
                    cand["reasons"].append("Recent Changes (Git)")

        # Sort by score desc
        sorted_candidates = sorted(candidates.values(), key=lambda x: x['score'], reverse=True)
        return sorted_candidates[:5] # Return Top-5

    def _find_git_root(self, start_path: Optional[str]) -> Optional[str]:
        if not start_path:
            return None
        cur = os.path.abspath(start_path)
        while True:
            if os.path.isdir(os.path.join(cur, ".git")):
                return cur
            parent = os.path.dirname(cur)
            if parent == cur:
                return None
            cur = parent

    def _get_git_commit_count(self, file_path: str, limit: int = 100) -> int:
        if not self._git_root:
            return 0
        if file_path in self._git_file_commit_cache:
            return self._git_file_commit_cache[file_path]

        try:
            rel = os.path.relpath(file_path, self._git_root)
        except Exception:
            rel = file_path

        try:
            cmd = ["git", "log", "-n", str(limit), "--pretty=oneline", "--", rel]
            res = subprocess.run(cmd, cwd=self._git_root, capture_output=True, text=True, timeout=8)
            if res.returncode != 0:
                count = 0
            else:
                out = (res.stdout or "").strip()
                count = 0 if not out else len(out.splitlines())
        except Exception:
            count = 0

        self._git_file_commit_cache[file_path] = count
        return count
