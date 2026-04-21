#!/usr/bin/env python
"""
运行ETL流程的主脚本
"""
import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.etl import ETLOrchestrator


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="运行悬疑推理数据ETL流程")

    parser.add_argument(
        "--files",
        "-f",
        nargs="+",
        help="要处理的文件路径列表",
    )
    parser.add_argument(
        "--input-dir",
        "-i",
        default="data/raw",
        help="输入目录路径",
    )
    parser.add_argument(
        "--output-dir",
        "-o",
        default="data/output",
        help="输出目录路径",
    )
    parser.add_argument(
        "--skip-collection",
        action="store_true",
        help="跳过数据采集阶段",
    )
    parser.add_argument(
        "--skip-cleaning",
        action="store_true",
        help="跳过数据清洗阶段",
    )
    parser.add_argument(
        "--skip-loading",
        action="store_true",
        help="跳过数据加载阶段",
    )

    return parser.parse_args()


def main():
    """主函数"""
    args = parse_args()

    print("=" * 60)
    print("悬疑推理数据ETL系统")
    print("=" * 60)

    config = {
        "input_dir": args.input_dir,
        "loader_config": {
            "output_dir": str(Path(args.output_dir) / "json"),
        },
    }

    orchestrator = ETLOrchestrator(config)

    result = orchestrator.execute(
        file_paths=args.files,
        skip_collection=args.skip_collection,
        skip_cleaning=args.skip_cleaning,
        skip_loading=args.skip_loading,
    )

    print("=" * 60)
    print("ETL流程执行完成")
    print("=" * 60)
    print(f"总处理数: {result.total_processed}")
    print(f"成功数: {result.success_count}")
    print(f"失败数: {result.failure_count}")
    print(f"总耗时: {result.total_time:.2f}秒")
    print(f"提取耗时: {result.extraction_time:.2f}秒")
    print(f"转换耗时: {result.transformation_time:.2f}秒")
    print(f"加载耗时: {result.load_time:.2f}秒")
    print(f"成功率: {result.get_success_rate()*100:.1f}%")

    if result.quality_summary:
        print("-" * 60)
        print("质量摘要:")
        avg_quality = result.get_average_quality()
        print(f"  平均质量分数: {avg_quality:.3f}")
        quality_levels = result.quality_summary.get("quality_levels", {})
        if quality_levels:
            print("  质量等级分布:")
            for level, count in quality_levels.items():
                print(f"    {level}: {count}")

    return 0 if result.success else 1


if __name__ == "__main__":
    sys.exit(main())
