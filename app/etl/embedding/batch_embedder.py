"""
批量向量化流程
支持对ETL数据进行批量向量化处理
"""
import json
import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass, field
from enum import Enum
import time

from .base_embedder import BaseEmbedder, EmbeddingResult
from .zhipu_embedder import ZhipuEmbedder
from .openai_embedder import OpenAIEmbedder


class EmbeddingProvider(str, Enum):
    """Embedding服务提供商"""
    ZHIPU = "zhipu"
    OPENAI = "openai"
    OPENAI_COMPATIBLE = "openai_compatible"


@dataclass
class EmbeddingConfig:
    """Embedding配置"""
    provider: EmbeddingProvider = EmbeddingProvider.ZHIPU
    model: str = "embedding-3"
    dimension: int = 1024
    batch_size: int = 16
    max_retries: int = 3
    retry_delay: float = 1.0
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "provider": self.provider.value,
            "model": self.model,
            "dimension": self.dimension,
            "batch_size": self.batch_size,
        }


class BatchEmbedder:
    """批量向量化处理器"""
    
    def __init__(self, config: EmbeddingConfig):
        self.config = config
        self.embedder = self._create_embedder()
    
    def _create_embedder(self) -> BaseEmbedder:
        """创建Embedder实例"""
        embedder_config = {
            "model": self.config.model,
            "dimension": self.config.dimension,
            "batch_size": self.config.batch_size,
            "max_retries": self.config.max_retries,
            "retry_delay": self.config.retry_delay,
            "api_key": self.config.api_key,
            "base_url": self.config.base_url,
        }
        
        if self.config.provider == EmbeddingProvider.ZHIPU:
            return ZhipuEmbedder(embedder_config)
        else:
            return OpenAIEmbedder(embedder_config)
    
    async def embed_texts(self, texts: List[str]) -> EmbeddingResult:
        """批量文本向量化"""
        return await self.embedder.embed_texts(texts)
    
    async def embed_single(self, text: str) -> List[float]:
        """单个文本向量化"""
        return await self.embedder.embed_single(text)
    
    async def embed_records(
        self,
        records: List[Dict[str, Any]],
        text_field: str = "content",
        include_title: bool = True,
    ) -> List[Dict[str, Any]]:
        """对记录进行向量化"""
        texts = []
        for record in records:
            text = record.get(text_field, "")
            if include_title and record.get("title"):
                text = f"{record['title']}\n{text}"
            texts.append(text)
        
        result = await self.embed_texts(texts)
        actual_dimension = len(result.embeddings[0]) if result.embeddings else self.config.dimension
        
        enriched_records = []
        for i, record in enumerate(records):
            enriched_record = {
                **record,
                "embedding": result.embeddings[i],
                "embedding_model": result.model,
                "embedding_dimension": actual_dimension,
            }
            enriched_records.append(enriched_record)
        
        return enriched_records
    
    async def embed_json_file(
        self,
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        text_field: str = "content",
        include_title: bool = True,
    ) -> Dict[str, Any]:
        """对JSON文件进行向量化"""
        input_path = Path(input_path)
        output_path = Path(output_path)
        
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        records = data.get('records', [])
        
        start_time = time.time()
        enriched_records = await self.embed_records(records, text_field, include_title)
        latency_ms = int((time.time() - start_time) * 1000)
        
        actual_dimension = enriched_records[0].get("embedding_dimension", self.config.dimension) if enriched_records else self.config.dimension
        
        output_data = {
            **data,
            'records': enriched_records,
            'embedding_info': {
                'model': self.config.model,
                'dimension': actual_dimension,
                'provider': self.config.provider.value,
                'total_records': len(enriched_records),
                'latency_ms': latency_ms,
            }
        }
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        return {
            "input_file": str(input_path),
            "output_file": str(output_path),
            "total_records": len(enriched_records),
            "latency_ms": latency_ms,
        }
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return self.embedder.get_model_info()


async def run_embedding(
    input_file: str,
    output_file: str,
    provider: str = "zhipu",
    model: str = "embedding-3",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
) -> Dict[str, Any]:
    """运行向量化任务"""
    config = EmbeddingConfig(
        provider=EmbeddingProvider(provider),
        model=model,
        api_key=api_key,
        base_url=base_url,
    )
    
    embedder = BatchEmbedder(config)
    return await embedder.embed_json_file(input_file, output_file)


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="文本向量化工具")
    parser.add_argument("--input", "-i", required=True, help="输入JSON文件路径")
    parser.add_argument("--output", "-o", required=True, help="输出JSON文件路径")
    parser.add_argument("--provider", "-p", default="zhipu", choices=["zhipu", "openai", "openai_compatible"], help="Embedding服务提供商")
    parser.add_argument("--model", "-m", default="embedding-3", help="Embedding模型名称")
    parser.add_argument("--api-key", "-k", help="API密钥")
    parser.add_argument("--base-url", "-u", help="API基础URL")
    
    args = parser.parse_args()
    
    result = asyncio.run(run_embedding(
        input_file=args.input,
        output_file=args.output,
        provider=args.provider,
        model=args.model,
        api_key=args.api_key,
        base_url=args.base_url,
    ))
    
    print(f"向量化完成:")
    print(f"  输入文件: {result['input_file']}")
    print(f"  输出文件: {result['output_file']}")
    print(f"  记录数量: {result['total_records']}")
    print(f"  耗时: {result['latency_ms']}ms")


if __name__ == "__main__":
    main()
