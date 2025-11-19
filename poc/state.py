#state.py
from typing import TypedDict, Dict, Optional, List

class StageData(TypedDict):
    """用于存储每个创作阶段的数据"""
    draft: Optional[str] #AI生成的草稿
    final: Optional[str] #作者确认或者修改后的最终版本
    feedback: Optional[str] #作者提供的反馈意见

class ScriptState(TypedDict):
    """定义整个图的共享状态"""
    initial_prompt: str 
    worldview: StageData
    characters: StageData
    #……其他创作阶段


    # 用于存储路由决策的临时变量
    decision: Optional[str] 
    current_step: str #当前创作阶段
    error: Optional[str] #错误信息