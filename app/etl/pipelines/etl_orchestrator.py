"""
ETL编排器 - 协调整个ETL流程
"""
from typing import List, Dict, Any, Optional
from pathlib import Path
import time
from datetime import datetime
import json
from collections import Counter

from .base_pipeline import BasePipeline
from .collection_pipeline import CollectionPipeline
from .cleaning_pipeline import CleaningPipeline
from ..loaders import JSONLoader
from ..models import (
    MysteryDataRecord,
    ETLPipelineResult,
    ProcessingStatus,
)


class ETLOrchestrator(BasePipeline):
    """ETL流程编排器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)

        self.collection_pipeline = CollectionPipeline(config)
        self.cleaning_pipeline = CleaningPipeline(config)

        loader_config = config.get("loader_config", {}) if config else {}
        self.json_loader = JSONLoader(loader_config)

    def execute(
        self,
        file_paths: Optional[List[str]] = None,
        skip_collection: bool = False,
        skip_cleaning: bool = False,
        skip_loading: bool = False,
    ) -> ETLPipelineResult:
        """执行完整ETL流程"""
        overall_start = time.time()

        try:
            records: List[MysteryDataRecord] = []
            error_messages: List[str] = []

            if not skip_collection:
                collection_result = self.collection_pipeline.execute(file_paths)

                if not collection_result.success:
                    return ETLPipelineResult(
                        success=False,
                        total_processed=0,
                        success_count=0,
                        failure_count=0,
                        total_time=time.time() - overall_start,
                        error_messages=collection_result.error_messages,
                    )

                records = self.collection_pipeline.get_extracted_records()
                extraction_time = collection_result.extraction_time
            else:
                records = self.collection_pipeline.get_extracted_records()
                extraction_time = 0

                if not records:
                    records = self.cleaning_pipeline.get_cleaned_records()
                    if not records:
                        return ETLPipelineResult(
                            success=False,
                            total_processed=0,
                            success_count=0,
                            failure_count=0,
                            total_time=time.time() - overall_start,
                            error_messages=["没有可用的数据记录"],
                        )

            if not skip_cleaning:
                cleaning_result = self.cleaning_pipeline.execute(records)

                if not cleaning_result.success:
                    return ETLPipelineResult(
                        success=False,
                        total_processed=len(records),
                        success_count=0,
                        failure_count=len(records),
                        extraction_time=extraction_time,
                        total_time=time.time() - overall_start,
                        error_messages=cleaning_result.error_messages,
                    )

                records = self.cleaning_pipeline.get_cleaned_records()
                transformation_time = cleaning_result.transformation_time
            else:
                transformation_time = 0

            if not skip_loading:
                for record in records:
                    record.status = ProcessingStatus.LOADED
                    record.processed_at = datetime.now()

                json_result = self.json_loader.load(records)

                search_result = self.json_loader.export_for_search(records)

                load_time = json_result.load_time
            else:
                load_time = 0

            total_time = time.time() - overall_start

            self._generate_final_report(records, total_time)

            result = ETLPipelineResult(
                success=True,
                total_processed=len(records),
                success_count=len(records),
                failure_count=0,
                extraction_time=extraction_time,
                transformation_time=transformation_time,
                load_time=load_time,
                total_time=total_time,
                error_messages=error_messages,
                quality_summary=self.calculate_quality_summary(records),
            )

            return result

        except Exception as e:
            return ETLPipelineResult(
                success=False,
                total_processed=len(records) if records else 0,
                success_count=0,
                failure_count=len(records) if records else 0,
                total_time=time.time() - overall_start,
                error_messages=[str(e)],
            )

    def _generate_final_report(
        self, records: List[MysteryDataRecord], total_time: float
    ) -> None:
        """生成最终报告"""
        report_dir = Path("data/output/reports")
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now().isoformat(),
            "total_time": total_time,
            "total_records": len(records),
            "data_type_distribution": dict(
                Counter([r.data_type.value for r in records])
            ),
            "quality_distribution": dict(
                Counter([r.quality_level.value for r in records])
            ),
            "average_quality_score": sum(r.quality_score for r in records) / len(records)
            if records else 0,
        }

        report_file = report_dir / f"etl_report_{int(time.time())}.json"

        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
