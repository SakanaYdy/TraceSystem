import dataclasses
import hashlib
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from models.data_models import AndroidModule, CallGraph


def _now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _md_escape_cell(s: str) -> str:
    if s is None:
        return ""
    return str(s).replace("|", "\\|").replace("\n", " ").strip()


def _file_uri(file_path: str, line: Optional[int] = None) -> str:
    if not file_path:
        return ""
    p = str(file_path).replace("\\", "/")
    if re.match(r"^[a-zA-Z]:/", p):
        p = "file:///" + p
    else:
        p = "file://" + p
    p = p.replace(" ", "%20")
    if line and line > 0:
        return f"{p}#L{line}"
    return p


def _link_file(file_path: str, line: Optional[int] = None, text: Optional[str] = None) -> str:
    uri = _file_uri(file_path, line=line)
    if not uri:
        return ""
    label = text if text is not None else (f"{file_path}:{line}" if line else file_path)
    return f"[{_md_escape_cell(label)}]({uri})"


def _safe_slug(s: str, max_len: int = 64) -> str:
    raw = (s or "").strip()
    if not raw:
        return "unknown"
    t = re.sub(r"\s+", "_", raw)
    t = re.sub(r"[^0-9a-zA-Z_\-\.]+", "_", t)
    t = re.sub(r"_+", "_", t).strip("_")
    if not t:
        h = hashlib.md5(raw.encode("utf-8")).hexdigest()[:10]
        t = f"q_{h}"
    if len(t) > max_len:
        h = hashlib.md5(t.encode("utf-8")).hexdigest()[:8]
        t = t[: max_len - 9] + "_" + h
    return t


class FeatureDiscoverer:
    def __init__(self, project_root: str, modules: List[AndroidModule], call_graph: CallGraph):
        self.project_root = os.path.abspath(project_root)
        self.modules = modules
        self.call_graph = call_graph
        self._strings: Optional[Dict[str, Dict[str, str]]] = None

        self._ns = {"android": "http://schemas.android.com/apk/res/android"}
        for prefix, uri in self._ns.items():
            ET.register_namespace(prefix, uri)

    def discover(self, max_features: int = 200) -> Dict:
        strings = self._load_strings()
        layouts = self._scan_layouts(strings)
        screens = self._scan_screens_and_handlers(layouts)
        app_entry = self._scan_app_entry_points()

        features: List[Dict] = []
        for screen_class, screen in screens.items():
            layout_name = screen.get("layout_name", "") or ""
            layout_fp = screen.get("layout_file", "") or ""
            title = screen.get("screen_title", "") or ""
            handlers = screen.get("handlers", {}) or {}

            layout_views = layouts.get(layout_name, {}) if layout_name else {}
            candidate_view_ids = set(layout_views.keys()) | set(handlers.keys())
            for view_id in sorted(candidate_view_ids):
                vmeta = layout_views.get(view_id, {}) or {}
                hmeta = handlers.get(view_id, {}) or {}
                anchors = hmeta.get("anchors", []) or []

                declared_onclick = (hmeta.get("declared_onclick", "") or "").strip() or (vmeta.get("declared_onclick", "") or "").strip()
                listener_type = (hmeta.get("listener_type", "") or "").strip()

                clickable = bool(vmeta.get("clickable")) if vmeta else True
                has_listener = bool(listener_type) or bool(declared_onclick)
                if not has_listener:
                    continue

                label = (vmeta.get("text") or vmeta.get("hint") or vmeta.get("content_desc") or "").strip()
                if not label:
                    label = view_id

                name = self._normalize_feature_name(title=title, label=label, anchors=anchors)

                feature_id = _safe_slug(f"{screen_class}:{name}:{view_id}")
                ui_evidence = {
                    "layout_file": layout_fp or vmeta.get("file_path", ""),
                    "view_id": view_id,
                    "text": vmeta.get("text", ""),
                    "hint": vmeta.get("hint", ""),
                    "content_desc": vmeta.get("content_desc", ""),
                    "screen_title": title,
                }

                effects = hmeta.get("effects", {}) or {}
                if not listener_type and declared_onclick:
                    listener_type = "android:onClick"

                features.append({
                    "id": feature_id,
                    "name": name,
                    "screen": screen_class,
                    "ui_evidence": ui_evidence,
                    "anchors": self._sort_anchors(anchors),
                    "effects": effects,
                    "listener_type": listener_type,
                    "declared_onclick": declared_onclick,
                    "confidence": "high" if anchors else ("medium" if has_listener else "low"),
                })

        features.extend(self._scan_adapter_callback_features(layouts=layouts, screens=screens))

        features = self._dedup_features(features)
        features = features[:max_features]

        return {
            "generated_at": _now_text(),
            "project_root": self.project_root,
            "feature_count": len(features),
            "app_entry": app_entry,
            "features": features,
        }

    def write_reports(self, catalog: Dict, out_dir: str) -> Dict[str, str]:
        out_dir = os.path.abspath(out_dir)
        os.makedirs(out_dir, exist_ok=True)
        json_path = os.path.join(out_dir, "feature_catalog.json")
        md_path = os.path.join(out_dir, "feature_catalog.md")
        story_path = os.path.join(out_dir, "user_scenarios.md")

        with open(json_path, "w", encoding="utf-8") as f:
            import json

            def _default(obj):
                if dataclasses.is_dataclass(obj):
                    return dataclasses.asdict(obj)
                return str(obj)

            json.dump(catalog, f, ensure_ascii=False, indent=2, sort_keys=True, default=_default)

        with open(md_path, "w", encoding="utf-8") as f:
            f.write("# 用户需求目录 (Feature Catalog)\n\n")
            f.write(f"- 生成时间: `{_now_text()}`\n")
            f.write(f"- Target: `{_md_escape_cell(catalog.get('project_root',''))}`\n")
            f.write(f"- Features: `{catalog.get('feature_count', 0)}`\n\n")

            f.write("| Feature | Screen | UI Evidence | Anchors |\n")
            f.write("|---------|--------|-------------|---------|\n")

            feats = catalog.get("features", []) or []
            for it in feats:
                name = _md_escape_cell(it.get("name", "") or "")
                screen = _md_escape_cell(it.get("screen", "") or "")
                ui = it.get("ui_evidence", {}) or {}
                lf = ui.get("layout_file", "") or ""
                vid = _md_escape_cell(ui.get("view_id", "") or "")
                txt = _md_escape_cell(ui.get("text", "") or "")
                ui_cell = ""
                if lf:
                    ui_cell = f"{_link_file(lf, None, text=os.path.basename(lf))} / `{vid}` / `{txt}`"
                else:
                    ui_cell = f"`{vid}` / `{txt}`"

                anchors = it.get("anchors", []) or []
                anchors_cell = "`" + _md_escape_cell(anchors[0]) + "`" if anchors else ""
                if len(anchors) > 1:
                    anchors_cell = anchors_cell + f" (+{len(anchors) - 1})"

                f.write(f"| `{name}` | `{screen}` | {ui_cell} | {anchors_cell} |\n")

        with open(story_path, "w", encoding="utf-8") as f:
            self._write_user_scenarios_md(f, catalog, out_dir)

        return {"json": json_path, "md": md_path, "story": story_path}

    def _dedup_features(self, feats: List[Dict]) -> List[Dict]:
        seen: Dict[Tuple[str, str], Dict] = {}
        out: List[Dict] = []
        for it in feats:
            key = (it.get("screen", "") or "", it.get("name", "") or "")
            if key in seen:
                prev = seen[key]
                merged = list(set((prev.get("anchors", []) or []) + (it.get("anchors", []) or [])))
                prev["anchors"] = self._sort_anchors(merged)
                continue
            seen[key] = it
            out.append(it)
        return out

    def _normalize_feature_name(self, title: str, label: str, anchors: Optional[List[str]] = None) -> str:
        t = (title or "").strip()
        l = (label or "").strip()
        joined = " ".join([x for x in [t, l] if x])
        anchors = anchors or []
        anchor_methods = [str(a or "").split(".")[-1].strip().lower() for a in anchors if a]

        if any(m in {"login", "signin"} for m in anchor_methods):
            return "登录"
        if any(m in {"register", "signup"} for m in anchor_methods):
            return "注册"
        if any(m in {"logout", "signout"} for m in anchor_methods):
            return "退出"

        keywords = [
            "登录",
            "注册",
            "退出",
            "买票",
            "购票",
            "支付",
            "下单",
            "导出",
            "导入",
            "定时",
            "提醒",
            "AI",
            "日志",
        ]
        for k in keywords:
            if k and k in joined:
                return k
        return l or t or "操作"

    def _sort_anchors(self, anchors: List[str]) -> List[str]:
        def _score(a: str) -> Tuple[int, int, str]:
            m = (a or "").split(".")[-1].lower()
            pri = 0
            if m in {"login", "signin"}:
                pri = 100
            elif m in {"register", "signup"}:
                pri = 95
            elif m in {"logout", "signout"}:
                pri = 90
            elif m in {"oncreate", "onclick"}:
                pri = 10
            elif m in {"onsuccess", "onerror"}:
                pri = -20
            elif m in {"ontick", "onfinish"}:
                pri = -10
            if m.startswith("show"):
                pri += 18
            if m.startswith("confirm"):
                pri += 14
            if m.startswith("end"):
                pri += 10
            if "callback" in (a or "").lower():
                pri -= 10
            if ".userservice." in (a or "").lower():
                pri += 8
            return (-pri, len(a or ""), a or "")

        uniq = sorted(set([a for a in anchors if a]), key=_score)
        return uniq

    def _load_strings(self) -> Dict[str, Dict[str, str]]:
        if self._strings is not None:
            return self._strings
        out: Dict[str, Dict[str, str]] = {}

        for m in self.modules:
            res_dir = os.path.join(m.path, "src", "main", "res")
            if not os.path.exists(res_dir):
                continue
            for root, _, files in os.walk(res_dir):
                base = os.path.basename(root).lower()
                if not base.startswith("values"):
                    continue
                for fn in files:
                    if fn.lower() != "strings.xml":
                        continue
                    fp = os.path.join(root, fn)
                    try:
                        tree = ET.parse(fp)
                        r = tree.getroot()
                        for elem in r.findall("string"):
                            name = elem.get("name")
                            value = (elem.text or "").strip()
                            if name:
                                out[name] = {"value": value, "file_path": fp}
                    except Exception:
                        continue

        self._strings = out
        return out

    def _resolve_res_text(self, raw: str, strings: Dict[str, Dict[str, str]]) -> str:
        if not raw:
            return ""
        t = raw.strip()
        if t.startswith("@string/"):
            key = t.split("/", 1)[-1].strip()
            meta = strings.get(key) or {}
            return (meta.get("value") or "").strip() or key
        return t

    def _scan_layouts(self, strings: Dict[str, Dict[str, str]]) -> Dict[str, Dict[str, Dict]]:
        out: Dict[str, Dict[str, Dict]] = {}
        for m in self.modules:
            res_dir = os.path.join(m.path, "src", "main", "res")
            if not os.path.exists(res_dir):
                continue
            for root, _, files in os.walk(res_dir):
                base = os.path.basename(root).lower()
                if not base.startswith("layout"):
                    continue
                for fn in files:
                    if not fn.endswith(".xml"):
                        continue
                    fp = os.path.join(root, fn)
                    layout_name = os.path.splitext(fn)[0]
                    try:
                        tree = ET.parse(fp)
                        r = tree.getroot()
                    except Exception:
                        continue

                    views: Dict[str, Dict] = out.setdefault(layout_name, {})
                    title_guess = ""

                    for elem in r.iter():
                        tag = (elem.tag or "").split("}", 1)[-1]
                        view_id = elem.get(f"{{{self._ns['android']}}}id") or ""
                        if view_id.startswith("@+id/"):
                            view_id = view_id.split("/", 1)[-1]
                        elif view_id.startswith("@id/"):
                            view_id = view_id.split("/", 1)[-1]

                        text = self._resolve_res_text(elem.get(f"{{{self._ns['android']}}}text") or "", strings)
                        hint = self._resolve_res_text(elem.get(f"{{{self._ns['android']}}}hint") or "", strings)
                        cd = self._resolve_res_text(elem.get(f"{{{self._ns['android']}}}contentDescription") or "", strings)
                        declared_onclick = (elem.get(f"{{{self._ns['android']}}}onClick") or "").strip()
                        clickable_attr = (elem.get(f"{{{self._ns['android']}}}clickable") or "").lower()
                        clickable = clickable_attr == "true" or tag.lower() in {"button", "imagebutton"}

                        if tag.lower() == "textview" and not title_guess and text and len(text) <= 10:
                            title_guess = text

                        if not view_id:
                            continue

                        views[view_id] = {
                            "file_path": fp,
                            "layout_name": layout_name,
                            "view_id": view_id,
                            "tag": tag,
                            "text": text,
                            "hint": hint,
                            "content_desc": cd,
                            "declared_onclick": declared_onclick,
                            "clickable": bool(clickable),
                            "title_guess": title_guess,
                        }
        return out

    def _scan_screens_and_handlers(self, layouts: Dict[str, Dict[str, Dict]]) -> Dict[str, Dict]:
        screens: Dict[str, Dict] = {}

        for m in self.modules:
            src_roots = [
                os.path.join(m.path, "src", "main", "java"),
                os.path.join(m.path, "src", "main", "kotlin"),
            ]
            for src_root in src_roots:
                if not os.path.exists(src_root):
                    continue
                for root, _, files in os.walk(src_root):
                    for fn in files:
                        if not (fn.endswith(".java") or fn.endswith(".kt")):
                            continue
                        fp = os.path.join(root, fn)
                        try:
                            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                                content = f.read()
                        except Exception:
                            continue

                        pkg = ""
                        m_pkg = re.search(r"package\s+([\w\.]+)", content)
                        if m_pkg:
                            pkg = m_pkg.group(1)
                        import_map = self._parse_imports(content)

                        m_cls = re.search(r"\bclass\s+(\w+)", content)
                        if not m_cls:
                            continue
                        cls = m_cls.group(1)
                        full_cls = f"{pkg}.{cls}" if pkg else cls

                        layout_name = ""
                        m_sc = re.search(r"setContentView\s*\(\s*R\.layout\.([A-Za-z0-9_]+)\s*\)", content)
                        if m_sc:
                            layout_name = m_sc.group(1)
                        if not layout_name:
                            layout_name = self._guess_primary_inflate_layout(content)

                        var_to_id: Dict[str, str] = {}
                        for m_f in re.finditer(r"(\w+)\s*=\s*findViewById\s*\(\s*R\.id\.([A-Za-z0-9_]+)\s*\)", content):
                            var_to_id[m_f.group(1)] = m_f.group(2)
                        for m_f in re.finditer(
                            r"(\w+)\s*=\s*\w+\s*\.\s*findViewById\s*\(\s*R\.id\.([A-Za-z0-9_]+)\s*\)",
                            content,
                        ):
                            var_to_id[m_f.group(1)] = m_f.group(2)

                        var_types: Dict[str, str] = {}
                        for m_field in re.finditer(r"\b(private|protected|public)\s+([\w\<\>\.\[\]]+)\s+(\w+)\s*;", content):
                            typ = m_field.group(2)
                            var = m_field.group(3)
                            var_types[var] = typ
                        screen_methods = self._get_class_method_names(full_cls)

                        handlers: Dict[str, Dict] = {}
                        lines = content.splitlines()
                        listener_types = [
                            "setOnClickListener",
                            "setOnItemClickListener",
                            "setOnCheckedChangeListener",
                            "setOnEditorActionListener",
                            "setOnLongClickListener",
                            "setOnItemSelectedListener",
                            "setOnNavigationItemSelectedListener",
                            "setOnMenuItemClickListener",
                            "addOnTabSelectedListener",
                            "setOnTabSelectedListener",
                            "setOnSeekBarChangeListener",
                        ]

                        for idx, line in enumerate(lines, start=1):
                            if not any(t in line for t in listener_types):
                                continue

                            listener_type = ""
                            for t in listener_types:
                                if t in line:
                                    listener_type = t
                                    break
                            if not listener_type:
                                continue

                            view_id = ""
                            m_var = re.search(r"(\w+)\." + re.escape(listener_type) + r"\s*\(", line)
                            if m_var:
                                var = m_var.group(1)
                                view_id = var_to_id.get(var, "") or ""
                            if not view_id:
                                m_inline = re.search(r"findViewById\s*\(\s*R\.id\.([A-Za-z0-9_]+)\s*\)\." + re.escape(listener_type) + r"\s*\(", line)
                                if m_inline:
                                    view_id = m_inline.group(1)
                            if not view_id:
                                m_inline = re.search(
                                    r"\w+\s*\.\s*findViewById\s*\(\s*R\.id\.([A-Za-z0-9_]+)\s*\)\s*\.\s*"
                                    + re.escape(listener_type)
                                    + r"\s*\(",
                                    line,
                                )
                                if m_inline:
                                    view_id = m_inline.group(1)
                            if not view_id:
                                continue

                            snippet = self._slice_listener_snippet(lines, idx)
                            anchors = self._resolve_anchors_from_listener(
                                screen_class=full_cls,
                                screen_package=pkg,
                                var_types=var_types,
                                screen_methods=screen_methods,
                                import_map=import_map,
                                snippet=snippet,
                            )
                            if anchors:
                                meta = handlers.setdefault(view_id, {"anchors": [], "effects": {}, "listener_type": "", "declared_onclick": ""})
                                meta["listener_type"] = listener_type
                                meta["anchors"] = sorted(set((meta.get("anchors", []) or []) + anchors))
                                meta["effects"] = self._merge_effects(meta.get("effects", {}) or {}, self._extract_effects(snippet, import_map))

                        title = ""
                        if layout_name and layout_name in layouts:
                            title = self._guess_screen_title(layouts.get(layout_name, {}) or {})

                        if layout_name and layout_name in layouts:
                            for vid, v in (layouts.get(layout_name, {}) or {}).items():
                                method = (v.get("declared_onclick") or "").strip()
                                if not method:
                                    continue
                                meta = handlers.setdefault(vid, {"anchors": [], "effects": {}, "listener_type": "", "declared_onclick": ""})
                                meta["declared_onclick"] = method
                                resolved = self._resolve_full_method(f"{full_cls}.{method}")
                                if resolved:
                                    meta["anchors"] = sorted(set((meta.get("anchors", []) or []) + [resolved]))

                        if layout_name or handlers:
                            screens[full_cls] = {
                                "file_path": fp,
                                "layout_name": layout_name,
                                "layout_file": self._try_resolve_layout_file(m.path, layout_name) if layout_name else "",
                                "screen_title": title,
                                "handlers": handlers,
                            }

        return screens

    def _guess_primary_inflate_layout(self, content: str) -> str:
        if not content:
            return ""
        is_fragment = bool(re.search(r"\bextends\s+Fragment\b", content)) or bool(re.search(r"\bclass\s+\w+\s*:\s*Fragment\b", content))
        is_activity = bool(re.search(r"\bextends\s+AppCompatActivity\b", content)) or bool(re.search(r"\bclass\s+\w+\s*:\s*AppCompatActivity\b", content))

        candidates: List[str] = []
        for m in re.finditer(r"\binflate\s*\(\s*R\.layout\.([A-Za-z0-9_]+)\s*[,)]", content):
            candidates.append(m.group(1))
        if not candidates:
            return ""

        prefer_prefixes: List[str] = []
        if is_fragment:
            prefer_prefixes = ["fragment_", "activity_"]
        elif is_activity:
            prefer_prefixes = ["activity_", "fragment_"]

        for p in prefer_prefixes:
            for c in candidates:
                if c.startswith(p):
                    return c
        return candidates[0]

    def _guess_screen_title(self, layout_views: Dict[str, Dict]) -> str:
        if not layout_views:
            return ""
        for _, v in layout_views.items():
            t = (v.get("title_guess") or "").strip()
            if t:
                return t
        return ""

    def _scan_adapter_callback_features(self, layouts: Dict[str, Dict[str, Dict]], screens: Dict[str, Dict]) -> List[Dict]:
        class_index = self._build_class_file_index()
        out: List[Dict] = []

        for screen_class, screen in (screens or {}).items():
            fp = screen.get("file_path", "") or ""
            if not fp or not os.path.exists(fp):
                continue
            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except Exception:
                continue

            pkg = ""
            m_pkg = re.search(r"package\s+([\w\.]+)", content)
            if m_pkg:
                pkg = m_pkg.group(1)

            import_map = self._parse_imports(content)
            screen_methods = self._get_class_method_names(screen_class)
            for m_new in re.finditer(r"\bnew\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", content):
                adapter_cls = m_new.group(1)
                open_idx = m_new.end() - 1
                if open_idx < 0 or open_idx >= len(content) or content[open_idx] != "(":
                    continue
                depth = 0
                close_idx = -1
                for j in range(open_idx, min(len(content), open_idx + 4000)):
                    ch = content[j]
                    if ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                        if depth == 0:
                            close_idx = j
                            break
                if close_idx <= open_idx:
                    continue
                args = content[open_idx + 1 : close_idx]
                if not adapter_cls.endswith("Adapter"):
                    continue

                listener_style = "unknown"
                if re.search(r"\bthis\b", args):
                    listener_style = "this"
                elif "->" in args:
                    listener_style = "lambda"

                adapter_fp = class_index.get(adapter_cls, "")
                if not adapter_fp:
                    full = import_map.get(adapter_cls) or ""
                    if full:
                        adapter_fp = class_index.get(full.split(".")[-1], "")
                if not adapter_fp or not os.path.exists(adapter_fp):
                    continue

                adapter_info = self._parse_adapter_actions(adapter_fp, layouts=layouts)
                if not adapter_info:
                    continue

                item_layout_name = adapter_info.get("item_layout_name", "") or ""
                item_layout_fp = adapter_info.get("item_layout_file", "") or ""
                actions = adapter_info.get("actions", []) or []

                for act in actions:
                    cb = act.get("callback", "") or ""
                    view_id = act.get("view_id", "") or ""
                    view_text = act.get("view_text", "") or ""
                    listener_type = act.get("listener_type", "") or ""

                    anchors: List[str] = []
                    if listener_style == "this" and cb:
                        resolved = self._resolve_full_method(f"{screen_class}.{cb}")
                        if resolved:
                            anchors.append(resolved)
                    elif listener_style == "lambda":
                        anchors = self._resolve_anchors_from_listener(
                            screen_class=screen_class,
                            screen_package=pkg,
                            var_types={},
                            screen_methods=screen_methods,
                            import_map=import_map,
                            snippet=args,
                        )
                        if not anchors:
                            enclosing = self._find_enclosing_method_name(content, m_new.start())
                            if enclosing:
                                resolved = self._resolve_full_method(f"{screen_class}.{enclosing}")
                                if resolved:
                                    anchors.append(resolved)

                    if not anchors:
                        continue

                    name = self._normalize_adapter_action_name(adapter=adapter_cls, callback=cb, view_text=view_text, view_id=view_id)
                    feature_id = _safe_slug(f"{screen_class}:{name}:{adapter_cls}:{view_id or cb}")
                    ui_evidence = {
                        "layout_file": item_layout_fp,
                        "view_id": view_id or cb or "item",
                        "text": view_text,
                        "hint": "",
                        "content_desc": "",
                        "screen_title": screen.get("screen_title", "") or "",
                        "item_layout_name": item_layout_name,
                        "adapter": adapter_cls,
                    }
                    out.append({
                        "id": feature_id,
                        "name": name,
                        "screen": screen_class,
                        "ui_evidence": ui_evidence,
                        "anchors": self._sort_anchors(anchors),
                        "effects": {},
                        "listener_type": listener_type or "AdapterCallback",
                        "declared_onclick": "",
                        "confidence": "high",
                    })

        return out

    def _build_class_file_index(self) -> Dict[str, str]:
        out: Dict[str, str] = {}
        for m in self.modules:
            for src_root in [os.path.join(m.path, "src", "main", "java"), os.path.join(m.path, "src", "main", "kotlin")]:
                if not os.path.exists(src_root):
                    continue
                for root, _, files in os.walk(src_root):
                    for fn in files:
                        if not (fn.endswith(".java") or fn.endswith(".kt")):
                            continue
                        cls = os.path.splitext(fn)[0]
                        out.setdefault(cls, os.path.join(root, fn))
        return out

    def _parse_adapter_actions(self, adapter_fp: str, layouts: Dict[str, Dict[str, Dict]]) -> Dict:
        try:
            with open(adapter_fp, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except Exception:
            return {}

        adapter_cls = os.path.splitext(os.path.basename(adapter_fp))[0]
        pkg = ""
        m_pkg = re.search(r"package\s+([\w\.]+)", content)
        if m_pkg:
            pkg = m_pkg.group(1)
        import_map = self._parse_imports(content)

        item_layout_name = ""
        m_inf = re.search(r"inflate\s*\(\s*R\.layout\.([A-Za-z0-9_]+)\s*,", content)
        if m_inf:
            item_layout_name = m_inf.group(1)
        item_layout_fp = ""
        if item_layout_name:
            for m in self.modules:
                item_layout_fp = self._try_resolve_layout_file(m.path, item_layout_name) or item_layout_fp

        var_to_id: Dict[str, str] = {}
        for m_f in re.finditer(r"(\w+)\s*=\s*itemView\.findViewById\s*\(\s*R\.id\.([A-Za-z0-9_]+)\s*\)", content):
            var_to_id[m_f.group(1)] = m_f.group(2)

        actions: List[Dict] = []
        lines = content.splitlines()
        for idx, line in enumerate(lines, start=1):
            lt = ""
            if "setOnClickListener" in line:
                lt = "setOnClickListener"
            elif "setOnCheckedChangeListener" in line:
                lt = "setOnCheckedChangeListener"
            if not lt:
                continue

            m_var = re.search(r"([\w\.]+)\." + re.escape(lt) + r"\s*\(", line)
            if not m_var:
                continue
            vexpr = m_var.group(1) or ""
            vvar = vexpr.split(".")[-1].strip()
            view_id = var_to_id.get(vvar, "") or ""
            if not view_id and vvar == "itemView":
                view_id = "itemView"

            snippet = self._slice_listener_snippet(lines, idx)
            cb = ""
            m_cb = re.search(r"\blistener\.(\w+)\s*\(", snippet)
            if m_cb:
                cb = m_cb.group(1)

            view_text = ""
            if item_layout_name and view_id:
                v = (layouts.get(item_layout_name, {}) or {}).get(view_id, {}) or {}
                view_text = (v.get("text") or v.get("hint") or v.get("content_desc") or "").strip()

            actions.append({
                "callback": cb,
                "listener_type": lt,
                "view_id": view_id,
                "view_text": view_text,
                "snippet": snippet,
            })

        actions = [a for a in actions if a.get("callback") or a.get("view_id")]
        if not actions and item_layout_name:
            return {"item_layout_name": item_layout_name, "item_layout_file": item_layout_fp, "actions": []}

        return {
            "adapter": adapter_cls,
            "adapter_file": adapter_fp,
            "item_layout_name": item_layout_name,
            "item_layout_file": item_layout_fp,
            "actions": actions,
        }

    def _find_enclosing_method_name(self, content: str, pos: int) -> str:
        if not content or pos <= 0:
            return ""
        prefix = content[:pos]
        candidates: List[str] = []
        for m in re.finditer(r"\b(private|protected|public)\s+[\w\<\>\.\[\]]+\s+(\w+)\s*\(", prefix):
            candidates.append(m.group(2))
        return candidates[-1] if candidates else ""

    def _normalize_adapter_action_name(self, adapter: str, callback: str, view_text: str, view_id: str) -> str:
        vt = (view_text or "").strip()
        cb = (callback or "").strip()
        if vt:
            if adapter and "TaskAdapter" in adapter:
                return f"任务项：{vt}"
            return vt
        if cb in {"onClick"} and adapter and "TaskLogGroupAdapter" in adapter:
            return "日志分组：查看详情"
        if cb in {"onStartTimerClick"}:
            return "任务项：开始计时"
        if cb in {"onEditClick"}:
            return "任务项：编辑任务"
        if cb in {"onDeleteClick"}:
            return "任务项：删除任务"
        if cb in {"onTaskCheckChanged"}:
            return "任务项：勾选完成"
        if view_id:
            return f"列表项：{view_id}"
        return "列表项操作"

    def _try_resolve_layout_file(self, module_root: str, layout_name: str) -> str:
        if not layout_name:
            return ""
        res_dir = os.path.join(module_root, "src", "main", "res")
        if not os.path.exists(res_dir):
            return ""
        for root, _, files in os.walk(res_dir):
            base = os.path.basename(root).lower()
            if not base.startswith("layout"):
                continue
            for fn in files:
                if fn == layout_name + ".xml":
                    return os.path.join(root, fn)
        return ""

    def _resolve_anchors_from_listener(
        self,
        screen_class: str,
        screen_package: str,
        var_types: Dict[str, str],
        screen_methods: Optional[set],
        import_map: Optional[Dict[str, str]],
        snippet: str,
    ) -> List[str]:
        anchors: List[str] = []
        for m_call in re.finditer(r"(\w+)\.(\w+)\s*\(", snippet):
            var = m_call.group(1)
            method = m_call.group(2)
            if method in {"setOnClickListener", "getText", "toString", "trim", "isEmpty", "show", "makeText"}:
                continue
            typ = var_types.get(var, "")
            if typ:
                class_name = typ.split("<", 1)[0].strip()
                if "." in class_name:
                    full = f"{class_name}.{method}"
                else:
                    full = f"{screen_package}.{class_name}.{method}" if screen_package else f"{class_name}.{method}"
                resolved = self._resolve_full_method(full)
                if resolved:
                    anchors.append(resolved)
                continue

        for m_call in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(", snippet):
            method = m_call.group(1)
            if method in {
                "if",
                "for",
                "while",
                "switch",
                "return",
                "new",
                "catch",
                "try",
                "super",
                "this",
                "startActivity",
                "finish",
                "putInt",
                "apply",
            }:
                continue
            if screen_methods and method not in screen_methods:
                continue
            if method in {"getId", "getText", "toString", "trim", "isEmpty", "makeText", "show"}:
                continue
            resolved = self._resolve_full_method(f"{screen_class}.{method}")
            if resolved:
                anchors.append(resolved)

        anchors.extend(self._resolve_navigation_anchors(screen_package=screen_package, import_map=import_map or {}, snippet=snippet))

        return sorted(set(anchors))

    def _get_class_method_names(self, full_cls: str) -> set:
        names: set = set()
        prefix = (full_cls or "").strip() + "."
        for n in self.call_graph.nodes.keys():
            if n.startswith(prefix):
                names.add(n.split(".")[-1])
        return names

    def _resolve_navigation_anchors(self, screen_package: str, import_map: Dict[str, str], snippet: str) -> List[str]:
        targets: List[str] = []
        if not snippet:
            return targets
        if "Intent" not in snippet or "startActivity" not in snippet:
            return targets

        for m in re.finditer(r"\bIntent\s*\([^,]+,\s*([A-Za-z_][A-Za-z0-9_]*)\.class", snippet):
            targets.append(m.group(1))
        for m in re.finditer(r"\bnew\s+Intent\s*\([^,]+,\s*([A-Za-z_][A-Za-z0-9_]*)\.class", snippet):
            targets.append(m.group(1))

        out: List[str] = []
        for cls in sorted(set(targets)):
            full_cls = import_map.get(cls) or ""
            if full_cls:
                preferred = f"{full_cls}.onCreate"
                resolved = self._resolve_full_method(preferred)
                if resolved:
                    out.append(resolved)
                    continue

            suffix = f".{cls}.onCreate"
            candidates = [n for n in self.call_graph.nodes.keys() if n.endswith(suffix)]
            if len(candidates) == 1:
                out.append(candidates[0])
                continue
            if candidates:
                pkg_prefix = (screen_package or "").strip() + "."
                same_pkg = [n for n in candidates if pkg_prefix and n.startswith(pkg_prefix)]
                out.append(sorted(same_pkg or candidates)[0])
                continue

        return out

    def _parse_imports(self, content: str) -> Dict[str, str]:
        out: Dict[str, str] = {}
        for m in re.finditer(r"^\s*import\s+([\w\.]+)\s*;\s*$", content, flags=re.MULTILINE):
            full = m.group(1).strip()
            if not full or full.endswith(".*"):
                continue
            simple = full.split(".")[-1]
            if simple and simple not in out:
                out[simple] = full
        return out

    def _slice_listener_snippet(self, lines: List[str], line_no: int) -> str:
        if not lines or line_no <= 0:
            return ""
        start = max(0, line_no - 1)
        end_cap = min(len(lines), line_no + 200)
        end = min(len(lines), line_no + 40)
        closer = re.compile(r"\}\s*\)\s*;?\s*$")
        for j in range(start, end_cap):
            if closer.search(lines[j]):
                end = j + 1
                break
        return "\n".join(lines[start:end])

    def _merge_effects(self, a: Dict, b: Dict) -> Dict:
        out = dict(a or {})
        for k, v in (b or {}).items():
            if isinstance(v, list):
                prev = out.get(k, []) or []
                out[k] = sorted(set([str(x) for x in prev + v if x]))
            elif isinstance(v, dict):
                prev = out.get(k, {}) or {}
                tmp = dict(prev)
                tmp.update(v)
                out[k] = tmp
            else:
                out[k] = v
        return out

    def _extract_effects(self, snippet: str, import_map: Dict[str, str]) -> Dict:
        if not snippet:
            return {}
        effects: Dict[str, List[str]] = {"navigation": [], "storage": [], "toast": []}

        if "SharedPreferences" in snippet or "getSharedPreferences" in snippet:
            effects["storage"].append("SharedPreferences")

        if ".apply(" in snippet or ".commit(" in snippet:
            effects["storage"].append("commit/apply")

        if "Toast.makeText" in snippet:
            for m in re.finditer(r"Toast\.makeText\s*\([^,]+,\s*\"([^\"]{1,80})\"", snippet):
                effects["toast"].append(m.group(1))

        if "startActivity" in snippet and "Intent" in snippet:
            targets: List[str] = []
            for m in re.finditer(r"\bnew\s+Intent\s*\([^,]+,\s*([A-Za-z_][A-Za-z0-9_]*)\.class", snippet):
                targets.append(m.group(1))
            for m in re.finditer(r"\bIntent\s*\([^,]+,\s*([A-Za-z_][A-Za-z0-9_]*)\.class", snippet):
                targets.append(m.group(1))

            for cls in sorted(set(targets)):
                full = import_map.get(cls) or ""
                effects["navigation"].append(full or cls)

        effects = {k: sorted(set([x for x in v if x])) for k, v in effects.items() if v}
        return effects

    def _scan_app_entry_points(self) -> Dict:
        entries: List[Dict] = []
        for m in self.modules:
            manifest_path = os.path.join(m.path, "src", "main", "AndroidManifest.xml")
            if not os.path.exists(manifest_path):
                continue
            try:
                tree = ET.parse(manifest_path)
                root = tree.getroot()
            except Exception:
                continue

            pkg = (root.get("package") or "").strip()
            for act in root.findall(".//activity") + root.findall(".//activity-alias"):
                name = act.get(f"{{{self._ns['android']}}}name") or ""
                if name.startswith(".") and pkg:
                    name = pkg + name
                is_launcher = False
                for it in act.findall("intent-filter"):
                    actions = [a.get(f"{{{self._ns['android']}}}name") or "" for a in it.findall("action")]
                    cats = [c.get(f"{{{self._ns['android']}}}name") or "" for c in it.findall("category")]
                    if "android.intent.action.MAIN" in actions and "android.intent.category.LAUNCHER" in cats:
                        is_launcher = True
                        break
                if is_launcher:
                    entries.append({
                        "type": "launcher_activity",
                        "activity": name,
                        "manifest": manifest_path,
                    })
            if entries:
                break

        return {"entries": entries}

    def _write_user_scenarios_md(self, f, catalog: Dict, out_dir: str):
        f.write("# 用户视角情景地图 (User Scenarios)\n\n")
        f.write(f"- 生成时间: `{_now_text()}`\n")
        f.write(f"- Target: `{_md_escape_cell(catalog.get('project_root',''))}`\n\n")

        app_entry = (catalog.get("app_entry", {}) or {}).get("entries", []) or []
        if app_entry:
            f.write("## 1. 从用户视角：应用怎么启动\n\n")
            for e in app_entry:
                mf = e.get("manifest", "") or ""
                act = e.get("activity", "") or ""
                mf_cell = _link_file(mf, None, text=os.path.basename(mf)) if mf else ""
                f.write(f"- 启动入口: `{_md_escape_cell(act)}`（Manifest: {mf_cell}）\n")
            f.write("\n")

        feats = catalog.get("features", []) or []
        if not feats:
            f.write("## 2. 可见交互点\n\n(未发现可追踪的交互入口)\n")
            return

        by_screen: Dict[str, List[Dict]] = {}
        for it in feats:
            by_screen.setdefault(it.get("screen", "") or "Unknown", []).append(it)

        nav_in: Dict[str, List[Tuple[str, str]]] = {}
        for it in feats:
            effects = it.get("effects", {}) or {}
            for tgt in (effects.get("navigation", []) or []):
                if tgt:
                    nav_in.setdefault(tgt, []).append((it.get("screen", "") or "", it.get("name", "") or ""))

        f.write("## 2. 从用户视角：你能做什么（按页面组织）\n\n")
        for screen in sorted(by_screen.keys()):
            items = by_screen[screen]
            items.sort(key=lambda x: (x.get("name", ""), x.get("ui_evidence", {}).get("view_id", "")))
            f.write(f"### {screen}\n\n")

            incoming = nav_in.get(screen, []) or []
            if incoming:
                f.write("- 你可能从这些操作进入本页：\n")
                for src, op in incoming[:8]:
                    f.write(f"  - `{_md_escape_cell(src)}` -> `{_md_escape_cell(op)}`\n")
            else:
                f.write("- 你可能从：应用启动 / 顶部导航 / 历史页面返回 进入本页\n")

            layout_file = ""
            for it in items:
                layout_file = (it.get("ui_evidence", {}) or {}).get("layout_file", "") or layout_file
            if layout_file:
                f.write(f"- 页面布局: {_link_file(layout_file, None, text=os.path.basename(layout_file))}\n")

            visible_texts: List[str] = []
            seen = set()
            for it in items:
                ui = it.get("ui_evidence", {}) or {}
                for t in [ui.get("text", ""), ui.get("hint", ""), ui.get("content_desc", "")]:
                    t = (t or "").strip()
                    if not t or t in seen:
                        continue
                    seen.add(t)
                    visible_texts.append(t)
            if visible_texts:
                f.write("- 你会看到/可以点击的文案（截取）：`" + " / ".join([_md_escape_cell(x) for x in visible_texts[:10]]) + "`\n")

            f.write("\n")
            f.write("#### 典型情景\n\n")
            for it in items:
                ui = it.get("ui_evidence", {}) or {}
                vid = ui.get("view_id", "") or ""
                txt = ui.get("text", "") or ""
                name = it.get("name", "") or ""
                effects = it.get("effects", {}) or {}
                anchors = it.get("anchors", []) or []

                f.write(f"- 情景：当你想「{_md_escape_cell(name)}」时\n")
                if txt:
                    f.write(f"  - 你会点击：`{_md_escape_cell(txt)}`（`{_md_escape_cell(vid)}`）\n")
                else:
                    f.write(f"  - 你会触发：`{_md_escape_cell(vid)}`\n")

                ev_layout = (ui.get("layout_file", "") or "").strip()
                if ev_layout:
                    f.write(f"  - 证据（布局）：{_link_file(ev_layout, None, text=os.path.basename(ev_layout))}\n")

                if effects.get("toast"):
                    f.write(f"  - 可能提示：`{_md_escape_cell(' / '.join(effects.get('toast') or []))}`\n")
                if effects.get("storage"):
                    f.write(f"  - 可能涉及本地状态：`{_md_escape_cell(' / '.join(effects.get('storage') or []))}`\n")
                if effects.get("navigation"):
                    f.write(f"  - 可能跳转到：`{_md_escape_cell(' / '.join(effects.get('navigation') or []))}`\n")
                if anchors:
                    f.write(f"  - 触发锚点：{self._method_cell(anchors[0])}")
                    if len(anchors) > 1:
                        f.write(f" (+{len(anchors)-1})")
                    f.write("\n")
                    up = self._shortest_upstream_path(anchors[0], max_depth=8)
                    down = self._shortest_downstream_path(anchors[0], max_depth=10)
                    if up:
                        f.write(f"  - 触发链（静态推断）：{self._format_chain(up, max_nodes=8)}\n")
                    if down:
                        f.write(f"  - 执行链（静态推断）：{self._format_chain(down, max_nodes=8)}\n")
                else:
                    f.write("  - 触发锚点：`(未定位到关键方法锚点)`\n")

                chain_md = os.path.join(out_dir, "feature_chains", f"{it.get('id','')}.md")
                if it.get("id") and os.path.exists(chain_md):
                    f.write(f"  - 需求链报告：{_link_file(chain_md, None, text=os.path.basename(chain_md))}\n")
                else:
                    f.write(f"  - 生成完整需求链：`python main.py --target \"{_md_escape_cell(self.project_root)}\" --output \"{_md_escape_cell(out_dir)}\" --feature \"{_md_escape_cell(name)}\"`\n")
            f.write("\n")

    def _method_cell(self, method_full_name: str) -> str:
        m = (method_full_name or "").strip()
        if not m:
            return "`(unknown)`"
        node = getattr(self.call_graph, "nodes", {}).get(m)
        if node and getattr(node, "file_path", "") and getattr(node, "start_line", 0):
            fp = str(getattr(node, "file_path"))
            line = int(getattr(node, "start_line") or 0)
            label = (m.split(".")[-2] + "." + m.split(".")[-1]) if m.count(".") >= 2 else m
            return _link_file(fp, line, text=label)
        return f"`{_md_escape_cell(m)}`"

    def _format_chain(self, path: List[str], max_nodes: int = 10) -> str:
        nodes = [p for p in (path or []) if p]
        if not nodes:
            return "`(空)`"
        shown = nodes[:max_nodes]
        tail = nodes[max_nodes:] if len(nodes) > max_nodes else []
        s = " -> ".join([self._method_cell(m) for m in shown])
        if tail:
            s = s + f" -> `...(+{len(tail)})`"
        return s

    def _is_entry_point(self, method_full_name: str) -> bool:
        node = getattr(self.call_graph, "nodes", {}).get(method_full_name)
        if not node:
            return False
        name = str(getattr(node, "name", "") or "")
        if name in ["onCreate", "onStart", "onResume", "onClick", "onItemClick", "onCreateView"]:
            return True
        callers = getattr(self.call_graph, "reverse_edges", {}).get(method_full_name, set()) or set()
        return len(callers) == 0

    def _tags_for(self, method_full_name: str) -> List[str]:
        node = getattr(self.call_graph, "nodes", {}).get(method_full_name)
        if not node:
            return []
        cls = str(getattr(node, "class_name", "") or "")
        pkg = str(getattr(node, "package_name", "") or "")
        name = str(getattr(node, "name", "") or "")
        sig = str(getattr(node, "signature", "") or "")

        cls_l = cls.lower()
        pkg_l = pkg.lower()
        name_l = name.lower()
        sig_l = sig.lower()
        full_l = method_full_name.lower()

        tags: List[str] = []
        if name_l.startswith("on") or name in ["onCreate", "onStart", "onResume", "onClick", "onItemClick", "onCreateView"]:
            tags.append("ui_event")
        if any(k in sig_l for k in ["sharedpreferences", "getsharedpreferences"]) or any(k in full_l for k in ["sharedpreferences", "preference", "session", "token"]):
            tags.append("storage")
        if any(k in sig_l for k in ["sqlite", "cursor", "database", "dao"]) or any(k in full_l for k in ["sqlite", "database", ".dao."]):
            tags.append("db")
        if any(k in full_l for k in ["startactivity", "navigate", "nav", "fragmenttransaction"]):
            tags.append("ui_navigation")
        if any(k in sig_l for k in ["toast.maketext", ".show()"]) or "toast.maketext" in sig_l:
            tags.append("toast")
        if any(k in cls_l for k in ["activity", "fragment", "dialog"]) or ".ui." in pkg_l:
            tags.append("ui")
        return tags

    def _is_sink(self, method_full_name: str) -> bool:
        tags = set(self._tags_for(method_full_name))
        if any(t in tags for t in ["storage", "db", "ui_navigation"]):
            return True
        s = method_full_name.lower()
        return any(k in s for k in ["insert", "update", "delete", "query", "commit", "apply", "export", "share"])

    def _shortest_upstream_path(self, anchor: str, max_depth: int = 8) -> List[str]:
        if not anchor:
            return []
        queue: List[List[str]] = [[anchor]]
        visited: set = set([anchor])
        while queue:
            path = queue.pop(0)
            cur = path[-1]
            if len(path) > max_depth:
                continue
            if cur != anchor and self._is_entry_point(cur):
                return list(reversed(path))
            callers = list((getattr(self.call_graph, "reverse_edges", {}).get(cur, set()) or set()))
            callers.sort()
            for caller in callers:
                if caller in visited:
                    continue
                visited.add(caller)
                queue.append(path + [caller])
        return []

    def _shortest_downstream_path(self, anchor: str, max_depth: int = 10) -> List[str]:
        if not anchor:
            return []
        queue: List[List[str]] = [[anchor]]
        visited: set = set([anchor])
        while queue:
            path = queue.pop(0)
            cur = path[-1]
            if len(path) > max_depth:
                continue
            if cur != anchor and self._is_sink(cur):
                return path
            callees = list((getattr(self.call_graph, "edges", {}).get(cur, set()) or set()))
            callees.sort()
            if not callees and len(path) > 1:
                return path
            for callee in callees:
                if callee in visited:
                    continue
                visited.add(callee)
                queue.append(path + [callee])
        return []

    def _resolve_full_method(self, preferred: str) -> str:
        if preferred in self.call_graph.nodes:
            return preferred
        if not preferred:
            return ""
        suffix = "." + preferred.split(".")[-1].split("#", 1)[0]
        candidates = [n for n in self.call_graph.nodes.keys() if n.split("#", 1)[0].endswith(suffix)]
        if not candidates:
            return ""
        if len(candidates) == 1:
            return candidates[0]
        for c in candidates:
            if preferred.rsplit(".", 1)[0] in c.split("#", 1)[0]:
                return c
        return sorted(candidates)[0]
