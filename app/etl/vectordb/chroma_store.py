"""
ChromaDB 向量存储实现
"""
import json
import uuid
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions


@dataclass
class VectorRecord:
    """向量记录"""
    id: str
    text: str
    embedding: List[float]
    metadata: Dict[str, Any]


class ChromaVectorStore:
    """ChromaDB 向量存储"""
    
    def __init__(
        self,
        persist_directory: str = "./data/chromadb",
        collection_name: str = "scriptwriter_knowledge",
    ):
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True,
            )
        )
        
        self.collection_name = collection_name
        self.collection = None
    
    def create_collection(self, dimension: int = 2048) -> None:
        """创建集合"""
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine", "dimension": dimension}
        )
    
    def get_collection(self) -> Any:
        """获取集合"""
        if not self.collection:
            self.collection = self.client.get_collection(name=self.collection_name)
        return self.collection
    
    def add_records(
        self,
        records: List[Dict[str, Any]],
        id_field: str = "id",
        text_field: str = "content",
        embedding_field: str = "embedding",
        batch_size: int = 100,
    ) -> int:
        """添加记录到向量库"""
        if not self.collection:
            self.create_collection()
        
        added_count = 0
        seen_ids = set()
        
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            
            ids = []
            texts = []
            embeddings = []
            metadatas = []
            
            for idx, record in enumerate(batch):
                base_id = record.get(id_field, "")
                if base_id and base_id not in seen_ids:
                    record_id = str(base_id)
                    seen_ids.add(base_id)
                else:
                    record_id = str(uuid.uuid4())
                
                text = record.get(text_field, "")
                embedding = record.get(embedding_field, [])
                
                if not embedding:
                    continue
                
                ids.append(record_id)
                texts.append(text)
                embeddings.append(embedding)
                
                metadata = {
                    k: v for k, v in record.items()
                    if k not in [id_field, text_field, embedding_field]
                    and isinstance(v, (str, int, float, bool))
                }
                if "tags" in record and isinstance(record["tags"], list):
                    metadata["tags"] = json.dumps(record["tags"], ensure_ascii=False)
                metadatas.append(metadata)
            
            if ids:
                self.collection.add(
                    ids=ids,
                    documents=texts,
                    embeddings=embeddings,
                    metadatas=metadatas,
                )
                added_count += len(ids)
        
        return added_count
    
    def add_from_json_file(
        self,
        file_path: Union[str, Path],
        id_field: str = "id",
        text_field: str = "content",
        embedding_field: str = "embedding",
    ) -> int:
        """从JSON文件添加记录"""
        file_path = Path(file_path)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        records = data.get('records', [])
        
        for i, record in enumerate(records):
            if not record.get(id_field):
                record[id_field] = f"doc_{i}"
        
        return self.add_records(records, id_field, text_field, embedding_field)
    
    def search(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        where_document: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """向量检索"""
        collection = self.get_collection()
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
            where_document=where_document,
            include=["documents", "metadatas", "distances", "embeddings"]
        )
        
        return results
    
    def search_by_text(
        self,
        query_text: str,
        embedding_func: Any,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """文本检索（需要embedding函数）"""
        query_embedding = embedding_func([query_text])[0]
        return self.search(query_embedding, n_results, where)
    
    def get_record_count(self) -> int:
        """获取记录数量"""
        collection = self.get_collection()
        return collection.count()
    
    def delete_collection(self) -> None:
        """删除集合"""
        self.client.delete_collection(name=self.collection_name)
        self.collection = None
    
    def reset(self) -> None:
        """重置向量库"""
        self.client.reset()
        self.collection = None
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        try:
            collection = self.get_collection()
            return {
                "collection_name": self.collection_name,
                "record_count": collection.count(),
                "persist_directory": str(self.persist_directory),
            }
        except Exception as e:
            return {
                "collection_name": self.collection_name,
                "error": str(e),
            }
