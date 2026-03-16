import os
import re
from typing import List, Dict, Optional
from models.data_models import AndroidModule, AndroidComponent

class StaticAnalyzer:
    def __init__(self):
        pass

    def analyze_module(self, module: AndroidModule):
        """
        Scans source code in the module to enrich component information.
        """
        # Map class names to component objects for quick lookup
        # Need to handle full package names vs simple names
        # For now, we'll try to match by simple name if package matches or just simple name unique
        
        # 1. Build a map of Source Files
        source_files = self._find_source_files(module.path)
        
        for file_path in source_files:
            self._analyze_file(file_path, module)

    def _find_source_files(self, module_path: str) -> List[str]:
        src_dir = os.path.join(module_path, 'src', 'main')
        files = []
        if os.path.exists(src_dir):
            for root, _, filenames in os.walk(src_dir):
                for f in filenames:
                    if f.endswith('.java') or f.endswith('.kt'):
                        files.append(os.path.join(root, f))
        return files

    def _analyze_file(self, file_path: str, module: AndroidModule):
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
            # 1. Identify Package
            package_match = re.search(r'package\s+([\w\.]+)', content)
            package_name = package_match.group(1) if package_match else ""
            
            # 2. Identify Class Name
            # Kotlin: class MyActivity : ...
            # Java: class MyActivity extends ...
            class_match = re.search(r'class\s+(\w+)', content)
            if not class_match:
                return
            class_name = class_match.group(1)
            full_class_name = f"{package_name}.{class_name}" if package_name else class_name

            # 3. Find matching component
            component = self._find_component(module, full_class_name, class_name)
            
            if component:
                # 4. Check Lifecycle Methods
                lifecycles = ['onCreate', 'onStart', 'onResume', 'onPause', 'onStop', 'onDestroy', 'onRestart']
                found_lifecycles = []
                for lc in lifecycles:
                    if lc in content:
                        found_lifecycles.append(lc)
                component.lifecycle_methods = found_lifecycles
                
                # 5. Check for Risk Indicators (Simple Text Search)
                # This could be moved to RiskModel, but collecting evidence here is fine
                if "Thread.sleep" in content:
                    component.risk_reasons.append("Contains Thread.sleep")
                if "StrictMode" in content:
                    component.risk_reasons.append("Uses StrictMode")
                    
        except Exception as e:
            print(f"Error analyzing file {file_path}: {e}")

    def _find_component(self, module: AndroidModule, full_name: str, simple_name: str) -> Optional[AndroidComponent]:
        for comp in module.components:
            # Component name in Manifest might be ".MyActivity" or "com.example.MyActivity"
            # If it starts with ., it's relative to package (which we might not know from Manifest parsing strictly yet, 
            # usually Manifest has 'package' attribute on root).
            # For MVP, we match if component name ends with simple_name
            if comp.name.endswith(f".{simple_name}") or comp.name == simple_name or comp.name == full_name:
                return comp
        return None
