#!/usr/bin/env python
"""构建向量知识库并测试语义检索"""
import asyncio
import os
import argparse
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from app.etl.vectordb import ChromaVectorStore, SemanticSearcher, CHROMADB_AVAILABLE, check_chromadb


async def build_and_search(
    data_file: str,
    persist_dir: str,
    collection: str,
    queries: list,
    top_k: int,
):
    check_chromadb()
    
    api_key = os.getenv("ZHIPUAI_API_KEY") or os.getenv("ZHIPU_API_KEY")
    
    print("=== 构建向量知识库 ===\n")
    
    searcher = SemanticSearcher.create(
        persist_directory=persist_dir,
        collection_name=collection,
        api_key=api_key,
    )
    
    data_path = Path(data_file)
    if data_path.exists():
        count = await searcher.index_json_file(data_path)
        print(f"已索引 {count} 条记录\n")
    else:
        print(f"数据文件不存在: {data_file}")
        print("尝试使用已存在的向量库...\n")
    
    stats = searcher.get_stats()
    print(f"向量库统计: {stats}\n")
    
    if queries:
        print("=== 语义检索测试 ===\n")
        
        for query in queries:
            print(f"查询: {query}")
            print("-" * 50)
            
            results = await searcher.search(query, top_k=top_k)
            
            for i, result in enumerate(results, 1):
                print(f"{i}. [相似度: {result.score:.4f}]")
                print(f"   ID: {result.id}")
                print(f"   类型: {result.metadata.get('data_type', 'unknown')}")
                print(f"   标题: {result.metadata.get('title', 'N/A')}")
                print(f"   标签: {result.metadata.get('tags', [])}")
                print(f"   内容: {result.text[:100]}...")
                print()
            
            print()


async def search_only(
    persist_dir: str,
    collection: str,
    queries: list,
    top_k: int,
):
    check_chromadb()
    
    api_key = os.getenv("ZHIPUAI_API_KEY") or os.getenv("ZHIPU_API_KEY")
    
    searcher = SemanticSearcher.create(
        persist_directory=persist_dir,
        collection_name=collection,
        api_key=api_key,
    )
    
    print(f"向量库统计: {searcher.get_stats()}\n")
    
    print("=== 语义检索 ===\n")
    
    for query in queries:
        print(f"查询: {query}")
        print("-" * 50)
        
        results = await searcher.search(query, top_k=top_k)
        
        for i, result in enumerate(results, 1):
            print(f"{i}. [相似度: {result.score:.4f}]")
            print(f"   类型: {result.metadata.get('data_type', 'unknown')}")
            print(f"   标题: {result.metadata.get('title', 'N/A')}")
            print(f"   内容: {result.text[:100]}...")
            print()
        
        print()


def main():
    parser = argparse.ArgumentParser(description="向量知识库构建与检索")
    parser.add_argument("--data", "-d", default="data/output/json/all_data_embedded.json", help="数据文件路径")
    parser.add_argument("--persist-dir", "-p", default="./data/chromadb", help="向量库持久化目录")
    parser.add_argument("--collection", "-c", default="scriptwriter_knowledge", help="集合名称")
    parser.add_argument("--query", "-q", action="append", help="检索查询（可多次指定）")
    parser.add_argument("--top-k", "-k", type=int, default=5, help="返回结果数量")
    parser.add_argument("--search-only", action="store_true", help="仅执行检索（不重建索引）")
    
    args = parser.parse_args()
    
    queries = args.query or [
        "密室杀人案件",
        "氰化物中毒",
        "DNA鉴定方法",
    ]
    
    if args.search_only:
        asyncio.run(search_only(
            persist_dir=args.persist_dir,
            collection=args.collection,
            queries=queries,
            top_k=args.top_k,
        ))
    else:
        asyncio.run(build_and_search(
            data_file=args.data,
            persist_dir=args.persist_dir,
            collection=args.collection,
            queries=queries,
            top_k=args.top_k,
        ))


if __name__ == "__main__":
    main()
