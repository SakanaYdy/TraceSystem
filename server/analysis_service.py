import os
import json
import dataclasses
import uuid
from typing import Dict, List, Any
from datetime import datetime

# Import analyzers from project root
from analyzer.project_parser import ProjectParser
from analyzer.static_analyzer import StaticAnalyzer
from analyzer.risk_model import RiskModel
from analyzer.call_graph_builder import CallGraphBuilder
from analyzer.feature_discovery import FeatureDiscoverer
from analyzer.tracer import Tracer
from analyzer.parser_registry import ParserRegistry
from analyzer.ast_normalizer import normalize_nodes
from analyzer.cpg_builder import build_cpg
from analyzer.dfg_builder import build_dfg
from analyzer.cfg_builder import build_cfg
from analyzer.kg_builder import build_kg
from analyzer.ir_store import write_ir_outputs
from unused_filter.detector import UnusedInfoFilter
from models.data_models import ProjectAnalysis, AndroidModule, AndroidComponent

class AnalysisService:
    def __init__(self):
        self.last_call_graph = None

    def trace_query(self, query: str) -> Dict[str, Any]:
        if not self.last_call_graph:
            return {"error": "No analysis loaded. Please run analysis first."}
        
        tracer = Tracer(self.last_call_graph)
        return tracer.trace_feature(query)

    def run_analysis(self, project_path: str, output_dir: str) -> Dict[str, Any]:
        """
        Orchestrates the full analysis pipeline and saves results to output_dir.
        """
        print(f"Starting analysis for: {project_path}")
        os.makedirs(output_dir, exist_ok=True)
        run_id = uuid.uuid4().hex
        schema_version = "v2"

        # 1. Parse Project
        parser = ProjectParser(project_path)
        modules = parser.parse_modules()
        
        project_analysis = ProjectAnalysis(project_path=project_path)
        for m in modules:
            project_analysis.add_module(m)

        registry = ParserRegistry()
        raw_nodes, parse_report = registry.parse_project(project_path)
        normalized_nodes = normalize_nodes(raw_nodes)
        cpg_nodes, cpg_edges = build_cpg(normalized_nodes)
        dfg_edges = build_dfg(normalized_nodes)
        cfg_edges = build_cfg(normalized_nodes)
        
        # Write DFG edges
        with open(os.path.join(output_dir, "dfg_edges.json"), "w", encoding="utf-8") as f:
            json.dump({
                "schema_version": schema_version,
                "run_id": run_id,
                "edges": dfg_edges
            }, f, indent=2, ensure_ascii=False)

        # Write CFG edges
        with open(os.path.join(output_dir, "cfg_edges.json"), "w", encoding="utf-8") as f:
            json.dump({
                "schema_version": schema_version,
                "run_id": run_id,
                "edges": cfg_edges
            }, f, indent=2, ensure_ascii=False)

        # Generate Node Index for Visualization
        node_index = {}
        for n in normalized_nodes:
            nid = n.get('id')
            if not nid: continue
            
            label = n.get('text', '')
            if not label:
                # Fallback label logic
                ntype = n.get('type', 'unknown')
                if ntype.endswith('_declaration') or ntype.endswith('_definition'):
                    # Try to find name child
                    # This is complex without child map, but let's try 'name' field if normalized
                    label = n.get('name', ntype)
                else:
                    label = ntype
            
            # Truncate long labels
            if len(label) > 30:
                label = label[:27] + "..."
                
            node_index[nid] = {
                "label": label,
                "type": n.get('type', 'unknown'),
                "file": n.get('span', {}).get('file', ''),
                "line": n.get('span', {}).get('start_line', 0)
            }
            
        with open(os.path.join(output_dir, "node_index.json"), "w", encoding="utf-8") as f:
            json.dump(node_index, f, indent=2, ensure_ascii=False)

        write_ir_outputs(output_dir, normalized_nodes, parse_report, cpg_nodes, cpg_edges, run_id, schema_version)

        # 2. Static Analysis
        static_analyzer = StaticAnalyzer()
        for m in modules:
            static_analyzer.analyze_module(m)

        # 3. Risk Analysis
        risk_model = RiskModel()
        risk_model.evaluate(project_analysis)
        
        # Save Risk Report
        risk_data = self._format_risk_report(project_analysis)
        with open(os.path.join(output_dir, "risk_report.json"), "w", encoding="utf-8") as f:
            json.dump(risk_data, f, indent=2, ensure_ascii=False)

        # 4. Call Graph & Features (Optional for MVP but good to have)
        cg_builder = CallGraphBuilder()
        call_graph = cg_builder.build(modules)
        self.last_call_graph = call_graph

        call_graph_edges = []
        for caller, callees in call_graph.edges.items():
            for callee in callees:
                call_graph_edges.append({
                    "caller": caller,
                    "callee": callee,
                    "confidence": 0.5,
                    "evidence": "heuristic",
                })
        with open(os.path.join(output_dir, "call_graph_edges_v2.json"), "w", encoding="utf-8") as f:
            json.dump({
                "schema_version": schema_version,
                "run_id": run_id,
                "edges": call_graph_edges
            }, f, indent=2, ensure_ascii=False)
        
        discoverer = FeatureDiscoverer(project_root=project_path, modules=modules, call_graph=call_graph)
        feature_catalog = discoverer.discover()
        discoverer.write_reports(feature_catalog, output_dir) # Writes feature_catalog.json and .md

        # 6. Knowledge Graph (M10)
        # Prepare project structure for KG
        proj_struct_dict = {
            "modules": [{"name": m.name, "path": m.path} for m in modules]
        }
        kg_data = build_kg(cpg_nodes, feature_catalog, proj_struct_dict)
        with open(os.path.join(output_dir, "knowledge_graph.json"), "w", encoding="utf-8") as f:
            json.dump(kg_data, f, indent=2, ensure_ascii=False)

        # 5. Unused Resources
        unused_filter = UnusedInfoFilter(project_path)
        # Note: UnusedInfoFilter re-runs parsing internally, which is inefficient but safe for now.
        # Ideally refactor UnusedInfoFilter to accept modules/call_graph.
        # But looking at detector.py, it calls its own parser. We'll use it as is for robustness.
        try:
            unused_data = unused_filter.analyze()
            with open(os.path.join(output_dir, "unused_report.json"), "w", encoding="utf-8") as f:
                json.dump(unused_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Unused filter failed: {e}")
            unused_data = {"error": str(e)}

        return {
            "status": "completed",
            "risk_report": "risk_report.json",
            "unused_report": "unused_report.json",
            "feature_catalog": "feature_catalog.json",
            "run_id": run_id,
            "schema_version": schema_version,
            "timestamp": datetime.now().isoformat()
        }

    def _format_risk_report(self, project: ProjectAnalysis) -> Dict[str, Any]:
        """
        Formats the risk analysis results into a JSON structure suitable for frontend.
        """
        report = {
            "global_risks": project.global_risks,
            "modules": []
        }

        for name, module in project.modules.items():
            mod_data = {
                "name": name,
                "permissions": module.permissions,
                "risky_components": []
            }
            
            for comp in module.components:
                if comp.risk_score > 0:
                    mod_data["risky_components"].append({
                        "name": comp.name,
                        "type": comp.type,
                        "score": comp.risk_score,
                        "reasons": comp.risk_reasons
                    })
            
            # Sort risky components by score descending
            mod_data["risky_components"].sort(key=lambda x: x["score"], reverse=True)
            report["modules"].append(mod_data)

        return report
