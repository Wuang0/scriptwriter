from beanie import Document, PydanticObjectId
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import uuid


class Project(Document):
    id: PydanticObjectId = Field(default_factory=PydanticObjectId, alias="_id")
    project_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    status: str  # e.g., "reviewing_worldview", "reviewing_characters", "completed"
    graph_state: Dict[str, Any]  # 直接存储LangGraph的state

    class Settings:
        name = "projects"  # MongoDB 中的 collection 名称

    class Config:
        populate_by_name = True
        json_encoders = {
            PydanticObjectId: str
        }

    # 自定义序列化方法，用于API响应
    def to_response(self):
        return {
            "project_id": self.project_id,
            "name": self.name,
            "status": self.status,
            "graph_state": self.graph_state
        }

# Pydantic模型用于API数据校验
class ProjectCreate(BaseModel):
    name: str
    initial_prompt: str

class ProjectUpdate(BaseModel):
    feedback: Dict[str, Any]

# API响应模型
class ProjectResponse(BaseModel):
    project_id: str
    name: str
    status: str
    graph_state: Dict[str, Any]