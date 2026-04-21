"""
数据标准化器
"""
import re
from typing import List, Dict, Any, Optional, Tuple

from .base_transformer import BaseTransformer
from ..models import (
    MysteryDataRecord,
    TransformationResult,
    ProcessingStatus,
)


class DataNormalizer(BaseTransformer):
    """数据标准化器"""

    TERM_MAP = {
        "氰化钾": "氰化钾(KCN)",
        "氰化钠": "氰化钠(NaCN)",
        "砒霜": "三氧化二砷(As2O3)",
        "农药": "杀虫剂",
        "尸检": "尸体检验",
        "尸检报告": "尸体检验报告",
        "死因": "死亡原因",
        "密室诡计": "密室",
        "不在场证明": "时间诡计",
    }

    UNIT_MAP = {
        "毫克": "mg",
        "微克": "μg",
        "克": "g",
        "千克": "kg",
        "毫升": "ml",
        "升": "L",
        "厘米": "cm",
        "米": "m",
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.normalize_terms = self.config.get("normalize_terms", True)
        self.normalize_units = self.config.get("normalize_units", True)
        self.lowercase_keywords = self.config.get("lowercase_keywords", True)

    def _transform(
        self, records: List[MysteryDataRecord]
    ) -> TransformationResult:
        """标准化数据"""
        normalized_records = []
        term_changes = 0
        unit_changes = 0

        for record in records:
            normalized_record, t_changes, u_changes = self._normalize_record(record)
            normalized_records.append(normalized_record)
            term_changes += t_changes
            unit_changes += u_changes

        self.update_status(normalized_records, ProcessingStatus.CLEANED)

        return TransformationResult(
            success=True,
            input_records=len(records),
            output_records=len(normalized_records),
            output_record_list=normalized_records,
            transformations=["normalization"],
            quality_report={
                "normalized_count": len(normalized_records),
                "term_changes": term_changes,
                "unit_changes": unit_changes,
            },
        )

    def _normalize_record(
        self, record: MysteryDataRecord
    ) -> Tuple[MysteryDataRecord, int, int]:
        """标准化单条记录"""
        term_changes = 0
        unit_changes = 0

        if self.normalize_terms:
            record.content, t_changes = self._normalize_terms(record.content)
            term_changes += t_changes

        if self.normalize_units:
            record.content, u_changes = self._normalize_units(record.content)
            unit_changes += u_changes

        if self.lowercase_keywords:
            record.keywords = [kw.lower().strip() for kw in record.keywords]

        record.keywords = list(set(record.keywords))

        if self.lowercase_keywords:
            record.tags = [tag.lower().strip() for tag in record.tags]
        record.tags = list(set(record.tags))

        return record, term_changes, unit_changes

    def _normalize_terms(self, text: str) -> Tuple[str, int]:
        """标准化术语"""
        changes = 0
        for old_term, new_term in self.TERM_MAP.items():
            count = text.count(old_term)
            if count > 0:
                text = text.replace(old_term, new_term)
                changes += count

        return text, changes

    def _normalize_units(self, text: str) -> Tuple[str, int]:
        """标准化单位"""
        changes = 0

        for cn_unit, en_unit in self.UNIT_MAP.items():
            pattern = rf'(\d+[\d,]*)\s*{re.escape(cn_unit)}'
            matches = re.findall(pattern, text)
            if matches:
                text = re.sub(pattern, rf'\1{en_unit}', text)
                changes += len(matches)

        return text, changes

    def add_term_mapping(self, old_term: str, new_term: str) -> None:
        """添加术语映射"""
        self.TERM_MAP[old_term] = new_term

    def add_unit_mapping(self, cn_unit: str, en_unit: str) -> None:
        """添加单位映射"""
        self.UNIT_MAP[cn_unit] = en_unit
