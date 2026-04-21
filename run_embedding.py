#!/usr/bin/env python
"""运行文本向量化"""
import asyncio
import json
import os
import argparse
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from app.etl.embedding import BatchEmbedder, EmbeddingConfig, EmbeddingProvider


async def run_embedding(
    input_file: str,
    output_file: str,
    provider: str = "zhipu",
    model: str = "embedding-3",
    api_key: str = None,
    base_url: str = None,
):
    input_path = Path(input_file)
    output_path = Path(output_file)
    
    if not input_path.exists():
        print(f"错误: 输入文件不存在 - {input_path}")
        return
    
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    records = data.get('records', [])
    print(f"加载 {len(records)} 条记录")
    
    config = EmbeddingConfig(
        provider=EmbeddingProvider(provider),
        model=model,
        dimension=2048 if model == "embedding-3" else 1024,
        batch_size=16,
        api_key=api_key,
        base_url=base_url,
    )
    
    embedder = BatchEmbedder(config)
    print(f"模型信息: {embedder.get_model_info()}")
    
    print("开始向量化...")
    result = await embedder.embed_json_file(
        input_path=input_path,
        output_path=output_path,
        text_field="content",
        include_title=True,
    )
    
    print(f"\n向量化完成:")
    print(f"  输入文件: {result['input_file']}")
    print(f"  输出文件: {result['output_file']}")
    print(f"  记录数量: {result['total_records']}")
    print(f"  耗时: {result['latency_ms']}ms")


def main():
    parser = argparse.ArgumentParser(description="文本向量化工具")
    parser.add_argument("--input", "-i", default="data/output/json/all_data.json", help="输入JSON文件路径")
    parser.add_argument("--output", "-o", default="data/output/json/all_data_embedded.json", help="输出JSON文件路径")
    parser.add_argument("--provider", "-p", default="zhipu", choices=["zhipu", "openai", "openai_compatible"], help="Embedding服务提供商")
    parser.add_argument("--model", "-m", default="embedding-3", help="Embedding模型名称")
    parser.add_argument("--api-key", "-k", help="API密钥 (或设置环境变量 ZHIPUAI_API_KEY / OPENAI_API_KEY)")
    parser.add_argument("--base-url", "-u", help="API基础URL (用于OpenAI兼容服务)")
    
    args = parser.parse_args()
    
    api_key = args.api_key
    if not api_key:
        if args.provider == "zhipu":
            api_key = os.getenv("ZHIPUAI_API_KEY") or os.getenv("ZHIPU_API_KEY")
        else:
            api_key = os.getenv("OPENAI_API_KEY") or os.getenv("EMBEDDING_API_KEY")
    
    if not api_key:
        print("错误: 未找到API密钥")
        print("请通过以下方式之一提供API密钥:")
        print(f"  1. 命令行参数: --api-key YOUR_KEY")
        if args.provider == "zhipu":
            print("  2. 环境变量: ZHIPUAI_API_KEY 或 ZHIPU_API_KEY")
        else:
            print("  2. 环境变量: OPENAI_API_KEY 或 EMBEDDING_API_KEY")
        return
    
    asyncio.run(run_embedding(
        input_file=args.input,
        output_file=args.output,
        provider=args.provider,
        model=args.model,
        api_key=api_key,
        base_url=args.base_url,
    ))


if __name__ == "__main__":
    main()
