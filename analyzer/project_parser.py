import os
import re
import xml.etree.ElementTree as ET
from typing import List, Dict
from models.data_models import AndroidModule, AndroidComponent

class ProjectParser:
    def __init__(self, project_root: str):
        self.project_root = project_root
        self.namespaces = {'android': 'http://schemas.android.com/apk/res/android'}
        for prefix, uri in self.namespaces.items():
            ET.register_namespace(prefix, uri)

    def parse_modules(self) -> List[AndroidModule]:
        modules = []
        
        # Check if the root itself is a module or contains modules
        # Some zips might extract to root/project_name/
        
        # BFS to find build.gradle or build.gradle.kts to identify modules
        potential_roots = []
        for root, dirs, files in os.walk(self.project_root):
            if 'build.gradle' in files or 'build.gradle.kts' in files:
                potential_roots.append(root)
        
        # If no build.gradle found, fallback to previous logic
        if not potential_roots:
             # Check if app/src/main/AndroidManifest.xml exists, typical structure
            if os.path.exists(os.path.join(self.project_root, 'app')):
                potential_roots = [os.path.join(self.project_root, 'app')]
            else:
                potential_roots = [self.project_root]

        deduped_paths: List[str] = []
        seen: set = set()
        for p in potential_roots:
            key = os.path.normpath(p).lower()
            if key in seen:
                continue
            seen.add(key)
            deduped_paths.append(p)

        for full_path in deduped_paths:
            # Check if it has an AndroidManifest.xml
            manifest_path = os.path.join(full_path, 'src', 'main', 'AndroidManifest.xml')
            if os.path.exists(manifest_path):
                # Use folder name as module name
                name = os.path.basename(full_path)
                module = self._parse_single_module(name, full_path)
                modules.append(module)
        
        return modules

    def _find_modules_from_settings(self) -> List[str]:
        modules = []
        settings_files = ['settings.gradle', 'settings.gradle.kts']
        content = ""
        
        for sf in settings_files:
            p = os.path.join(self.project_root, sf)
            if os.path.exists(p):
                with open(p, 'r', encoding='utf-8') as f:
                    content = f.read()
                break
        
        # Regex to find include ':app', ':module'
        # Matches include(":app") or include ':app'
        matches = re.findall(r'include\s*\(?[\'"]:(.*?)[\'"]\)?', content)
        for m in matches:
            # Convert :module:submodule to module/submodule
            modules.append(m.replace(':', os.sep))
            
        return modules

    def _parse_single_module(self, name: str, path: str) -> AndroidModule:
        module = AndroidModule(name=name, path=path)
        
        # Parse Manifest
        manifest_path = os.path.join(path, 'src', 'main', 'AndroidManifest.xml')
        if os.path.exists(manifest_path):
            components, permissions = self._parse_manifest(manifest_path)
            module.components = components
            module.permissions = permissions
            
        return module

    def _parse_manifest(self, manifest_path: str) -> tuple[List[AndroidComponent], List[str]]:
        components = []
        permissions = []
        try:
            tree = ET.parse(manifest_path)
            root = tree.getroot()
            
            # Helper to get attribute with namespace
            def get_attr(elem, attr):
                return elem.get(f"{{{self.namespaces['android']}}}{attr}")

            # Parse Permissions
            for elem in root.findall('.//uses-permission'):
                p_name = get_attr(elem, 'name')
                if p_name:
                    permissions.append(p_name)

            # Parse Activities
            for elem in root.findall('.//activity') + root.findall('.//activity-alias'):
                name = get_attr(elem, 'name')
                exported = get_attr(elem, 'exported') == 'true'
                # Check intent-filters for implicit export
                if exported is False and get_attr(elem, 'exported') is None:
                     if elem.findall('intent-filter'):
                         exported = True
                
                comp = AndroidComponent(name=name, type='Activity', exported=exported)
                components.append(comp)

            # Parse Services
            for elem in root.findall('.//service'):
                name = get_attr(elem, 'name')
                exported = get_attr(elem, 'exported') == 'true'
                comp = AndroidComponent(name=name, type='Service', exported=exported)
                components.append(comp)
                
            # Parse Receivers
            for elem in root.findall('.//receiver'):
                name = get_attr(elem, 'name')
                exported = get_attr(elem, 'exported') == 'true'
                comp = AndroidComponent(name=name, type='Receiver', exported=exported)
                components.append(comp)

            # Parse Providers
            for elem in root.findall('.//provider'):
                name = get_attr(elem, 'name')
                exported = get_attr(elem, 'exported') == 'true'
                comp = AndroidComponent(name=name, type='Provider', exported=exported)
                components.append(comp)

        except Exception as e:
            print(f"Error parsing manifest {manifest_path}: {e}")
            
        return components, permissions
