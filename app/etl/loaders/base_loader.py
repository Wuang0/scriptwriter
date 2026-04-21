"""
数据加载器基类
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pathlib import Path
import time
import hashlib

from ..models import (
    MysteryDataRecord,
    LoadResult,
)


class BaseLoader(ABC):
    """数据加载器基类"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.output_path = self.config.get("output_path", "data/output")

    @abstractmethod
    def _load(self, records: List[MysteryDataRecord]) -> LoadResult:
        """加载数据的具体实现"""
        pass

    def load(self, records: List[MysteryDataRecord]) -> LoadResult:
        """加载数据"""
        start_time = time.time()
        result = self._load(records)
        result.load_time = time.time() - start_time
        return result

    def _ensure_output_dir(self, path: str) -> Path:
        """确保输出目录存在"""
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        return output_path

    def generate_record_id(self, record: MysteryDataRecord) -> str:
        """生成记录ID"""
        content = f"{record.title}|{record.data_type.value}|{record.content[:50]}"
        return hashlib.md5(content.encode()).hexdigest()
