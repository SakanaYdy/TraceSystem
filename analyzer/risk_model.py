from typing import List
from models.data_models import ProjectAnalysis, AndroidComponent, AndroidModule

class RiskModel:
    def evaluate(self, project: ProjectAnalysis):
        """
        Evaluates risks for the entire project.
        """
        for module_name, module in project.modules.items():
            self._evaluate_module_risks(module, project)
            
    def _evaluate_module_risks(self, module: AndroidModule, project: ProjectAnalysis):
        # 1. Permission Risk
        if len(module.permissions) > 10:
            project.global_risks.append(f"Module {module.name} requests too many permissions ({len(module.permissions)})")
            
        dangerous_permissions = ['android.permission.READ_EXTERNAL_STORAGE', 'android.permission.WRITE_EXTERNAL_STORAGE', 'android.permission.CAMERA', 'android.permission.RECORD_AUDIO']
        for p in module.permissions:
            if p in dangerous_permissions:
                project.global_risks.append(f"Module {module.name} uses dangerous permission: {p}")

        # 2. Component Risk
        for comp in module.components:
            self._evaluate_component_risk(comp)
            
    def _evaluate_component_risk(self, comp: AndroidComponent):
        score = 0
        
        # Rule: Exported components are entry points
        if comp.exported:
            score += 2
            comp.risk_reasons.append("Exported component (Entry Point)")
            
        # Rule: Lifecycle complexity
        if len(comp.lifecycle_methods) > 4:
            score += 1
            comp.risk_reasons.append(f"Complex lifecycle ({len(comp.lifecycle_methods)} overrides)")
            
        # Rule: Specific Code Risks (found by StaticAnalyzer)
        # Assuming static analyzer already populated risk_reasons, we just add to score
        for reason in comp.risk_reasons:
            if "Thread.sleep" in reason:
                score += 3
            if "StrictMode" in reason:
                score += 1
                
        comp.risk_score = score
