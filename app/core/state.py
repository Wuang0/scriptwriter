#state.py
from typing import TypedDict, Dict, Optional, List, Literal
from enum import Enum

class StageData(TypedDict):
    """用于存储每个创作阶段的数据"""
    draft: Optional[str]  # AI生成的草稿
    final: Optional[str]  # 作者确认或者修改后的最终版本
    feedback: Optional[str]  # 作者提供的反馈意见

class ProjectStage(str, Enum):
    """创作阶段枚举"""
    WORLDVIEW = "worldview"
    CHARACTERS = "characters"
    TRICK = "trick"
    CLUES = "clues"
    SCRIPT = "script"
    REVIEW = "review"
    COMPLETED = "completed"

class ScriptState(TypedDict, total=False):
    """定义整个图的共享状态"""
    # 基础信息
    project_id: Optional[str]
    initial_prompt: str

    # 各创作阶段数据
    worldview: StageData
    characters: StageData
    trick: StageData
    clues: StageData
    script: StageData
    review: StageData

    # 流程控制
    current_stage: Literal["worldview", "characters", "trick", "clues", "script", "review", "completed"]
    decision: Optional[str]  # 用于存储路由决策的临时变量
    error: Optional[str]  # 错误信息

    # 元数据
    created_at: Optional[str]
    updated_at: Optional[str]

def get_initial_state(prompt: str, project_id: Optional[str] = None) -> ScriptState:
    """创建初始状态，确保所有必需字段都被初始化"""
    from datetime import datetime

    return {
        "project_id": project_id,
        "initial_prompt": prompt,
        "worldview": {"draft": None, "final": None, "feedback": None},
        "characters": {"draft": None, "final": None, "feedback": None},
        "trick": {"draft": None, "final": None, "feedback": None},
        "clues": {"draft": None, "final": None, "feedback": None},
        "script": {"draft": None, "final": None, "feedback": None},
        "review": {"draft": None, "final": None, "feedback": None},
        "current_stage": ProjectStage.WORLDVIEW,
        "decision": None,
        "error": None,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }

def get_stage_order() -> List[ProjectStage]:
    """获取创作阶段的执行顺序"""
    return [
        ProjectStage.WORLDVIEW,
        ProjectStage.CHARACTERS,
        ProjectStage.TRICK,
        ProjectStage.CLUES,
        ProjectStage.SCRIPT,
        ProjectStage.REVIEW
    ]

def get_next_stage(current_stage: ProjectStage) -> Optional[ProjectStage]:
    """获取下一个创作阶段"""
    stages = get_stage_order()
    try:
        current_index = stages.index(current_stage)
        if current_index < len(stages) - 1:
            return stages[current_index + 1]
        return ProjectStage.COMPLETED
    except ValueError:
        return ProjectStage.WORLDVIEW