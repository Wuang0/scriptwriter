"""
数据提取器基类
"""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional, List, Dict, Any
import hashlib
import time

from ..models import (
    MysteryDataRecord,
    ExtractionResult,
    FileType,
    SourceMetadata,
    ProcessingStatus,
)


class BaseExtractor(ABC):
    """数据提取器基类"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.supported_extensions = self._get_supported_extensions()

    @abstractmethod
    def _get_supported_extensions(self) -> List[str]:
        """获取支持的文件扩展名列表"""
        pass

    @abstractmethod
    def _extract_content(self, file_path: str) -> ExtractionResult:
        """提取文件内容的具体实现"""
        pass

    def extract(self, file_path: str) -> ExtractionResult:
        """提取文件内容"""
        start_time = time.time()

        try:
            path = Path(file_path)
            if not path.exists():
                return ExtractionResult(
                    success=False,
                    source_file=file_path,
                    error_message=f"文件不存在: {file_path}",
                    extraction_time=time.time() - start_time,
                )

            if path.suffix.lower() not in self.supported_extensions:
                return ExtractionResult(
                    success=False,
                    source_file=file_path,
                    error_message=f"不支持的文件类型: {path.suffix}",
                    extraction_time=time.time() - start_time,
                )

            result = self._extract_content(file_path)
            result.extraction_time = time.time() - start_time
            self._enrich_metadata(result, file_path, path)

            return result

        except Exception as e:
            return ExtractionResult(
                success=False,
                source_file=file_path,
                error_message=f"提取失败: {str(e)}",
                extraction_time=time.time() - start_time,
            )

    def _enrich_metadata(
        self, result: ExtractionResult, file_path: str, path: Path
    ) -> None:
        """为记录添加元数据"""
        file_size = path.stat().st_size
        checksum = self._calculate_checksum(file_path)

        for record in result.records:
            if record.metadata.file_size is None:
                record.metadata.file_size = file_size
            if record.metadata.checksum is None:
                record.metadata.checksum = checksum

    def _calculate_checksum(self, file_path: str) -> str:
        """计算文件校验和"""
        md5_hash = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                md5_hash.update(chunk)
        return md5_hash.hexdigest()

    def extract_batch(self, file_paths: List[str]) -> List[ExtractionResult]:
        """批量提取文件"""
        results = []
        for file_path in file_paths:
            result = self.extract(file_path)
            results.append(result)
        return results

    def is_supported(self, file_path: str) -> bool:
        """检查文件是否支持"""
        path = Path(file_path)
        return path.suffix.lower() in self.supported_extensions
