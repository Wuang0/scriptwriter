"""
ETL流程基类
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import time
from pathlib import Path
import json

from ..models import (
    MysteryDataRecord,
    ETLPipelineResult,
)


class BasePipeline(ABC):
    """ETL流程基类"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = self.__class__.__name__

    @abstractmethod
    def execute(self, *args, **kwargs) -> ETLPipelineResult:
        """执行流程"""
        pass

    def calculate_quality_summary(
        self, records: List[MysteryDataRecord]
    ) -> Dict[str, Any]:
        """计算质量摘要"""
        if not records:
            return {}

        quality_scores = [r.quality_score for r in records]
        quality_levels = {}

        for record in records:
            level = record.quality_level.value if hasattr(record.quality_level, 'value') else record.quality_level
            quality_levels[level] = quality_levels.get(level, 0) + 1

        return {
            "quality_scores": quality_scores,
            "average_quality": sum(quality_scores) / len(quality_scores),
            "min_quality": min(quality_scores),
            "max_quality": max(quality_scores),
            "quality_levels": quality_levels,
        }

    def save_intermediate(
        self, records: List[MysteryDataRecord], stage: str, output_dir: str = "data/processed"
    ) -> None:
        """保存中间结果"""
        output_path = Path(output_dir) / stage
        output_path.mkdir(parents=True, exist_ok=True)

        output_file = output_path / f"{stage}_{int(time.time())}.json"

        data = {
            "stage": stage,
            "timestamp": time.time(),
            "count": len(records),
            "records": [r.to_dict() for r in records],
        }

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
