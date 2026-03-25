from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
import shutil
import zipfile
import uuid
import json
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import time

# Import AnalysisService
from server.analysis_service import AnalysisService
from rag.service import RagService

app = FastAPI()

# 允许跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 基础路径配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
ITERATION_DIR = os.path.join(BASE_DIR, "迭代")
HISTORY_FILE = os.path.join(BASE_DIR, "server", "history.json")

# 确保目录存在
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(ITERATION_DIR, exist_ok=True)

# Analysis Service Instance
analysis_service = AnalysisService()
rag_service = RagService(BASE_DIR)

# 数据模型
class AnalysisRecord(BaseModel):
    id: str
    filename: str
    upload_time: str
    status: str  # pending, analyzing, completed, failed
    result_path: Optional[str] = None


class RagMessage(BaseModel):
    role: str
    content: str


class RagChatRequest(BaseModel):
    record_id: str
    message: str
    history: Optional[List[RagMessage]] = None
    top_k: Optional[int] = 6
    session_id: Optional[str] = "default"
    reset_memory: Optional[bool] = False


class RagSearchRequest(BaseModel):
    record_id: str
    query: str
    top_k: Optional[int] = 8
    force_reindex: Optional[bool] = False


def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def run_analysis_task(record_id: str, project_path: str):
    print(f"Background task started for {record_id}")
    try:
        # Update status to analyzing
        history = load_history()
        current_record = None
        for r in history:
            if r["id"] == record_id:
                current_record = r
                r["status"] = "analyzing"
        save_history(history)

        # Generate timestamped output directory: project_name_HHMMSS
        project_name = (current_record.get("filename", "project") or "project").split(".")[0] if current_record else "project"
        time_suffix = datetime.now().strftime("%H%M%S")
        output_subdir = f"{project_name}_{time_suffix}"
        project_output_dir = os.path.join(OUTPUT_DIR, output_subdir)
        os.makedirs(project_output_dir, exist_ok=True)

        # Run analysis
        result = analysis_service.run_analysis(project_path, project_output_dir)
        
        # Update status to completed
        history = load_history()
        for r in history:
            if r["id"] == record_id:
                r["status"] = "completed"
                r["result_path"] = "/frontend/index.html"
                r["output_dir"] = project_output_dir
        save_history(history)
        print(f"Background task completed for {record_id}: output to {project_output_dir}")

    except Exception as e:
        print(f"Analysis failed for {record_id}: {e}")
        history = load_history()
        for r in history:
            if r["id"] == record_id:
                r["status"] = "failed"
        save_history(history)

@app.get("/api/history")
async def get_history():
    return load_history()


@app.get("/api/rag/projects")
async def rag_projects():
    history = load_history()
    return rag_service.get_rag_projects(history)


@app.post("/api/rag/chat")
async def rag_chat(payload: RagChatRequest):
    history = [m.dict() for m in (payload.history or [])]
    result = rag_service.chat(
        record_id=payload.record_id,
        message=payload.message,
        history=history,
        top_k=payload.top_k or 6,
        session_id=payload.session_id,
        reset_memory=bool(payload.reset_memory),
    )
    return result


@app.get("/api/rag/conversation/{record_id}")
async def rag_get_conversation(record_id: str, session_id: str = "default", limit: int = 30):
    return rag_service.get_conversation(record_id=record_id, session_id=session_id, limit=limit)


@app.delete("/api/rag/conversation/{record_id}")
async def rag_clear_conversation(record_id: str, session_id: str = "default"):
    return rag_service.clear_conversation(record_id=record_id, session_id=session_id)


@app.post("/api/rag/index/{record_id}")
async def rag_build_index(record_id: str, force: bool = False):
    result = rag_service.build_project_index(record_id=record_id, force=force)
    return result


@app.get("/api/rag/index/status/{record_id}")
async def rag_index_status(record_id: str):
    return rag_service.get_index_status(record_id)


@app.post("/api/rag/search")
async def rag_search(payload: RagSearchRequest):
    return rag_service.search(
        record_id=payload.record_id,
        query=payload.query,
        top_k=payload.top_k or 8,
        force_reindex=bool(payload.force_reindex),
    )

@app.post("/api/upload")
async def upload_source(file: UploadFile = File(...)):
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="Only .zip files are supported")
    
    record_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 保存上传文件
    file_path = os.path.join(UPLOAD_DIR, f"{record_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # 解压
    extract_path = os.path.join(UPLOAD_DIR, record_id)
    with zipfile.ZipFile(file_path, 'r') as zip_ref:
        zip_ref.extractall(extract_path)
        
    # 记录
    new_record = {
        "id": record_id,
        "filename": file.filename,
        "upload_time": timestamp,
        "status": "pending",
        "result_path": "",
        "output_dir": ""
    }
    
    history = load_history()
    history.insert(0, new_record)
    save_history(history)
    
    return new_record

@app.post("/api/analyze/{record_id}")
async def start_analysis(record_id: str, background_tasks: BackgroundTasks):
    history = load_history()
    record = next((r for r in history if r["id"] == record_id), None)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
        
    project_path = os.path.join(UPLOAD_DIR, record_id)
    
    # Start background task
    background_tasks.add_task(run_analysis_task, record_id, project_path)
    
    return {"status": "started", "record": record}


@app.get("/api/trace")
async def semantic_trace(query: str):
    return analysis_service.trace_query(query)


@app.get("/api/source/{record_id}")
async def read_source_file(record_id: str, path: str):
    if not path:
        raise HTTPException(status_code=400, detail="Path is required")

    base_dir = os.path.abspath(os.path.join(UPLOAD_DIR, record_id))
    raw_path = path.replace("\\", os.sep)
    if os.path.isabs(raw_path):
        abs_path = os.path.abspath(raw_path)
        norm_base = os.path.normcase(base_dir)
        norm_abs = os.path.normcase(abs_path)
        if norm_abs.startswith(norm_base + os.sep) or norm_abs == norm_base:
            target_path = abs_path
        else:
            parts = os.path.normpath(raw_path).split(os.sep)
            rel_parts = []
            for i, p in enumerate(parts):
                if p == record_id:
                    rel_parts = parts[i + 1 :]
            if rel_parts:
                target_path = os.path.abspath(os.path.join(base_dir, *rel_parts))
            else:
                target_path = os.path.abspath(os.path.join(base_dir, os.path.basename(raw_path)))
    else:
        target_path = os.path.abspath(os.path.join(base_dir, raw_path))

    norm_base = os.path.normcase(base_dir)
    norm_target = os.path.normcase(target_path)
    if not norm_target.startswith(norm_base + os.sep) and norm_target != norm_base:
        target_path = os.path.abspath(os.path.join(base_dir, os.path.basename(raw_path)))
        norm_target = os.path.normcase(target_path)
        if not norm_target.startswith(norm_base + os.sep) and norm_target != norm_base:
            raise HTTPException(status_code=403, detail="Access denied")

    if not os.path.isfile(target_path):
        filename = os.path.basename(raw_path)
        if filename:
            for root, _, files in os.walk(base_dir):
                for fn in files:
                    if fn.lower() == filename.lower():
                        target_path = os.path.join(root, fn)
                        break
                if os.path.isfile(target_path):
                    break

    if not os.path.isfile(target_path):
        raise HTTPException(status_code=404, detail="File not found")

    try:
        with open(target_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to read file")

    return {"path": target_path, "content": content}


@app.delete("/api/history/{record_id}")
async def delete_history(record_id: str):
    history = load_history()
    new_history = [r for r in history if r.get("id") != record_id]
    if len(new_history) == len(history):
        raise HTTPException(status_code=404, detail="Record not found")
    save_history(new_history)

    upload_dir = os.path.join(UPLOAD_DIR, record_id)
    if os.path.isdir(upload_dir):
        shutil.rmtree(upload_dir, ignore_errors=True)

    for fn in os.listdir(UPLOAD_DIR):
        if fn.startswith(f"{record_id}_"):
            fp = os.path.join(UPLOAD_DIR, fn)
            if os.path.isfile(fp):
                try:
                    os.remove(fp)
                except Exception:
                    pass

    return {"status": "deleted", "id": record_id}


@app.get("/api/iteration/list")
async def list_iteration_docs():
    docs = []
    if os.path.isdir(ITERATION_DIR):
        for root, _, files in os.walk(ITERATION_DIR):
            for fn in files:
                if not fn.lower().endswith(".md"):
                    continue
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, ITERATION_DIR).replace("\\", "/")
                title = os.path.splitext(os.path.basename(fn))[0]
                try:
                    mtime = os.path.getmtime(full)
                except Exception:
                    mtime = 0
                docs.append({"path": rel, "title": title, "mtime": mtime})
    docs.sort(key=lambda x: x.get("path") or "")
    return docs


@app.get("/api/iteration/file")
async def read_iteration_doc(path: str):
    if not path:
        raise HTTPException(status_code=400, detail="Path is required")
    rel = path.replace("\\", "/").lstrip("/")
    target = os.path.abspath(os.path.join(ITERATION_DIR, rel))
    norm_base = os.path.normcase(os.path.abspath(ITERATION_DIR))
    norm_target = os.path.normcase(target)
    if not norm_target.startswith(norm_base + os.sep) and norm_target != norm_base:
        raise HTTPException(status_code=403, detail="Access denied")
    if not os.path.isfile(target):
        raise HTTPException(status_code=404, detail="File not found")
    try:
        with open(target, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to read file")
    return {"path": rel, "content": content}


# 挂载静态文件
# 挂载前端页面
app.mount("/frontend", StaticFiles(directory=os.path.join(BASE_DIR, "frontend"), html=True), name="frontend")
# 挂载输出结果（供前端读取 JSON/MD）
app.mount("/output", StaticFiles(directory=OUTPUT_DIR), name="output")
# 挂载源码目录（供前端读取源码，仅演示用）
# 注意：实际生产环境不应直接暴露全部源码，应通过 API 鉴权读取
if os.path.exists(os.path.join(BASE_DIR, "SourceCode")):
    app.mount("/source", StaticFiles(directory=os.path.join(BASE_DIR, "SourceCode")), name="source")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
