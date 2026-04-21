"""
Embedding基类
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import time


@dataclass
class EmbeddingResult:
    """向量化结果"""
    embeddings: List[List[float]]
    model: str
    dimension: int
    total_tokens: int = 0
    latency_ms: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "embeddings_count": len(self.embeddings),
            "model": self.model,
            "dimension": self.dimension,
            "total_tokens": self.total_tokens,
            "latency_ms": self.latency_ms,
            "metadata": self.metadata,
        }


class BaseEmbedder(ABC):
    """Embedding基类"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.model_name = self.config.get("model", "unknown")
        self.dimension = self.config.get("dimension", 1024)
    
    @abstractmethod
    async def embed_texts(self, texts: List[str]) -> EmbeddingResult:
        """批量文本向量化"""
        pass
    
    @abstractmethod
    async def embed_single(self, text: str) -> List[float]:
        """单个文本向量化"""
        pass
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return {
            "model": self.model_name,
            "dimension": self.dimension,
            "provider": self.__class__.__name__.replace("Embedder", ""),
        }
    
    @staticmethod
    def _measure_latency(start_time: float) -> int:
        """计算延迟"""
        return int((time.time() - start_time) * 1000)
