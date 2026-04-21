"""
Embedding模块
支持多种API方式的文本向量化
"""
from .base_embedder import BaseEmbedder, EmbeddingResult
from .zhipu_embedder import ZhipuEmbedder
from .openai_embedder import OpenAIEmbedder
from .batch_embedder import BatchEmbedder, EmbeddingConfig, EmbeddingProvider

__all__ = [
    "BaseEmbedder",
    "EmbeddingResult",
    "ZhipuEmbedder",
    "OpenAIEmbedder",
    "BatchEmbedder",
    "EmbeddingConfig",
    "EmbeddingProvider",
]
