#graph.py
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from .state import ScriptState, ProjectStage, get_next_stage
from .agents import (
    invoke_aether, invoke_persona, invoke_trick, invoke_clue,
    invoke_script, invoke_review, AgentFactory
)
from .logging import get_logger
from datetime import datetime

logger = get_logger("graph")


def process_human_feedback(state: ScriptState) -> dict:
    """处理人类反馈，更新状态"""
    current_stage = state.get("current_stage", ProjectStage.WORLDVIEW)
    stage_data = state.get(current_stage, {})
    feedback = stage_data.get("feedback", "")

    logger.info(f"处理{current_stage}阶段反馈: {feedback}")

    for stage_name in ["worldview", "characters", "trick", "clues", "script", "review"]:
        stage_item = state.get(stage_name, {})
        if isinstance(stage_item, dict):
            stage_feedback = stage_item.get("feedback", "")
            if stage_feedback and "GENERATE_SCRIPT" in str(stage_feedback).upper():
                logger.info(f"检测到GENERATE_SCRIPT指令，来自{stage_name}阶段，切换到script阶段")
                return {
                    "current_stage": ProjectStage.SCRIPT,
                    "script": {"draft": None, "final": None, "feedback": None},
                    "decision": "generate_script",
                    "updated_at": datetime.utcnow().isoformat()
                }

    if feedback and "REJECT" in feedback.upper():
        logger.info(f"{current_stage}被拒绝，重新生成...")
        return {
            current_stage: {"draft": None, "final": None, "feedback": None},
            "decision": "regenerate",
            "updated_at": datetime.utcnow().isoformat()
        }
    elif feedback and "ACCEPT" in feedback.upper():
        logger.info(f"{current_stage}被接受，继续到下一阶段")
        # 设置final版本（如果没有的话）
        draft_content = stage_data.get("draft", "")
        result = {
            "decision": "continue",
            "updated_at": datetime.utcnow().isoformat()
        }

        if draft_content and not stage_data.get("final"):
            result[current_stage] = {
                "draft": draft_content,
                "final": draft_content,
                "feedback": None
            }

        return result
    elif stage_data.get("final"):
        # 如果已经有final版本，直接继续
        logger.info(f"{current_stage}已设置final版本，继续到下一阶段")
        return {
            "decision": "continue",
            "updated_at": datetime.utcnow().isoformat()
        }
    else:
        # 默认情况：如果有draft内容但没有明确反馈，使用draft作为final
        draft_content = stage_data.get("draft", "")
        if draft_content:
            logger.info(f"使用{current_stage}的draft作为final版本，继续到下一阶段")
            return {
                current_stage: {
                    "draft": draft_content,
                    "final": draft_content,
                    "feedback": None
                },
                "decision": "continue",
                "updated_at": datetime.utcnow().isoformat()
            }
        else:
            logger.warning(f"{current_stage}没有找到有效内容，重新生成")
            return {
                "decision": "regenerate",
                "updated_at": datetime.utcnow().isoformat()
            }


def update_stage_and_continue(state: ScriptState) -> dict:
    """更新当前阶段并继续到下一阶段"""
    current_stage = state.get("current_stage", ProjectStage.WORLDVIEW)
    next_stage = get_next_stage(current_stage)

    logger.info(f"从{current_stage}阶段继续到{next_stage}阶段")

    return {
        "current_stage": next_stage,
        "updated_at": datetime.utcnow().isoformat()
    }


def get_current_stage_agent(state: ScriptState):
    """根据当前阶段获取对应的AI代理"""
    current_stage = state.get("current_stage", ProjectStage.WORLDVIEW)
    return AgentFactory.create_agent(current_stage)


async def invoke_current_agent(state: ScriptState) -> dict:
    """调用当前阶段的AI代理"""
    current_stage = state.get("current_stage", ProjectStage.WORLDVIEW)
    agent = get_current_stage_agent(state)

    logger.info(f"调用{current_stage}阶段的AI代理: {agent.name}")

    try:
        result = await agent.invoke(state)
        # 更新当前阶段和时间戳
        result["updated_at"] = datetime.utcnow().isoformat()
        return result
    except Exception as e:
        logger.error(f"AI代理调用失败: {e}")
        return {
            "error": f"AI代理调用失败: {str(e)}",
            "updated_at": datetime.utcnow().isoformat()
        }


# --- 条件路由函数 ---
def entry_router(state: ScriptState) -> str:
    """图的统一入口路由器，决定第一步做什么"""
    current_stage = state.get("current_stage", ProjectStage.WORLDVIEW)
    stage_data = state.get(current_stage, {})

    # 检查当前阶段是否有反馈
    if stage_data.get("feedback"):
        # 如果有反馈，需要处理反馈
        return "process_feedback_node"
    else:
        # 否则，调用对应阶段的AI代理
        return "invoke_agent_node"

def after_feedback_router(state: ScriptState) -> str:
    """处理完反馈后的路由器"""
    decision = state.get("decision", "")
    current_stage = state.get("current_stage", ProjectStage.WORLDVIEW)

    logger.info(f"正在进行路由决策，当前阶段: {current_stage}, 决策: '{decision}'")

    if decision == "regenerate":
        # 重新生成当前阶段
        return "invoke_agent_node"
    elif decision == "generate_script":
        # 直接调用剧本生成代理
        return "invoke_agent_node"
    elif decision == "continue":
        # 继续到下一阶段
        next_stage = get_next_stage(current_stage)
        if next_stage == ProjectStage.COMPLETED:
            # 所有问题完成，结束
            return "end_node"
        else:
            # 更新当前阶段并继续
            # 注意：我们不能直接修改state，需要在process_human_feedback中处理
            # 这里返回一个特殊的路由，让后续节点处理阶段更新
            return "update_stage_and_continue"
    else:
        # 未知决策，重新生成
        return "invoke_agent_node"

def after_agent_router(state: ScriptState) -> str:
    """AI代理调用后的路由器"""
    current_stage = state.get("current_stage", ProjectStage.WORLDVIEW)

    # 检查是否有错误
    if state.get("error"):
        logger.error(f"检测到错误: {state['error']}")
        return "error_node"

    # AI代理调用完成后，等待用户反馈
    return "end_node"


def error_handler(state: ScriptState) -> dict:
    """错误处理节点"""
    error_msg = state.get("error", "未知错误")
    logger.error(f"处理错误: {error_msg}")

    # 清除错误状态，准备重试
    return {
        "error": None,
        "decision": "regenerate",
        "updated_at": datetime.utcnow().isoformat()
    }


# 构建图
workflow = StateGraph(ScriptState)

# 添加节点
workflow.add_node("invoke_agent_node", invoke_current_agent)
workflow.add_node("process_feedback_node", process_human_feedback)
workflow.add_node("update_stage_and_continue", update_stage_and_continue)
workflow.add_node("error_node", error_handler)
workflow.add_node("end_node", lambda x: x)  # 结束节点

# 设置入口点
workflow.set_conditional_entry_point(
    entry_router,
    {
        "invoke_agent_node": "invoke_agent_node",
        "process_feedback_node": "process_feedback_node"
    }
)

# 添加边
# 1. AI代理调用后的路由
workflow.add_conditional_edges(
    "invoke_agent_node",
    after_agent_router,
    {
        "end_node": "end_node",
        "error_node": "error_node"
    }
)

# 2. 反馈处理后的路由
workflow.add_conditional_edges(
    "process_feedback_node",
    after_feedback_router,
    {
        "invoke_agent_node": "invoke_agent_node",
        "update_stage_and_continue": "update_stage_and_continue",
        "end_node": "end_node"
    }
)

# 3. 阶段更新后直接调用AI代理
workflow.add_edge("update_stage_and_continue", "invoke_agent_node")

# 4. 错误处理后的路由
workflow.add_edge("error_node", "invoke_agent_node")

# 5. 结束节点
workflow.add_edge("end_node", END)

# 编译图
app = workflow.compile()


# 工具函数
def get_graph_state_info(state: ScriptState) -> Dict[str, Any]:
    """获取图状态信息，用于调试和监控"""
    current_stage = state.get("current_stage", ProjectStage.WORLDVIEW)
    stage_data = state.get(current_stage, {})

    return {
        "current_stage": current_stage,
        "has_draft": bool(stage_data.get("draft")),
        "has_final": bool(stage_data.get("final")),
        "has_feedback": bool(stage_data.get("feedback")),
        "decision": state.get("decision"),
        "error": state.get("error"),
        "updated_at": state.get("updated_at")
    }


def reset_stage(state: ScriptState, stage: ProjectStage) -> dict:
    """重置指定阶段的状态"""
    return {
        stage: {"draft": None, "final": None, "feedback": None},
        "current_stage": stage,
        "decision": None,
        "error": None,
        "updated_at": datetime.utcnow().isoformat()
    }


# 可以生成一张图的可视化图片来检查逻辑
# from IPython.display import Image, display
# display(Image(app.get_graph().draw_png()))