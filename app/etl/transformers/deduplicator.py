"""
数据去重器
"""
import hashlib
from typing import List, Dict, Any, Optional, Set
from collections import defaultdict

try:
    from rapidfuzz import fuzz
    RAPIDFUZZ_AVAILABLE = True
except ImportError:
    RAPIDFUZZ_AVAILABLE = False

from .base_transformer import BaseTransformer
from ..models import (
    MysteryDataRecord,
    TransformationResult,
    ProcessingStatus,
)


class DataDeduplicator(BaseTransformer):
    """数据去重器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.exact_threshold = self.config.get("exact_threshold", 1.0)
        self.fuzzy_threshold = self.config.get("fuzzy_threshold", 0.85)
        self.use_content_similarity = self.config.get("use_content_similarity", True)
        self.use_title_similarity = self.config.get("use_title_similarity", True)
        self.check_by_data_type = self.config.get("check_by_data_type", True)

    def _transform(
        self, records: List[MysteryDataRecord]
    ) -> TransformationResult:
        """去重数据"""
        exact_deduped = self._exact_deduplicate(records)
        exact_removed = len(records) - len(exact_deduped)

        fuzzy_deduped = self._fuzzy_deduplicate(exact_deduped)
        fuzzy_removed = len(exact_deduped) - len(fuzzy_deduped)

        self.update_status(fuzzy_deduped, ProcessingStatus.DEDUPLICATED)

        return TransformationResult(
            success=True,
            input_records=len(records),
            output_records=len(fuzzy_deduped),
            output_record_list=fuzzy_deduped,
            removed_count=exact_removed + fuzzy_removed,
            transformations=["deduplication"],
            quality_report={
                "exact_duplicates_removed": exact_removed,
                "fuzzy_duplicates_removed": fuzzy_removed,
                "total_removed": exact_removed + fuzzy_removed,
                "deduplication_rate": (exact_removed + fuzzy_removed) / len(records) if records else 0,
            },
        )

    def _exact_deduplicate(
        self, records: List[MysteryDataRecord]
    ) -> List[MysteryDataRecord]:
        """精确去重"""
        seen: Set[str] = set()
        deduped = []

        for record in records:
            signature = self._generate_signature(record)

            if signature not in seen:
                seen.add(signature)
                deduped.append(record)

        return deduped

    def _fuzzy_deduplicate(
        self, records: List[MysteryDataRecord]
    ) -> List[MysteryDataRecord]:
        """模糊去重"""
        if not RAPIDFUZZ_AVAILABLE or self.fuzzy_threshold >= 1.0:
            return records

        groups = self._group_by_data_type(records)

        deduped = []
        removed_ids = set()

        for data_type, group_records in groups.items():
            group_deduped = self._deduplicate_group(group_records)
            for record in group_deduped:
                if record.id not in removed_ids:
                    deduped.append(record)

        return deduped

    def _group_by_data_type(
        self, records: List[MysteryDataRecord]
    ) -> Dict[str, List[MysteryDataRecord]]:
        """按数据类型分组"""
        groups = defaultdict(list)

        for record in records:
            key = record.data_type.value if self.check_by_data_type else "all"
            groups[key].append(record)

        return dict(groups)

    def _deduplicate_group(
        self, records: List[MysteryDataRecord]
    ) -> List[MysteryDataRecord]:
        """对一组记录进行去重"""
        if not records:
            return records

        sorted_records = sorted(records, key=lambda r: r.quality_score, reverse=True)

        deduped = []
        removed_ids = set()

        for i, record in enumerate(sorted_records):
            if record.id in removed_ids:
                continue

            deduped.append(record)

            for other_record in sorted_records[i + 1 :]:
                if other_record.id in removed_ids:
                    continue

                if self._is_similar(record, other_record):
                    removed_ids.add(other_record.id)

        return deduped

    def _is_similar(
        self, record1: MysteryDataRecord, record2: MysteryDataRecord
    ) -> bool:
        """判断两条记录是否相似"""
        title_similarity = 0
        if self.use_title_similarity and record1.title and record2.title:
            title_similarity = fuzz.ratio(record1.title, record2.title) / 100

        content_similarity = 0
        if self.use_content_similarity and record1.content and record2.content:
            content_similarity = (
                fuzz.partial_ratio(record1.content, record2.content) / 100
            )

        if self.use_title_similarity and self.use_content_similarity:
            overall_similarity = (title_similarity * 0.4 + content_similarity * 0.6)
        elif self.use_title_similarity:
            overall_similarity = title_similarity
        else:
            overall_similarity = content_similarity

        return overall_similarity >= self.fuzzy_threshold

    def _generate_signature(self, record: MysteryDataRecord) -> str:
        """生成记录的唯一签名"""
        content = f"{record.title}|{record.data_type.value}|{record.content[:100]}"
        return hashlib.md5(content.encode()).hexdigest()
