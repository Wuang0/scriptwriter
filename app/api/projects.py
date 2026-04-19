#api/projects.py
from fastapi import APIRouter, HTTPException, Body, Query
from typing import List, Optional
import uuid

from app.models.project import (
    Project, ProjectCreate, ProjectUpdate, ProjectResponse,
    ProjectStatusResponse, StageDataResponse, ProjectPreviewResponse
)
from app.core.graph import app as langgraph_app, get_graph_state_info, reset_stage
from app.core.state import get_initial_state, ProjectStage
from app.core.agents import AgentFactory


def get_stage_value(stage):
    """正确提取阶段值的helper函数"""
    if isinstance(stage, str):
        # 如果已经是字符串
        if '.' in stage:
            # 如果包含枚举类名（如"ProjectStage.WORLDVIEW"），只取最后部分
            return stage.split('.')[-1]
        return stage
    else:
        # 如果是枚举对象，直接获取其value
        if hasattr(stage, 'value'):
            return stage.value
        # 如果没有value属性，尝试转换为字符串再处理
        stage_str = str(stage)
        if '.' in stage_str:
            return stage_str.split('.')[-1]
        return stage_str


router = APIRouter()


@router.post("/", response_model=ProjectResponse, status_code=201)
async def create_project(project_in: ProjectCreate):
    """创建新项目并运行第一步"""
    # 1. 生成项目ID
    project_id = str(uuid.uuid4())

    # 2. 初始化LangGraph状态
    initial_state = get_initial_state(project_in.initial_prompt, project_id)

    # 3. 运行LangGraph的第一步
    try:
        first_run_state = await langgraph_app.ainvoke(initial_state)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")

    # 4. 创建Beanie文档实例
    current_stage = first_run_state.get('current_stage', 'worldview')
    stage_value = get_stage_value(current_stage)

    new_project = Project(
        name=project_in.name,
        initial_prompt=project_in.initial_prompt,
        status=f"reviewing_{stage_value}",
        graph_state=first_run_state
    )

    # 5. 插入数据库
    await new_project.insert()
    return ProjectResponse(**new_project.to_response())


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str):
    """根据项目ID获取项目"""
    project = await Project.find_one(Project.project_id == project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectResponse(**project.to_response())


@router.get("/", response_model=List[ProjectResponse])
async def list_projects(
    status: Optional[str] = Query(None, description="按状态筛选项目"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小")
):
    """列出所有项目，支持分页和筛选"""
    # 构建查询条件
    query_filter = {}
    if status:
        query_filter["status"] = status

    # 计算跳过的数量
    skip = (page - 1) * size

    # 查询项目
    projects = await Project.find(query_filter).skip(skip).limit(size).to_list()

    # 获取总数（用于分页信息）
    total = await Project.find(query_filter).count()

    return [ProjectResponse(**project.to_response()) for project in projects]


@router.post("/{project_id}/feedback", response_model=ProjectResponse)
async def submit_feedback(project_id: str, update_data: ProjectUpdate = Body(...)):
    """提交反馈并继续图的执行"""
    project = await Project.find_one(Project.project_id == project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # 1. 更新图状态
    current_state = project.graph_state.copy()

    # 确保状态结构完整
    stages = ["worldview", "characters", "trick", "clues", "script", "review"]
    for stage in stages:
        if stage not in current_state or not isinstance(current_state[stage], dict):
            current_state[stage] = {"draft": None, "final": None, "feedback": None}

    for stage, data in update_data.feedback.items():
        if stage in current_state:
            if isinstance(current_state[stage], dict) and isinstance(data, dict):
                for key, value in data.items():
                    if value is not None:
                        current_state[stage][key] = value
            else:
                current_state[stage] = data
        else:
            current_state[stage] = data

    # 2. 运行LangGraph的下一步
    try:
        next_run_state = await langgraph_app.ainvoke(current_state)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")

    # 3. 更新项目状态和图状态
    project.graph_state = next_run_state

    # 根据当前阶段更新项目状态
    current_stage = next_run_state.get("current_stage", "worldview")
    stage_value = get_stage_value(current_stage)

    if next_run_state.get("error"):
        project.status = f"error_{stage_value}"
    else:
        project.status = f"reviewing_{stage_value}"

    # 4. 保存更新到数据库
    await project.save()
    return ProjectResponse(**project.to_response())


@router.post("/{project_id}/regenerate", response_model=ProjectResponse)
async def regenerate_stage(project_id: str, stage: str = Body(..., embed=True)):
    """重新生成指定阶段的内容"""
    project = await Project.find_one(Project.project_id == project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # 验证阶段有效性
    try:
        target_stage = ProjectStage(stage)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid stage: {stage}")

    # 1. 重置指定阶段的状态
    current_state = project.graph_state.copy()
    reset_result = reset_stage(current_state, target_stage)
    current_state.update(reset_result)

    # 2. 运行LangGraph
    try:
        next_run_state = await langgraph_app.ainvoke(current_state)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")

    # 3. 更新项目状态
    project.graph_state = next_run_state

    current_stage = next_run_state.get('current_stage', 'worldview')
    stage_value = get_stage_value(current_stage)
    project.status = f"reviewing_{stage_value}"

    await project.save()
    return ProjectResponse(**project.to_response())


@router.get("/{project_id}/status", response_model=ProjectStatusResponse)
async def get_project_status(project_id: str):
    """获取项目的详细状态信息"""
    project = await Project.find_one(Project.project_id == project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # 获取图状态信息
    state_info = get_graph_state_info(project.graph_state)

    return ProjectStatusResponse(
        project_id=project_id,
        name=project.name,
        status=project.status,
        current_stage=state_info["current_stage"],
        has_draft=state_info["has_draft"],
        has_final=state_info["has_final"],
        has_feedback=state_info["has_feedback"],
        decision=state_info["decision"],
        error=state_info["error"],
        updated_at=state_info["updated_at"]
    )


@router.get("/{project_id}/preview", response_model=ProjectPreviewResponse)
async def get_project_preview(project_id: str, stage: Optional[str] = Query(None)):
    """获取项目的预览内容"""
    project = await Project.find_one(Project.project_id == project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    graph_state = project.graph_state

    # 如果指定了阶段，只返回该阶段的内容
    if stage:
        if stage not in graph_state:
            raise HTTPException(status_code=400, detail=f"Invalid stage: {stage}")

        stage_data = graph_state[stage]
        return ProjectPreviewResponse(
            stage=stage,
            draft=stage_data.get("draft"),
            final=stage_data.get("final"),
            feedback=stage_data.get("feedback")
        )

    # 否则返回所有阶段的内容
    return ProjectPreviewResponse()  # 返回空的预览，因为多阶段数据复杂


@router.delete("/{project_id}")
async def delete_project(project_id: str):
    """删除项目"""
    project = await Project.find_one(Project.project_id == project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    await project.delete()
    return {"message": "Project deleted successfully"}


@router.get("/agents/available", response_model=dict)
async def get_available_agents():
    """获取所有可用的AI代理信息"""
    agents = AgentFactory.get_all_agents()

    return {
        stage: {
            "name": agent.name,
            "stage": agent.stage
        }
        for stage, agent in agents.items()
    }