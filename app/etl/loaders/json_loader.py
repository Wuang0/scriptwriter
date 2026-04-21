"""
JSON文件加载器
"""
import json
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime

from .base_loader import BaseLoader
from ..models import (
    MysteryDataRecord,
    LoadResult,
)


class JSONLoader(BaseLoader):
    """JSON文件加载器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.output_dir = self.config.get("output_dir", "data/output/json")
        self.split_by_type = self.config.get("split_by_type", True)
        self.indent = self.config.get("indent", 2)

        Path(self.output_dir).mkdir(parents=True, exist_ok=True)

    def _load(self, records: List[MysteryDataRecord]) -> LoadResult:
        """加载数据到JSON文件"""
        try:
            if self.split_by_type:
                return self._load_by_type(records)
            else:
                return self._load_single_file(records)

        except Exception as e:
            return LoadResult(
                success=False,
                loaded_count=0,
                failed_count=len(records),
                output_path=self.output_dir,
                error_message=str(e),
            )

    def _load_by_type(self, records: List[MysteryDataRecord]) -> LoadResult:
        """按数据类型分别保存"""
        grouped: Dict[str, List[MysteryDataRecord]] = {}

        for record in records:
            if not record.id:
                record.id = self.generate_record_id(record)

            type_key = record.data_type.value
            if type_key not in grouped:
                grouped[type_key] = []
            grouped[type_key].append(record)

        loaded_count = 0
        failed_count = 0
        output_files = []

        for data_type, type_records in grouped.items():
            try:
                file_path = Path(self.output_dir) / f"{data_type}.json"
                self._write_json_file(file_path, type_records)
                loaded_count += len(type_records)
                output_files.append(str(file_path))

            except Exception as e:
                failed_count += len(type_records)

        try:
            all_file_path = Path(self.output_dir) / "all_data.json"
            self._write_json_file(all_file_path, records)
            output_files.append(str(all_file_path))
        except Exception:
            pass

        return LoadResult(
            success=True,
            loaded_count=loaded_count,
            failed_count=failed_count,
            output_path="; ".join(output_files),
        )

    def _load_single_file(self, records: List[MysteryDataRecord]) -> LoadResult:
        """保存到单个文件"""
        file_path = Path(self.output_dir) / "mystery_data.json"

        try:
            self._write_json_file(file_path, records)

            return LoadResult(
                success=True,
                loaded_count=len(records),
                failed_count=0,
                output_path=str(file_path),
            )

        except Exception as e:
            return LoadResult(
                success=False,
                loaded_count=0,
                failed_count=len(records),
                output_path=str(file_path),
                error_message=str(e),
            )

    def _write_json_file(
        self, file_path: Path, records: List[MysteryDataRecord]
    ) -> None:
        """写入JSON文件"""
        data = {
            "generated_at": datetime.now().isoformat(),
            "total_count": len(records),
            "records": [self._record_to_dict(r) for r in records],
        }

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=self.indent)

    def _record_to_dict(self, record: MysteryDataRecord) -> Dict[str, Any]:
        """将记录转换为字典"""
        data = record.to_db_dict()

        for key in ["created_at", "updated_at", "processed_at"]:
            if data.get(key):
                if hasattr(data[key], "isoformat"):
                    data[key] = data[key].isoformat()

        if data.get("metadata") and hasattr(data["metadata"], "model_dump"):
            data["metadata"] = data["metadata"].model_dump()

        return data

    def export_for_search(self, records: List[MysteryDataRecord]) -> LoadResult:
        """导出适合全文搜索的格式"""
        file_path = Path(self.output_dir) / "search_index.json"

        try:
            search_data = {
                "generated_at": datetime.now().isoformat(),
                "documents": [],
            }

            for record in records:
                if not record.id:
                    record.id = self.generate_record_id(record)

                doc = {
                    "id": record.id,
                    "title": record.title,
                    "content": record.content,
                    "summary": record.summary,
                    "data_type": record.data_type.value,
                    "keywords": record.keywords,
                    "tags": record.tags,
                    "quality_score": record.quality_score,
                }
                search_data["documents"].append(doc)

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(search_data, f, ensure_ascii=False, indent=self.indent)

            return LoadResult(
                success=True,
                loaded_count=len(records),
                failed_count=0,
                output_path=str(file_path),
            )

        except Exception as e:
            return LoadResult(
                success=False,
                loaded_count=0,
                failed_count=len(records),
                output_path=str(file_path),
                error_message=str(e),
            )
