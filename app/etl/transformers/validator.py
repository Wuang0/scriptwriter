"""
数据验证器
"""
import re
from typing import List, Dict, Any, Optional

from .base_transformer import BaseTransformer
from ..models import (
    MysteryDataRecord,
    TransformationResult,
    ProcessingStatus,
)


class DataValidator(BaseTransformer):
    """数据验证器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.min_title_length = self.config.get("min_title_length", 5)
        self.min_content_length = self.config.get("min_content_length", 50)
        self.max_content_length = self.config.get("max_content_length", 50000)
        self.allowed_data_types = self.config.get("allowed_data_types", None)

    def _transform(
        self, records: List[MysteryDataRecord]
    ) -> TransformationResult:
        """验证数据"""
        valid_records = []
        invalid_records = []

        for record in records:
            validation_errors = self._validate_record(record)

            if validation_errors:
                record.error_message = "; ".join(validation_errors)
                record.quality_score = max(0, record.quality_score - 0.3)
                invalid_records.append(record)
            else:
                valid_records.append(record)

        self.update_status(valid_records, ProcessingStatus.EXTRACTED)

        return TransformationResult(
            success=True,
            input_records=len(records),
            output_records=len(valid_records),
            output_record_list=valid_records,
            removed_count=len(invalid_records),
            transformations=["validation"],
            quality_report={
                "valid_count": len(valid_records),
                "invalid_count": len(invalid_records),
                "invalid_reasons": self._summarize_errors(invalid_records),
            },
        )

    def _validate_record(self, record: MysteryDataRecord) -> List[str]:
        """验证单条记录"""
        errors = []

        if len(record.title) < self.min_title_length:
            errors.append(f"标题长度不足: {len(record.title)} < {self.min_title_length}")

        content_len = len(record.content)
        if content_len < self.min_content_length:
            errors.append(f"内容长度不足: {content_len} < {self.min_content_length}")
        elif content_len > self.max_content_length:
            errors.append(f"内容长度超限: {content_len} > {self.max_content_length}")

        if self.allowed_data_types:
            if record.data_type.value not in self.allowed_data_types:
                errors.append(f"不支持的数据类型: {record.data_type.value}")

        if not record.content.strip():
            errors.append("内容为空或全是空白字符")

        if not self._has_valid_content(record.content):
            errors.append("内容不包含有效文字")

        return errors

    def _has_valid_content(self, content: str) -> bool:
        """检查是否有有效内容"""
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', content))
        english_chars = len(re.findall(r'[a-zA-Z]{4,}', content))

        return chinese_chars >= 10 or english_chars >= 20

    def _summarize_errors(self, invalid_records: List[MysteryDataRecord]) -> Dict[str, int]:
        """汇总错误信息"""
        error_counts = {}

        for record in invalid_records:
            if record.error_message:
                for error in record.error_message.split(";"):
                    error = error.strip()
                    error_counts[error] = error_counts.get(error, 0) + 1

        return error_counts
