import os
import sys
import json

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from server.analysis_service import AnalysisService

def main():
    project_path = r"d:\nju\源代码解析\SourceCode\test\smartplanner"
    output_dir = r"d:\nju\源代码解析\TraceSystem\output"
    
    print(f"Running analysis on: {project_path}")
    print(f"Output directory: {output_dir}")
    
    if not os.path.exists(project_path):
        print(f"Error: Project path does not exist: {project_path}")
        return

    service = AnalysisService()
    try:
        result = service.run_analysis(project_path, output_dir)
        print("Analysis completed successfully!")
        print(json.dumps(result, indent=2))
        
        # Verification
        expected_files = [
            "dfg_edges.json",
            "cfg_edges.json",
            "knowledge_graph.json",
            "feature_catalog.json",
            "call_graph_edges_v2.json",
            "risk_report.json"
        ]
        
        print("\nVerifying output files:")
        all_exist = True
        for f in expected_files:
            fp = os.path.join(output_dir, f)
            if os.path.exists(fp):
                size = os.path.getsize(fp)
                print(f"[OK] {f} ({size} bytes)")
            else:
                print(f"[MISSING] {f}")
                all_exist = False
        
        if all_exist:
            print("\nAll expected files generated.")
        else:
            print("\nSome files are missing.")

    except Exception as e:
        print(f"Analysis failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
