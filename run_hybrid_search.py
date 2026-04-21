#!/usr/bin/env python
"""混合检索测试与评估"""
import asyncio
import os
import argparse
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

from app.etl.vectordb import (
    ChromaVectorStore,
    SemanticSearcher,
    HybridSearcher,
    RetrievalEvaluator,
    check_chromadb,
)
from app.etl.embedding import BatchEmbedder, EmbeddingConfig


TEST_QUERIES = [
    {
        "query": "密室杀人案件",
        "relevant_types": ["trick"],
        "relevant_keywords": ["密室", "杀人", "诡计"],
    },
    {
        "query": "氰化物中毒症状",
        "relevant_types": ["poison", "forensic"],
        "relevant_keywords": ["氰化物", "中毒", "毒物"],
    },
    {
        "query": "DNA鉴定方法",
        "relevant_types": ["forensic"],
        "relevant_keywords": ["DNA", "鉴定", "身份"],
    },
    {
        "query": "不在场证明诡计",
        "relevant_types": ["trick"],
        "relevant_keywords": ["不在场", "证明", "时间"],
    },
    {
        "query": "砷化物中毒特征",
        "relevant_types": ["poison", "forensic"],
        "relevant_keywords": ["砷", "中毒", "症状"],
    },
]


async def run_comparison(
    persist_dir: str,
    collection: str,
    queries: List[Dict[str, Any]],
    top_k: int,
    vector_weight: float,
    keyword_weight: float,
):
    check_chromadb()
    
    api_key = os.getenv("ZHIPUAI_API_KEY") or os.getenv("ZHIPU_API_KEY")
    
    print("=== 初始化检索器 ===\n")
    
    vector_store = ChromaVectorStore(
        persist_directory=persist_dir,
        collection_name=collection,
    )
    
    embedder = BatchEmbedder(
        EmbeddingConfig(
            provider="zhipu",
            model="embedding-3",
            api_key=api_key,
        )
    )
    
    semantic_searcher = SemanticSearcher(vector_store, embedder)
    
    hybrid_searcher = HybridSearcher(
        vector_store,
        vector_weight=vector_weight,
        keyword_weight=keyword_weight,
    )
    hybrid_searcher.build_keyword_index()
    
    evaluator = RetrievalEvaluator()
    
    print("=== 检索对比测试 ===\n")
    
    all_metrics = {
        "vector": [],
        "hybrid": [],
        "rrf": [],
    }
    
    for test_case in queries:
        query = test_case["query"]
        relevant_types = set(test_case["relevant_types"])
        relevant_keywords = test_case["relevant_keywords"]
        
        print(f"查询: {query}")
        print("-" * 60)
        
        query_embedding = await embedder.embed_single(query)
        
        vector_results = await semantic_searcher.search(query, top_k=top_k)
        
        hybrid_results = hybrid_searcher.search(
            query, query_embedding, top_k=top_k,
            vector_weight=vector_weight,
            keyword_weight=keyword_weight,
        )
        
        rrf_results = hybrid_searcher.search_with_rrf(
            query, query_embedding, top_k=top_k,
        )
        
        relevant_ids = set()
        for r in vector_results:
            if r.metadata.get("data_type") in relevant_types:
                relevant_ids.add(r.id)
        for r in hybrid_results:
            if r.metadata.get("data_type") in relevant_types:
                relevant_ids.add(r.id)
        
        print(f"相关文档数: {len(relevant_ids)}")
        print()
        
        print("【纯向量检索 Top-3】")
        for i, r in enumerate(vector_results[:3], 1):
            print(f"  {i}. [相似度: {r.score:.4f}] {r.metadata.get('title', 'N/A')}")
        print()
        
        print("【混合检索 Top-3】")
        for i, r in enumerate(hybrid_results[:3], 1):
            print(f"  {i}. [混合: {r.hybrid_score:.4f} | 向量: {r.vector_score:.4f} | 关键词: {r.keyword_score:.4f}] {r.metadata.get('title', 'N/A')}")
        print()
        
        print("【RRF融合检索 Top-3】")
        for i, r in enumerate(rrf_results[:3], 1):
            print(f"  {i}. [RRF: {r.hybrid_score:.4f}] {r.metadata.get('title', 'N/A')}")
        print()
        
        vector_metrics = evaluator.evaluate(vector_results, relevant_ids)
        hybrid_metrics = evaluator.evaluate(hybrid_results, relevant_ids)
        rrf_metrics = evaluator.evaluate(rrf_results, relevant_ids)
        
        all_metrics["vector"].append(vector_metrics)
        all_metrics["hybrid"].append(hybrid_metrics)
        all_metrics["rrf"].append(rrf_metrics)
        
        print("【评估指标】")
        print(f"  向量检索: P@5={vector_metrics['precision@5']:.3f}, NDCG@5={vector_metrics['ndcg@5']:.3f}, MRR={vector_metrics['mrr']:.3f}")
        print(f"  混合检索: P@5={hybrid_metrics['precision@5']:.3f}, NDCG@5={hybrid_metrics['ndcg@5']:.3f}, MRR={hybrid_metrics['mrr']:.3f}")
        print(f"  RRF检索:  P@5={rrf_metrics['precision@5']:.3f}, NDCG@5={rrf_metrics['ndcg@5']:.3f}, MRR={rrf_metrics['mrr']:.3f}")
        print("\n")
    
    print("=== 平均评估指标 ===\n")
    
    for method in ["vector", "hybrid", "rrf"]:
        metrics_list = all_metrics[method]
        avg_metrics = {}
        
        for key in metrics_list[0].keys():
            avg_metrics[key] = sum(m[key] for m in metrics_list) / len(metrics_list)
        
        method_names = {
            "vector": "纯向量检索",
            "hybrid": "混合检索",
            "rrf": "RRF融合检索",
        }
        
        print(f"【{method_names[method]}】")
        print(f"  Precision@5: {avg_metrics['precision@5']:.4f}")
        print(f"  Recall@5:    {avg_metrics['recall@5']:.4f}")
        print(f"  NDCG@5:      {avg_metrics['ndcg@5']:.4f}")
        print(f"  MRR:         {avg_metrics['mrr']:.4f}")
        print()
    
    return all_metrics


async def optimize_weights(
    persist_dir: str,
    collection: str,
    queries: List[Dict[str, Any]],
    top_k: int,
):
    check_chromadb()
    
    api_key = os.getenv("ZHIPUAI_API_KEY") or os.getenv("ZHIPU_API_KEY")
    
    print("=== 权重优化测试 ===\n")
    
    vector_store = ChromaVectorStore(
        persist_directory=persist_dir,
        collection_name=collection,
    )
    
    embedder = BatchEmbedder(
        EmbeddingConfig(
            provider="zhipu",
            model="embedding-3",
            api_key=api_key,
        )
    )
    
    hybrid_searcher = HybridSearcher(vector_store)
    hybrid_searcher.build_keyword_index()
    
    evaluator = RetrievalEvaluator()
    
    weight_combinations = [
        (0.3, 0.7),
        (0.4, 0.6),
        (0.5, 0.5),
        (0.6, 0.4),
        (0.7, 0.3),
        (0.8, 0.2),
    ]
    
    results = []
    
    for v_weight, k_weight in weight_combinations:
        total_ndcg = 0.0
        
        for test_case in queries:
            query = test_case["query"]
            relevant_types = set(test_case["relevant_types"])
            
            query_embedding = await embedder.embed_single(query)
            
            hybrid_results = hybrid_searcher.search(
                query, query_embedding, top_k=top_k,
                vector_weight=v_weight,
                keyword_weight=k_weight,
            )
            
            relevant_ids = set()
            for r in hybrid_results:
                if r.metadata.get("data_type") in relevant_types:
                    relevant_ids.add(r.id)
            
            metrics = evaluator.evaluate(hybrid_results, relevant_ids)
            total_ndcg += metrics["ndcg@5"]
        
        avg_ndcg = total_ndcg / len(queries)
        results.append((v_weight, k_weight, avg_ndcg))
        
        print(f"向量权重={v_weight:.1f}, 关键词权重={k_weight:.1f} -> NDCG@5={avg_ndcg:.4f}")
    
    best = max(results, key=lambda x: x[2])
    print(f"\n最优权重: 向量={best[0]:.1f}, 关键词={best[1]:.1f}, NDCG@5={best[2]:.4f}")
    
    return results


def main():
    parser = argparse.ArgumentParser(description="混合检索测试与评估")
    parser.add_argument("--persist-dir", "-p", default="./data/chromadb", help="向量库目录")
    parser.add_argument("--collection", "-c", default="scriptwriter_knowledge", help="集合名称")
    parser.add_argument("--top-k", "-k", type=int, default=5, help="返回结果数")
    parser.add_argument("--vector-weight", "-v", type=float, default=0.6, help="向量权重")
    parser.add_argument("--keyword-weight", "-w", type=float, default=0.4, help="关键词权重")
    parser.add_argument("--optimize", action="store_true", help="运行权重优化")
    
    args = parser.parse_args()
    
    if args.optimize:
        asyncio.run(optimize_weights(
            persist_dir=args.persist_dir,
            collection=args.collection,
            queries=TEST_QUERIES,
            top_k=args.top_k,
        ))
    else:
        asyncio.run(run_comparison(
            persist_dir=args.persist_dir,
            collection=args.collection,
            queries=TEST_QUERIES,
            top_k=args.top_k,
            vector_weight=args.vector_weight,
            keyword_weight=args.keyword_weight,
        ))


if __name__ == "__main__":
    main()
