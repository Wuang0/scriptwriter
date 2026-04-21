"""
语义检索实现
支持基于余弦相似度的 Top-K 检索
"""
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
from .chroma_store import ChromaVectorStore
from ..embedding import BatchEmbedder, EmbeddingConfig, EmbeddingProvider


@dataclass
class SearchResult:
    """检索结果"""
    id: str
    text: str
    score: float
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "text": self.text,
            "score": self.score,
            "metadata": self.metadata,
        }


class SemanticSearcher:
    """语义检索器"""
    
    def __init__(
        self,
        vector_store: ChromaVectorStore,
        embedder: BatchEmbedder,
    ):
        self.vector_store = vector_store
        self.embedder = embedder
    
    @classmethod
    def create(
        cls,
        persist_directory: str = "./data/chromadb",
        collection_name: str = "scriptwriter_knowledge",
        embedding_provider: str = "zhipu",
        embedding_model: str = "embedding-3",
        api_key: Optional[str] = None,
    ) -> "SemanticSearcher":
        """工厂方法创建检索器"""
        vector_store = ChromaVectorStore(
            persist_directory=persist_directory,
            collection_name=collection_name,
        )
        
        config = EmbeddingConfig(
            provider=EmbeddingProvider(embedding_provider),
            model=embedding_model,
            api_key=api_key,
        )
        
        embedder = BatchEmbedder(config)
        
        return cls(vector_store=vector_store, embedder=embedder)
    
    async def index_data(
        self,
        records: List[Dict[str, Any]],
        text_field: str = "content",
    ) -> int:
        """索引数据"""
        texts = []
        for record in records:
            text = record.get(text_field, "")
            if record.get("title"):
                text = f"{record['title']}\n{text}"
            texts.append(text)
        
        result = await self.embedder.embed_texts(texts)
        
        indexed_records = []
        for i, record in enumerate(records):
            indexed_record = {
                **record,
                "embedding": result.embeddings[i],
            }
            indexed_records.append(indexed_record)
        
        return self.vector_store.add_records(indexed_records)
    
    async def index_json_file(
        self,
        file_path: Union[str, Path],
    ) -> int:
        """索引JSON文件"""
        file_path = Path(file_path)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        records = data.get('records', [])
        
        if records and not records[0].get('embedding'):
            return await self.index_data(records)
        else:
            return self.vector_store.add_from_json_file(file_path)
    
    async def search(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """语义检索"""
        query_embedding = await self.embedder.embed_single(query)
        
        results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=top_k,
            where=filters,
        )
        
        search_results = []
        
        if results and results.get('ids'):
            ids = results['ids'][0]
            documents = results.get('documents', [[]])[0]
            distances = results.get('distances', [[]])[0]
            metadatas = results.get('metadatas', [[]])[0]
            
            for i, doc_id in enumerate(ids):
                distance = distances[i] if i < len(distances) else 1.0
                score = 1.0 - distance
                
                metadata = metadatas[i] if i < len(metadatas) else {}
                if isinstance(metadata.get("tags"), str):
                    try:
                        metadata["tags"] = json.loads(metadata["tags"])
                    except:
                        pass
                
                search_results.append(SearchResult(
                    id=doc_id,
                    text=documents[i] if i < len(documents) else "",
                    score=score,
                    metadata=metadata,
                ))
        
        return search_results
    
    async def search_by_type(
        self,
        query: str,
        data_type: str,
        top_k: int = 5,
    ) -> List[SearchResult]:
        """按数据类型检索"""
        return await self.search(
            query=query,
            top_k=top_k,
            filters={"data_type": data_type},
        )
    
    async def search_with_threshold(
        self,
        query: str,
        threshold: float = 0.7,
        top_k: int = 10,
    ) -> List[SearchResult]:
        """带阈值过滤的检索"""
        results = await self.search(query, top_k)
        return [r for r in results if r.score >= threshold]
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return self.vector_store.get_stats()
    
    def get_record_count(self) -> int:
        """获取记录数量"""
        return self.vector_store.get_record_count()


async def build_knowledge_base(
    data_file: str = "data/output/json/all_data_embedded.json",
    persist_directory: str = "./data/chromadb",
    collection_name: str = "scriptwriter_knowledge",
    api_key: Optional[str] = None,
) -> SemanticSearcher:
    """构建知识库"""
    searcher = SemanticSearcher.create(
        persist_directory=persist_directory,
        collection_name=collection_name,
        api_key=api_key,
    )
    
    count = await searcher.index_json_file(data_file)
    print(f"已索引 {count} 条记录")
    
    return searcher
