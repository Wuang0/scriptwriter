from beanie import Document, PydanticObjectId
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import uuid
from datetime import datetime


class Project(Document):
    id: PydanticObjectId = Field(default_factory=PydanticObjectId, alias="_id")
    project_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    initial_prompt: Optional[str] = None  # 添加初始创作提示字段，可选以保持向后兼容
    status: str  # e.g., "reviewing_worldview", "reviewing_characters", "completed"
    graph_state: Dict[str, Any]  # 直接存储LangGraph的state
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "projects"  # MongoDB 中的 collection 名称

    class Config:
        populate_by_name = True
        json_encoders = {
            PydanticObjectId: str,
            datetime: lambda v: v.isoformat() if v else None
        }

    def on_save(self):
        """保存前更新时间戳"""
        self.updated_at = datetime.utcnow()

    # 自定义序列化方法，用于API响应
    def to_response(self):
        return {
            "project_id": self.project_id,
            "name": self.name,
            "initial_prompt": self.initial_prompt,
            "description": self.initial_prompt,  # 添加description字段，与initial_prompt相同
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "graph_state": self.graph_state
        }

# Pydantic模型用于API数据校验
class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="项目名称")
    initial_prompt: str = Field(..., min_length=10, max_length=1000, description="初始创意提示")

class ProjectUpdate(BaseModel):
    feedback: Dict[str, Any] = Field(..., description="反馈数据，格式为 {stage: {feedback: string}}")

# API响应模型
class ProjectResponse(BaseModel):
    project_id: str
    name: str
    status: str
    graph_state: Dict[str, Any]

# 项目状态响应模型
class ProjectStatusResponse(BaseModel):
    project_id: str
    name: str
    status: str
    current_stage: str
    has_draft: bool
    has_final: bool
    has_feedback: bool
    decision: Optional[str]
    error: Optional[str]
    updated_at: Optional[str]

# 项目预览响应模型
class StageDataResponse(BaseModel):
    draft: Optional[str]
    final: Optional[str]
    feedback: Optional[str]

class ProjectPreviewResponse(BaseModel):
    stage: Optional[str] = None
    draft: Optional[str] = None
    final: Optional[str] = None
    feedback: Optional[str] = None

# 代理信息响应模型
class AgentInfoResponse(BaseModel):
    name: str
    stage: str