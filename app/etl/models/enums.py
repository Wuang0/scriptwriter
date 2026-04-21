"""
数据类型枚举定义
"""
from enum import Enum


class DataType(str, Enum):
    """悬疑推理数据类型枚举"""

    TRICK = "trick"
    POISON = "poison"
    FORENSIC = "forensic"

    @classmethod
    def get_display_name(cls, value: str) -> str:
        """获取显示名称"""
        display_names = {
            cls.TRICK.value: "经典诡计",
            cls.POISON.value: "毒物百科",
            cls.FORENSIC.value: "法医鉴定",
        }
        return display_names.get(value, value)


class FileType(str, Enum):
    """文件类型枚举"""

    PDF = "pdf"
    MARKDOWN = "md"
    TEXT = "txt"
    JSON = "json"


class ProcessingStatus(str, Enum):
    """处理状态枚举"""

    PENDING = "pending"
    EXTRACTED = "extracted"
    CLEANED = "cleaned"
    DEDUPLICATED = "deduplicated"
    LOADED = "loaded"
    FAILED = "failed"


class QualityLevel(str, Enum):
    """数据质量等级"""

    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"

    @classmethod
    def from_score(cls, score: float) -> "QualityLevel":
        """根据质量分数获取等级"""
        if score >= 0.9:
            return cls.EXCELLENT
        elif score >= 0.7:
            return cls.GOOD
        elif score >= 0.5:
            return cls.FAIR
        else:
            return cls.POOR
