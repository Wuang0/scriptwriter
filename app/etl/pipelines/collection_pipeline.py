"""
数据采集流程
"""
from typing import List, Dict, Any, Optional
from pathlib import Path
import time

from .base_pipeline import BasePipeline
from ..extractors import (
    BaseExtractor,
    MarkdownExtractor,
    TextExtractor,
    PDFExtractor,
)
from ..models import (
    MysteryDataRecord,
    ETLPipelineResult,
)


class CollectionPipeline(BasePipeline):
    """数据采集流程"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.input_dir = self.config.get("input_dir", "data/raw")

        self.extractors: List[BaseExtractor] = []
        self._init_extractors()

    def _init_extractors(self) -> None:
        """初始化提取器"""
        extractor_config = self.config.get("extractor_config", {})

        self.markdown_extractor = MarkdownExtractor(extractor_config)
        self.text_extractor = TextExtractor(extractor_config)
        self.pdf_extractor = PDFExtractor(extractor_config)

        self.extractors = [
            self.markdown_extractor,
            self.text_extractor,
            self.pdf_extractor,
        ]

    def execute(
        self, file_paths: Optional[List[str]] = None
    ) -> ETLPipelineResult:
        """执行数据采集"""
        start_time = time.time()

        try:
            if file_paths is None:
                file_paths = self._scan_input_directory()

            if not file_paths:
                return ETLPipelineResult(
                    success=True,
                    total_processed=0,
                    success_count=0,
                    failure_count=0,
                    total_time=time.time() - start_time,
                    quality_summary={},
                )

            all_records = []
            success_count = 0
            failure_count = 0
            error_messages = []

            for file_path in file_paths:
                extractor = self._get_extractor_for_file(file_path)
                if extractor is None:
                    continue

                result = extractor.extract(file_path)

                if result.success:
                    all_records.extend(result.records)
                    success_count += result.get_record_count()
                else:
                    failure_count += 1
                    error_messages.append(f"{file_path}: {result.error_message}")

            extraction_time = time.time() - start_time

            if all_records:
                self.save_intermediate(all_records, "extracted")

            result = ETLPipelineResult(
                success=True,
                total_processed=len(file_paths),
                success_count=success_count,
                failure_count=failure_count,
                extraction_time=extraction_time,
                total_time=extraction_time,
                error_messages=error_messages,
                quality_summary=self.calculate_quality_summary(all_records),
            )

            return result

        except Exception as e:
            return ETLPipelineResult(
                success=False,
                total_processed=0,
                success_count=0,
                failure_count=0,
                total_time=time.time() - start_time,
                error_messages=[str(e)],
            )

    def _scan_input_directory(self) -> List[str]:
        """扫描输入目录"""
        input_path = Path(self.input_dir)

        if not input_path.exists():
            return []

        file_paths = []

        extensions = [".md", ".markdown", ".txt", ".text", ".pdf"]

        for ext in extensions:
            file_paths.extend(input_path.rglob(f"*{ext}"))

        return [str(fp) for fp in file_paths]

    def _get_extractor_for_file(self, file_path: str) -> Optional[BaseExtractor]:
        """根据文件类型获取对应的提取器"""
        path = Path(file_path)
        ext = path.suffix.lower()

        if ext in [".md", ".markdown"]:
            return self.markdown_extractor
        elif ext in [".txt", ".text"]:
            return self.text_extractor
        elif ext == ".pdf":
            return self.pdf_extractor
        else:
            return None

    def get_extracted_records(self) -> List[MysteryDataRecord]:
        """获取已提取的记录"""
        import json

        extracted_dir = Path("data/processed/extracted")
        if not extracted_dir.exists():
            return []

        files = sorted(extracted_dir.glob("extracted_*.json"), reverse=True)
        if not files:
            return []

        with open(files[0], "r", encoding="utf-8") as f:
            data = json.load(f)

        return [MysteryDataRecord(**r) for r in data.get("records", [])]
