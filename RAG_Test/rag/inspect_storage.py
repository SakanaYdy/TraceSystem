"""
检查向量库和索引元数据的内容。
用法:
  python inspect_storage.py [record_id] [--chunks] [--metadata]
"""

import json
import os
import sys
from pathlib import Path

from service import RagService


def inspect_index_meta(base_dir: str, record_id: str) -> None:
    """查看索引元数据。"""
    service = RagService(base_dir)
    meta = service.get_index_status(record_id)
    
    print(f"\n{'='*60}")
    print(f"索引状态 (record_id={record_id})")
    print(f"{'='*60}")
    print(json.dumps(meta, ensure_ascii=False, indent=2))


def inspect_vector_store(base_dir: str, record_id: str, show_chunks: bool = False) -> None:
    """检查向量库中的内容。"""
    service = RagService(base_dir)
    
    print(f"\n{'='*60}")
    print(f"向量库信息 (record_id={record_id})")
    print(f"{'='*60}")
    
    if not service.vector_store.enabled:
        print(f"⚠️  向量库未启用或初始化失败: {service.vector_store.error_message}")
        return
    
    try:
        import chromadb
        
        client = chromadb.PersistentClient(path=service.vector_store.persist_path)
        collection_name = service.vector_store._collection_name(record_id)
        
        print(f"Chroma DB 路径: {service.vector_store.persist_path}")
        print(f"集合名称: {collection_name}")
        
        try:
            collection = client.get_collection(name=collection_name)
            count = collection.count()
            print(f"Chunk 总数: {count}")
            
            if show_chunks and count > 0:
                # 获取前5条样例
                sample = collection.get(limit=5, include=["documents", "metadatas"])
                print(f"\n前 5 条样例:")
                for i, (doc, meta) in enumerate(zip(sample.get("documents", []), sample.get("metadatas", [])), 1):
                    print(f"\n  [{i}] Chunk ID: {meta.get('chunk_id')}")
                    print(f"      Source: {meta.get('source_type')} ({meta.get('path')})")
                    preview = doc[:150].replace("\n", " ") if doc else "(empty)"
                    print(f"      Text: {preview}...")
            
        except Exception as e:
            print(f"⚠️  集合不存在或查询失败: {e}")
            
    except ImportError:
        print("⚠️  chromadb 未安装，无法检查向量库")


def inspect_documents(base_dir: str, record_id: str) -> None:
    """检查已加载的分析文档。"""
    service = RagService(base_dir)
    docs = service._load_analysis_docs()
    
    print(f"\n{'='*60}")
    print(f"分析文档 (索引输入)")
    print(f"{'='*60}")
    print(f"来源: output/feature_chain_index_docs.jsonl")
    print(f"加载文档数: {len(docs)}")
    
    if docs:
        print(f"\n样例文档 (前3条):")
        for i, doc in enumerate(docs[:3], 1):
            print(f"\n  [{i}]")
            print(f"      Source Type: {doc.get('source_type')}")
            print(f"      Path: {doc.get('path')}")
            preview = doc.get('text', '')[:100].replace('\n', ' ')
            print(f"      Text Preview: {preview}...")


def inspect_logs(base_dir: str, record_id: str) -> None:
    """检查对话日志。"""
    service = RagService(base_dir)
    log_dir = service.log_dir
    
    print(f"\n{'='*60}")
    print(f"对话日志")
    print(f"{'='*60}")
    print(f"日志目录: {log_dir}")
    
    if not os.path.isdir(log_dir):
        print(f"⚠️  日志目录不存在")
        return
    
    logs = list(Path(log_dir).glob(f"rag_chat_{record_id}_*.jsonl"))
    print(f"日志文件数: {len(logs)}")
    
    for log_path in sorted(logs)[-3:]:  # 最近3个
        print(f"\n📄 {log_path.name}")
        with open(log_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            print(f"   行数: {len(lines)}")
            if lines:
                recent = json.loads(lines[-1])
                print(f"   最后一条: {recent.get('timestamp')} - {recent.get('message')[:60]}")


# # 查看全部信息
# python inspect_storage.py d:\nju\源代码解析\TraceSystem --record-id demo_record --all

# # 仅查看索引状态
# python inspect_storage.py d:\nju\源代码解析\TraceSystem --record-id demo_record --meta

# # 仅查看已加载的分析文档
# python inspect_storage.py d:\nju\源代码解析\TraceSystem --record-id demo_record --docs

# # 仅查看向量库 chunks（建立索引后）
# python inspect_storage.py d:\nju\源代码解析\TraceSystem --record-id demo_record --chunks

# # 仅查看对话日志（进行过对话后）
# python inspect_storage.py d:\nju\源代码解析\TraceSystem --record-id demo_record --logs


def main() -> None:
    """主入口。"""
    import argparse
    
    parser = argparse.ArgumentParser(description="检查 RAG 存储内容")
    parser.add_argument("base_dir", nargs="?", default=r"d:\nju\源代码解析\TraceSystem", help="TraceSystem 目录")
    parser.add_argument("--record-id", default="demo_record", help="项目 ID")
    parser.add_argument("--chunks", action="store_true", help="显示向量库中的样例 chunks")
    parser.add_argument("--meta", action="store_true", help="显示索引元数据")
    parser.add_argument("--docs", action="store_true", help="显示已加载的分析文档")
    parser.add_argument("--logs", action="store_true", help="显示对话日志")
    parser.add_argument("--all", action="store_true", help="显示全部")
    
    args = parser.parse_args()
    
    if args.all:
        args.meta = args.chunks = args.docs = args.logs = True
    
    if args.meta:
        inspect_index_meta(args.base_dir, args.record_id)
    
    if args.chunks or args.all:
        inspect_vector_store(args.base_dir, args.record_id, show_chunks=True)
    
    if args.docs or args.all:
        inspect_documents(args.base_dir, args.record_id)
    
    if args.logs or args.all:
        inspect_logs(args.base_dir, args.record_id)
    
    print(f"\n{'='*60}")
    print("✅ 检查完成")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
