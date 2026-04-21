"""
数据转换器基类
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import time

from ..models import (
    MysteryDataRecord,
    TransformationResult,
    ProcessingStatus,
)


class BaseTransformer(ABC):
    """数据转换器基类"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.enabled = self.config.get("enabled", True)

    @abstractmethod
    def _transform(
        self, records: List[MysteryDataRecord]
    ) -> TransformationResult:
        """转换数据的具体实现"""
        pass

    def transform(
        self, records: List[MysteryDataRecord]
    ) -> TransformationResult:
        """转换数据"""
        if not self.enabled:
            return TransformationResult(
                success=True,
                input_records=len(records),
                output_records=len(records),
                transformation_time=0,
                transformations=[],
            )

        start_time = time.time()
        result = self._transform(records)
        result.transformation_time = time.time() - start_time

        return result

    def update_status(
        self, records: List[MysteryDataRecord], status: ProcessingStatus
    ) -> None:
        """更新记录状态"""
        for record in records:
            record.status = status
