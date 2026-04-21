"""
核心数据模型定义
"""
from datetime import datetime
from typing import Optional, List, Any, Dict

from pydantic import BaseModel, Field, field_validator

from .enums import DataType, FileType, ProcessingStatus, QualityLevel


class SourceMetadata(BaseModel):
    """数据源元数据"""

    source_file: str = Field(description="源文件路径")
    file_type: FileType = Field(description="文件类型")
    extracted_at: datetime = Field(default_factory=datetime.now, description="提取时间")
    file_size: Optional[int] = Field(default=None, description="文件大小(字节)")
    page_num: Optional[int] = Field(default=None, description="PDF页码")
    checksum: Optional[str] = Field(default=None, description="文件校验和")

    class Config:
        use_enum_values = True


class MysteryDataRecord(BaseModel):
    """悬疑推理数据记录"""

    id: Optional[str] = Field(default=None, description="记录唯一标识")
    title: str = Field(min_length=1, max_length=500, description="标题")
    content: str = Field(min_length=1, description="内容")
    summary: Optional[str] = Field(default=None, description="摘要")
    data_type: DataType = Field(description="数据类型")
    keywords: List[str] = Field(default_factory=list, description="关键词列表")
    tags: List[str] = Field(default_factory=list, description="标签列表")

    metadata: SourceMetadata = Field(description="源数据元信息")

    quality_score: float = Field(
        default=1.0, ge=0.0, le=1.0, description="质量分数(0-1)"
    )
    quality_level: Optional[QualityLevel] = Field(default=None, description="质量等级")

    embedding: Optional[List[float]] = Field(default=None, description="向量嵌入(预留)")
    extra_fields: Dict[str, Any] = Field(default_factory=dict, description="额外字段")

    status: ProcessingStatus = Field(default=ProcessingStatus.PENDING, description="处理状态")
    processed_at: Optional[datetime] = Field(default=None, description="处理完成时间")
    error_message: Optional[str] = Field(default=None, description="错误信息")

    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")

    @field_validator("quality_level", mode="before")
    @classmethod
    def calculate_quality_level(cls, v: Optional[QualityLevel], info) -> QualityLevel:
        """根据质量分数自动计算质量等级"""
        if v is not None:
            return v
        score = info.data.get("quality_score", 1.0)
        return QualityLevel.from_score(score)

    @field_validator("keywords")
    @classmethod
    def normalize_keywords(cls, v: List[str]) -> List[str]:
        """标准化关键词"""
        return [k.strip().lower() for k in v if k.strip()]

    def get_content_length(self) -> int:
        """获取内容长度"""
        return len(self.content)

    def get_display_title(self) -> str:
        """获取显示标题"""
        return self.title or f"未命名记录 ({self.id})"

    def is_valid_quality(self, min_score: float = 0.5) -> bool:
        """检查质量是否达标"""
        return self.quality_score >= min_score

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return self.model_dump(mode="json")

    def to_db_dict(self) -> Dict[str, Any]:
        """转换为数据库字典"""
        data = self.to_dict()
        if isinstance(data.get("data_type"), DataType):
            data["data_type"] = data["data_type"].value
        if isinstance(data.get("metadata", {}).get("file_type"), FileType):
            data["metadata"]["file_type"] = data["metadata"]["file_type"].value
        if isinstance(data.get("status"), ProcessingStatus):
            data["status"] = data["status"].value
        if isinstance(data.get("quality_level"), QualityLevel):
            data["quality_level"] = data["quality_level"].value
        return data


class ExtractionResult(BaseModel):
    """数据提取结果"""

    success: bool = Field(description="是否成功")
    records: List[MysteryDataRecord] = Field(default_factory=list, description="提取的记录")
    source_file: str = Field(description="源文件路径")
    error_message: Optional[str] = Field(default=None, description="错误信息")
    extraction_time: float = Field(default=0.0, description="提取耗时(秒)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="额外元数据")

    def add_record(self, record: MysteryDataRecord) -> None:
        """添加记录"""
        self.records.append(record)

    def get_record_count(self) -> int:
        """获取记录数量"""
        return len(self.records)


class TransformationResult(BaseModel):
    """数据转换结果"""

    success: bool = Field(description="是否成功")
    input_records: int = Field(description="输入记录数")
    output_records: int = Field(description="输出记录数")
    output_record_list: List[MysteryDataRecord] = Field(default_factory=list, description="输出记录列表")
    removed_count: int = Field(default=0, description="移除记录数")
    error_count: int = Field(default=0, description="错误记录数")
    transformations: List[str] = Field(default_factory=list, description="应用的转换")
    transformation_time: float = Field(default=0.0, description="转换耗时(秒)")
    quality_report: Dict[str, Any] = Field(default_factory=dict, description="质量报告")

    def get_removal_rate(self) -> float:
        """获取移除率"""
        if self.input_records == 0:
            return 0.0
        return self.removed_count / self.input_records


class LoadResult(BaseModel):
    """数据加载结果"""

    success: bool = Field(description="是否成功")
    loaded_count: int = Field(description="成功加载数")
    failed_count: int = Field(default=0, description="失败数")
    load_time: float = Field(default=0.0, description="加载耗时(秒)")
    output_path: str = Field(description="输出路径")
    error_message: Optional[str] = Field(default=None, description="错误信息")

    def get_total_count(self) -> int:
        """获取总数"""
        return self.loaded_count + self.failed_count


class ETLPipelineResult(BaseModel):
    """ETL流程结果"""

    success: bool = Field(description="是否成功")
    total_processed: int = Field(description="总处理数")
    success_count: int = Field(description="成功数")
    failure_count: int = Field(description="失败数")
    extraction_time: float = Field(default=0, description="提取耗时")
    transformation_time: float = Field(default=0, description="转换耗时")
    load_time: float = Field(default=0, description="加载耗时")
    total_time: float = Field(description="总耗时")
    error_messages: List[str] = Field(default_factory=list, description="错误信息列表")
    quality_summary: Dict[str, Any] = Field(default_factory=dict, description="质量摘要")

    def get_success_rate(self) -> float:
        """获取成功率"""
        if self.total_processed == 0:
            return 0.0
        return self.success_count / self.total_processed

    def get_average_quality(self) -> float:
        """获取平均质量分数"""
        quality_scores = self.quality_summary.get("quality_scores", [])
        if not quality_scores:
            return 0.0
        return sum(quality_scores) / len(quality_scores)
