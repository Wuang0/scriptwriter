"""
数据清洗流程
"""
from typing import List, Dict, Any, Optional
import time

from .base_pipeline import BasePipeline
from ..transformers import (
    DataValidator,
    DataCleaner,
    DataNormalizer,
    DataDeduplicator,
)
from ..models import (
    MysteryDataRecord,
    ETLPipelineResult,
)


class CleaningPipeline(BasePipeline):
    """数据清洗流程"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)

        self._init_transformers()

    def _init_transformers(self) -> None:
        """初始化转换器"""
        transformer_config = self.config.get("transformer_config", {})

        self.validator = DataValidator(transformer_config)
        self.cleaner = DataCleaner(transformer_config)
        self.normalizer = DataNormalizer(transformer_config)
        self.deduplicator = DataDeduplicator(transformer_config)

    def execute(
        self, records: List[MysteryDataRecord]
    ) -> ETLPipelineResult:
        """执行数据清洗"""
        start_time = time.time()

        try:
            if not records:
                return ETLPipelineResult(
                    success=True,
                    total_processed=0,
                    success_count=0,
                    failure_count=0,
                    total_time=0,
                    quality_summary={},
                )

            current_records = records
            total_input = len(records)
            error_messages = []

            validation_result = self.validator.transform(current_records)
            current_records = validation_result.output_record_list if validation_result.output_record_list else []

            self.save_intermediate(current_records, "validated")

            cleaning_result = self.cleaner.transform(current_records)
            current_records = cleaning_result.output_record_list if cleaning_result.output_record_list else current_records

            self.save_intermediate(current_records, "cleaned")

            normalization_result = self.normalizer.transform(current_records)
            current_records = normalization_result.output_record_list if normalization_result.output_record_list else current_records

            self.save_intermediate(current_records, "normalized")

            deduplication_result = self.deduplicator.transform(current_records)
            final_records = deduplication_result.output_record_list if deduplication_result.output_record_list else current_records

            self.save_intermediate(final_records, "deduplicated")

            cleaning_time = time.time() - start_time

            result = ETLPipelineResult(
                success=True,
                total_processed=total_input,
                success_count=len(final_records),
                failure_count=total_input - len(final_records),
                transformation_time=cleaning_time,
                total_time=cleaning_time,
                error_messages=error_messages,
                quality_summary={
                    **self.calculate_quality_summary(final_records),
                    "validation": {
                        "valid": validation_result.output_records,
                        "invalid": validation_result.removed_count,
                    },
                    "deduplication": {
                        "removed": deduplication_result.removed_count,
                        "rate": deduplication_result.get_removal_rate(),
                    },
                },
            )

            return result

        except Exception as e:
            return ETLPipelineResult(
                success=False,
                total_processed=len(records),
                success_count=0,
                failure_count=len(records),
                total_time=time.time() - start_time,
                error_messages=[str(e)],
            )

    def get_cleaned_records(self) -> List[MysteryDataRecord]:
        """获取已清洗的记录"""
        import json
        from pathlib import Path

        cleaned_dir = Path("data/processed/deduplicated")
        if not cleaned_dir.exists():
            for stage in ["cleaned", "normalized"]:
                stage_dir = Path("data/processed") / stage
                if stage_dir.exists():
                    files = sorted(stage_dir.glob(f"{stage}_*.json"), reverse=True)
                    if files:
                        with open(files[0], "r", encoding="utf-8") as f:
                            data = json.load(f)
                        return [MysteryDataRecord(**r) for r in data.get("records", [])]
            return []

        files = sorted(cleaned_dir.glob("deduplicated_*.json"), reverse=True)
        if not files:
            return []

        with open(files[0], "r", encoding="utf-8") as f:
            data = json.load(f)

        return [MysteryDataRecord(**r) for r in data.get("records", [])]
