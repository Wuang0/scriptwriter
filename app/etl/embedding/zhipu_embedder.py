"""
智谱AI Embedding实现
支持 embedding-2 和 embedding-3 模型
支持直接API调用（无需zhipuai库）
"""
import os
import time
import httpx
from typing import List, Dict, Any, Optional
from .base_embedder import BaseEmbedder, EmbeddingResult


class ZhipuEmbedder(BaseEmbedder):
    """智谱AI Embedding"""
    
    MODEL_DIMENSIONS = {
        "embedding-2": 1024,
        "embedding-3": 2048,
    }
    
    API_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        self.api_key = self.config.get("api_key") or os.getenv("ZHIPUAI_API_KEY") or os.getenv("ZHIPU_API_KEY")
        if not self.api_key:
            raise ValueError("未找到智谱AI API密钥，请设置 ZHIPUAI_API_KEY 或 ZHIPU_API_KEY 环境变量")
        
        self.model_name = self.config.get("model", "embedding-3")
        self.dimension = self.MODEL_DIMENSIONS.get(self.model_name, 1024)
        
        self.batch_size = self.config.get("batch_size", 16)
        self.max_retries = self.config.get("max_retries", 3)
        self.retry_delay = self.config.get("retry_delay", 1.0)
        self.timeout = self.config.get("timeout", 60.0)
    
    async def embed_texts(self, texts: List[str]) -> EmbeddingResult:
        """批量文本向量化"""
        start_time = time.time()
        all_embeddings = []
        total_tokens = 0
        
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            batch_result = await self._embed_batch_with_retry(batch)
            all_embeddings.extend(batch_result["embeddings"])
            total_tokens += batch_result["tokens"]
        
        latency_ms = self._measure_latency(start_time)
        
        return EmbeddingResult(
            embeddings=all_embeddings,
            model=self.model_name,
            dimension=self.dimension,
            total_tokens=total_tokens,
            latency_ms=latency_ms,
            metadata={"batch_count": (len(texts) + self.batch_size - 1) // self.batch_size}
        )
    
    async def embed_single(self, text: str) -> List[float]:
        """单个文本向量化"""
        result = await self.embed_texts([text])
        return result.embeddings[0]
    
    async def _embed_batch_with_retry(self, texts: List[str]) -> Dict[str, Any]:
        """带重试的批量向量化"""
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                return await self._embed_batch(texts)
            except Exception as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    await self._async_sleep(self.retry_delay * (attempt + 1))
        
        raise RuntimeError(f"向量化失败，已重试{self.max_retries}次: {last_error}")
    
    async def _embed_batch(self, texts: List[str]) -> Dict[str, Any]:
        """单批次向量化 - 直接API调用"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        
        payload = {
            "model": self.model_name,
            "input": texts,
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.API_BASE_URL}/embeddings",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
        
        embeddings = [item["embedding"] for item in data["data"]]
        tokens = data.get("usage", {}).get("total_tokens", 0)
        
        return {
            "embeddings": embeddings,
            "tokens": tokens,
        }
    
    @staticmethod
    async def _async_sleep(seconds: float):
        """异步睡眠"""
        import asyncio
        await asyncio.sleep(seconds)
    
    def get_model_info(self) -> Dict[str, Any]:
        return {
            **super().get_model_info(),
            "provider": "zhipuai",
            "batch_size": self.batch_size,
        }
