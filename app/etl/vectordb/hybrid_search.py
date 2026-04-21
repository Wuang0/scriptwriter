"""
混合检索模块
结合向量检索和关键词匹配的 Hybrid Search
"""
import re
import math
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from collections import Counter, defaultdict
from .chroma_store import ChromaVectorStore
from .semantic_search import SearchResult


@dataclass
class HybridResult:
    """混合检索结果"""
    id: str
    text: str
    vector_score: float
    keyword_score: float
    hybrid_score: float
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "text": self.text,
            "vector_score": self.vector_score,
            "keyword_score": self.keyword_score,
            "hybrid_score": self.hybrid_score,
            "metadata": self.metadata,
        }


class BM25:
    """BM25 关键词检索"""
    
    def __init__(
        self,
        k1: float = 1.5,
        b: float = 0.75,
    ):
        self.k1 = k1
        self.b = b
        self.documents: List[str] = []
        self.doc_ids: List[str] = []
        self.doc_tokens: List[List[str]] = []
        self.doc_lengths: List[int] = []
        self.avg_doc_length: float = 0.0
        self.idf: Dict[str, float] = {}
        self.doc_freq: Dict[str, int] = defaultdict(int)
    
    def tokenize(self, text: str) -> List[str]:
        """分词"""
        text = text.lower()
        tokens = re.findall(r'[\u4e00-\u9fff]+|[a-z]+|[0-9]+', text)
        return tokens
    
    def index(self, documents: List[str], doc_ids: List[str]) -> None:
        """建立索引"""
        self.documents = documents
        self.doc_ids = doc_ids
        
        self.doc_tokens = [self.tokenize(doc) for doc in documents]
        self.doc_lengths = [len(tokens) for tokens in self.doc_tokens]
        self.avg_doc_length = sum(self.doc_lengths) / len(self.doc_lengths) if self.doc_lengths else 0
        
        self.doc_freq = defaultdict(int)
        for tokens in self.doc_tokens:
            unique_tokens = set(tokens)
            for token in unique_tokens:
                self.doc_freq[token] += 1
        
        total_docs = len(documents)
        self.idf = {}
        for token, freq in self.doc_freq.items():
            self.idf[token] = math.log((total_docs - freq + 0.5) / (freq + 0.5) + 1)
    
    def search(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """检索"""
        query_tokens = self.tokenize(query)
        scores = []
        
        for i, doc_tokens in enumerate(self.doc_tokens):
            score = 0.0
            doc_length = self.doc_lengths[i]
            
            token_counts = Counter(doc_tokens)
            
            for token in query_tokens:
                if token not in self.idf:
                    continue
                
                tf = token_counts.get(token, 0)
                idf = self.idf[token]
                
                numerator = tf * (self.k1 + 1)
                denominator = tf + self.k1 * (1 - self.b + self.b * doc_length / self.avg_doc_length)
                
                score += idf * numerator / denominator
            
            scores.append((self.doc_ids[i], score))
        
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]


class HybridSearcher:
    """混合检索器"""
    
    def __init__(
        self,
        vector_store: ChromaVectorStore,
        vector_weight: float = 0.5,
        keyword_weight: float = 0.5,
    ):
        self.vector_store = vector_store
        self.vector_weight = vector_weight
        self.keyword_weight = keyword_weight
        self.bm25 = BM25()
        self.documents: List[str] = []
        self.doc_ids: List[str] = []
        self.doc_metadatas: Dict[str, Dict[str, Any]] = {}
    
    def build_keyword_index(self) -> None:
        """构建关键词索引"""
        collection = self.vector_store.get_collection()
        
        results = collection.get(include=["documents", "metadatas"])
        
        self.documents = results.get("documents", [])
        self.doc_ids = results.get("ids", [])
        metadatas = results.get("metadatas", [])
        
        self.doc_metadatas = {}
        for i, doc_id in enumerate(self.doc_ids):
            self.doc_metadatas[doc_id] = metadatas[i] if i < len(metadatas) else {}
        
        self.bm25.index(self.documents, self.doc_ids)
    
    @classmethod
    def create(
        cls,
        persist_directory: str = "./data/chromadb",
        collection_name: str = "scriptwriter_knowledge",
        vector_weight: float = 0.5,
        keyword_weight: float = 0.5,
    ) -> "HybridSearcher":
        """工厂方法创建混合检索器"""
        vector_store = ChromaVectorStore(
            persist_directory=persist_directory,
            collection_name=collection_name,
        )
        
        searcher = cls(
            vector_store=vector_store,
            vector_weight=vector_weight,
            keyword_weight=keyword_weight,
        )
        searcher.build_keyword_index()
        
        return searcher
    
    def search(
        self,
        query: str,
        query_embedding: List[float],
        top_k: int = 10,
        vector_weight: Optional[float] = None,
        keyword_weight: Optional[float] = None,
    ) -> List[HybridResult]:
        """混合检索"""
        vector_weight = vector_weight or self.vector_weight
        keyword_weight = keyword_weight or self.keyword_weight
        
        vector_results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=top_k * 2,
        )
        
        vector_scores = {}
        vector_docs = {}
        vector_metas = {}
        
        if vector_results and vector_results.get('ids'):
            ids = vector_results['ids'][0]
            docs = vector_results.get('documents', [[]])[0]
            distances = vector_results.get('distances', [[]])[0]
            metas = vector_results.get('metadatas', [[]])[0]
            
            for i, doc_id in enumerate(ids):
                distance = distances[i] if i < len(distances) else 1.0
                vector_scores[doc_id] = 1.0 - distance
                vector_docs[doc_id] = docs[i] if i < len(docs) else ""
                vector_metas[doc_id] = metas[i] if i < len(metas) else {}
        
        keyword_results = self.bm25.search(query, top_k * 2)
        keyword_scores = {}
        
        max_keyword_score = max((score for _, score in keyword_results), default=1.0)
        if max_keyword_score == 0:
            max_keyword_score = 1.0
        
        for doc_id, score in keyword_results:
            keyword_scores[doc_id] = score / max_keyword_score
        
        all_doc_ids = set(vector_scores.keys()) | set(keyword_scores.keys())
        
        hybrid_results = []
        for doc_id in all_doc_ids:
            v_score = vector_scores.get(doc_id, 0.0)
            k_score = keyword_scores.get(doc_id, 0.0)
            
            hybrid_score = vector_weight * v_score + keyword_weight * k_score
            
            text = vector_docs.get(doc_id, "")
            metadata = vector_metas.get(doc_id, self.doc_metadatas.get(doc_id, {}))
            
            hybrid_results.append(HybridResult(
                id=doc_id,
                text=text,
                vector_score=v_score,
                keyword_score=k_score,
                hybrid_score=hybrid_score,
                metadata=metadata,
            ))
        
        hybrid_results.sort(key=lambda x: x.hybrid_score, reverse=True)
        
        return hybrid_results[:top_k]
    
    def search_with_rrf(
        self,
        query: str,
        query_embedding: List[float],
        top_k: int = 10,
        k: int = 60,
    ) -> List[HybridResult]:
        """使用RRF(Reciprocal Rank Fusion)融合"""
        vector_results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=top_k * 2,
        )
        
        vector_ranks = {}
        vector_docs = {}
        vector_metas = {}
        
        if vector_results and vector_results.get('ids'):
            ids = vector_results['ids'][0]
            docs = vector_results.get('documents', [[]])[0]
            distances = vector_results.get('distances', [[]])[0]
            metas = vector_results.get('metadatas', [[]])[0]
            
            for rank, doc_id in enumerate(ids, 1):
                vector_ranks[doc_id] = rank
                vector_docs[doc_id] = docs[rank-1] if rank-1 < len(docs) else ""
                vector_metas[doc_id] = metas[rank-1] if rank-1 < len(metas) else {}
        
        keyword_results = self.bm25.search(query, top_k * 2)
        keyword_ranks = {}
        
        for rank, (doc_id, _) in enumerate(keyword_results, 1):
            keyword_ranks[doc_id] = rank
        
        all_doc_ids = set(vector_ranks.keys()) | set(keyword_ranks.keys())
        
        hybrid_results = []
        for doc_id in all_doc_ids:
            v_rank = vector_ranks.get(doc_id, len(vector_ranks) + 1)
            k_rank = keyword_ranks.get(doc_id, len(keyword_ranks) + 1)
            
            rrf_score = 1.0 / (k + v_rank) + 1.0 / (k + k_rank)
            
            v_score = 1.0 / v_rank if doc_id in vector_ranks else 0.0
            k_score = 1.0 / k_rank if doc_id in keyword_ranks else 0.0
            
            text = vector_docs.get(doc_id, "")
            metadata = vector_metas.get(doc_id, self.doc_metadatas.get(doc_id, {}))
            
            hybrid_results.append(HybridResult(
                id=doc_id,
                text=text,
                vector_score=v_score,
                keyword_score=k_score,
                hybrid_score=rrf_score,
                metadata=metadata,
            ))
        
        hybrid_results.sort(key=lambda x: x.hybrid_score, reverse=True)
        
        return hybrid_results[:top_k]


class RetrievalEvaluator:
    """检索评估器"""
    
    @staticmethod
    def precision_at_k(results: List[Any], relevant_ids: set, k: int = 5) -> float:
        """Precision@K"""
        if k == 0:
            return 0.0
        
        top_k_ids = {r.id for r in results[:k]}
        relevant_in_top_k = top_k_ids & relevant_ids
        
        return len(relevant_in_top_k) / k
    
    @staticmethod
    def recall_at_k(results: List[Any], relevant_ids: set, k: int = 5) -> float:
        """Recall@K"""
        if not relevant_ids:
            return 0.0
        
        top_k_ids = {r.id for r in results[:k]}
        relevant_in_top_k = top_k_ids & relevant_ids
        
        return len(relevant_in_top_k) / len(relevant_ids)
    
    @staticmethod
    def ndcg_at_k(results: List[Any], relevant_ids: set, k: int = 5) -> float:
        """NDCG@K"""
        if not relevant_ids:
            return 0.0
        
        dcg = 0.0
        for i, r in enumerate(results[:k]):
            if r.id in relevant_ids:
                dcg += 1.0 / math.log2(i + 2)
        
        ideal_dcg = 0.0
        for i in range(min(len(relevant_ids), k)):
            ideal_dcg += 1.0 / math.log2(i + 2)
        
        if ideal_dcg == 0:
            return 0.0
        
        return dcg / ideal_dcg
    
    @staticmethod
    def mrr(results: List[Any], relevant_ids: set) -> float:
        """Mean Reciprocal Rank"""
        for i, r in enumerate(results, 1):
            if r.id in relevant_ids:
                return 1.0 / i
        return 0.0
    
    def evaluate(
        self,
        results: List[Any],
        relevant_ids: set,
        k_values: List[int] = [1, 3, 5, 10],
    ) -> Dict[str, float]:
        """综合评估"""
        metrics = {}
        
        for k in k_values:
            metrics[f"precision@{k}"] = self.precision_at_k(results, relevant_ids, k)
            metrics[f"recall@{k}"] = self.recall_at_k(results, relevant_ids, k)
            metrics[f"ndcg@{k}"] = self.ndcg_at_k(results, relevant_ids, k)
        
        metrics["mrr"] = self.mrr(results, relevant_ids)
        
        return metrics
