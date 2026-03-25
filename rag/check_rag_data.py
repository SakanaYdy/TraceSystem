#!/usr/bin/env python3
"""
诊断脚本：检查feature_catalog和feature_chain_index_docs中的数据
用于排查为什么某些功能（如登录）检索不到
"""
import json
import os
import sys
from pathlib import Path

def find_latest_project_output(output_dir):
    """找最新的项目输出目录（project_name_HHMMSS格式）"""
    if not os.path.isdir(output_dir):
        return None
    
    candidates = []
    for entry in os.listdir(output_dir):
        entry_path = os.path.join(output_dir, entry)
        if os.path.isdir(entry_path) and len(entry) >= 7:
            if entry[-7] == "_" and entry[-6:].isdigit():
                candidates.append((entry, entry_path))
    
    if candidates:
        candidates.sort(reverse=True)
        return candidates[0][1]
    return output_dir

def check_feature_catalog(output_dir):
    """检查feature_catalog.json中的功能"""
    catalog_path = os.path.join(output_dir, "feature_catalog.json")
    if not os.path.isfile(catalog_path):
        print(f"❌ 找不到feature_catalog.json: {catalog_path}")
        return None
    
    try:
        with open(catalog_path, "r", encoding="utf-8") as f:
            catalog = json.load(f)
    except Exception as e:
        print(f"❌ 读取feature_catalog.json失败: {e}")
        return None
    
    features = catalog.get("features", []) or []
    print(f"\n📊 Feature Catalog 包含 {len(features)} 个功能")
    
    login_features = [f for f in features if "登" in str(f.get("name", "")) or "login" in str(f.get("name", "")).lower()]
    print(f"   其中含'登'或'login'关键词的功能: {len(login_features)}")
    
    # 查找是否有任何anchors为空的功能
    no_anchor_count = sum(1 for f in features if not (f.get("anchors") or []))
    print(f"   缺少anchors的功能: {no_anchor_count}")
    
    if login_features:
        print("\n🔍 找到'登'/'login'相关功能:")
        for feat in login_features:
            print(f"   - 功能名: {feat.get('name')}")
            print(f"     ID: {feat.get('id')}")
            print(f"     屏幕: {feat.get('screen')}")
            print(f"     Anchors数: {len(feat.get('anchors', []) or [])}")
            if not feat.get("anchors"):
                print(f"     ⚠️  无anchors - 不会被写入索引!")
    
    return features

def check_feature_chain_index(output_dir):
    """检查feature_chain_index_docs.jsonl中的方法"""
    index_path = os.path.join(output_dir, "feature_chain_index_docs.jsonl")
    if not os.path.isfile(index_path):
        print(f"\n❌ 找不到feature_chain_index_docs.jsonl: {index_path}")
        return None
    
    records = []
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            for idx, line in enumerate(f):
                line = line.strip()
                if line:
                    try:
                        rec = json.loads(line)
                        records.append(rec)
                    except Exception:
                        pass
    except Exception as e:
        print(f"❌ 读取feature_chain_index_docs.jsonl失败: {e}")
        return None
    
    print(f"\n📄 Feature Index 包含 {len(records)} 条记录")
    
    login_records = [
        r for r in records 
        if "登" in str(r.get("feature_name", "")) or "login" in str(r.get("feature_name", "")).lower()
    ]
    print(f"   其中含'登'或'login'关键词的记录: {len(login_records)}")
    
    if login_records:
        print("\n🔍 找到'登'/'login'相关索引记录:")
        for rec in login_records[:5]:  # 只显示前5条
            print(f"   - 功能: {rec.get('feature_name')}")
            print(f"     方法: {rec.get('method_full_name')}")
            print(f"     顺序: {rec.get('method_order')}")
    
    return records

def check_keyword_search(records, keyword):
    """测试关键词搜索"""
    if not records:
        return []
    
    matches = []
    for rec in records:
        text = str(rec.get("text", "") or "")
        if keyword in text:
            matches.append(rec)
    
    return matches

def main():
    # 查找最新的项目输出
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "output")
    
    project_output = find_latest_project_output(output_dir)
    if not project_output:
        print(f"❌ 未找到项目输出目录")
        sys.exit(1)
    
    print(f"🔎 检查项目输出: {project_output}")
    print("=" * 60)
    
    # 检查feature_catalog
    features = check_feature_catalog(project_output)
    
    # 检查feature_chain_index_docs
    index_records = check_feature_chain_index(project_output)
    
    # 测试关键词搜索
    if index_records:
        print("\n🔍 关键词匹配测试:")
        keywords = ["登录", "login", "认证", "Auth"]
        for kw in keywords:
            matches = check_keyword_search(index_records, kw)
            print(f"   '{kw}': {len(matches)} 条匹配")
    
    # 总结
    print("\n" + "=" * 60)
    print("📋 总结:")
    if features and not any("登" in str(f.get("name", "")) or "login" in str(f.get("name", "")).lower() for f in features):
        print("   ⚠️  登录功能可能未被feature discovery检测到")
    elif features:
        login_feats = [f for f in features if "登" in str(f.get("name", "")) or "login" in str(f.get("name", "")).lower()]
        if login_feats and all(not f.get("anchors") for f in login_feats):
            print("   ⚠️  登录功能存在但没有anchors，导致未被添加到索引")
        elif login_feats:
            print("   ✅ 登录功能存在且有anchors")
    
    if index_records:
        if not any("登" in str(r.get("feature_name", "")) or "login" in str(r.get("feature_name", "")).lower() for r in index_records):
            print("   ⚠️  登录功能不在feature_chain_index中")
        else:
            print("   ✅ 登录功能在feature_chain_index中")

if __name__ == "__main__":
    main()
