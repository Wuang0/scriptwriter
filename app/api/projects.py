#api/projects.py
from fastapi import APIRouter, HTTPException, Body
from typing import List

from app.models.project import Project, ProjectCreate, ProjectUpdate, ProjectResponse
from app.core.graph import app as langgraph_app # 导入 LangGraph 实例
from app.core.state import get_initial_state


router = APIRouter()
@router.post("/", response_model=ProjectResponse, status_code=201)
async def create_project(project_in: ProjectCreate):
    """创建新项目并运行第一步"""
    #1.初始化LangGraph状态
    initial_state = get_initial_state(project_in.initial_prompt)

    #2.运行LangGraph的第一步
    try:
        first_run_state = await langgraph_app.ainvoke(initial_state)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {e}")

    #3.创建Beanie文档实例
    new_project = Project(
        name=project_in.name,
        status="reviewing_worldview",
        graph_state=first_run_state
    )

    #4.插入数据库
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
async def list_projects():
    """列出所有项目"""
    projects = await Project.find_all().to_list()
    return [ProjectResponse(**project.to_response()) for project in projects]

@router.post("/{project_id}/feedback", response_model=ProjectResponse)
async def continue_project(project_id: str, update_data: ProjectUpdate = Body(...)):
    """提交反馈并继续图的执行"""
    project = await Project.find_one(Project.project_id == project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    #1.更新图状态
    current_state = project.graph_state

    # 确保状态结构完整
    if "worldview" not in current_state:
        current_state["worldview"] = {"draft": None, "final": None, "feedback": None}
    if "characters" not in current_state:
        current_state["characters"] = {"draft": None, "final": None, "feedback": None}

    # 将 feedback 更新到对应的 stage
    for stage, data in update_data.feedback.items():
        if stage in current_state:
            current_state[stage].update(data)
        else:
            current_state[stage] = data

    #2.运行LangGraph的下一步
    try:
        next_run_state = await langgraph_app.ainvoke(current_state)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {e}")

    #3.更新项目状态和图状态
    project.graph_state = next_run_state

    # 根据当前阶段更新项目状态
    if next_run_state.get("worldview", {}).get("final"):
        project.status = "reviewing_characters"
    elif next_run_state.get("characters", {}).get("final"):
        project.status = "completed"

    #4.保存更新到数据库
    await project.save()
    return ProjectResponse(**project.to_response())