#graph.py
from langgraph.graph import StateGraph, END
from .state import ScriptState
from .agents import invoke_aether, invoke_persona


#逻辑节点

def process_human_feedback(state: ScriptState) -> dict:
    """处理人类反馈，更新状态"""
    # 检查世界观的反馈
    worldview_feedback = state["worldview"].get("feedback", "")
    print(f"处理世界观反馈: {worldview_feedback}")

    if worldview_feedback and "REJECT" in worldview_feedback.upper():
        print("世界观被拒绝，重新调用Aether节点...")
        return {
            "worldview": {"draft": None, "final": None, "feedback": None},
            "decision": "regenerate"
        }
    elif worldview_feedback and "ACCEPT" in worldview_feedback.upper():
        print("世界观被接受，继续到角色生成")
        return {
            "decision": "continue"
        }
    elif state["worldview"].get("final"):
        # 如果已经有final版本，说明是被直接设置的，直接继续
        print("世界观已设置final版本，继续到角色生成")
        return {
            "decision": "continue"
        }
    else:
        # 默认情况：如果没有明确反馈，使用draft作为final
        draft_content = state["worldview"].get("draft", "")
        if draft_content:
            print("使用draft作为final版本，继续到角色生成")
            return {
                "worldview": {"final": draft_content},
                "decision": "continue"
            }
        else:
            print("没有找到有效内容，重新生成")
            return {
                "decision": "regenerate"
            }
    
# --- 条件路由函数 ---
def entry_router(state: ScriptState) -> str:
    """图的统一入口路由器，决定第一步做什么"""
    if state.get('worldview') and state['worldview'].get('feedback'):
        # 如果有反馈，说明不是第一次运行，应该去处理反馈
        return "process_feedback_node"
    else:
        # 否则，是初次运行，去生成世界观
        return "aether_node"

def after_feedback_router(state: ScriptState) -> str:
    """处理完反馈后的路由器"""
    print(f"--- 正在进行路由决策，Decision: '{state.get('decision')}' ---")
    if state.get("decision") == "regenerate":
        return "regenerate"
    else:
        return "continue"
    
#构建图
workflow = StateGraph(ScriptState)

# 添加节点
workflow.add_node("aether_node", invoke_aether)
workflow.add_node("persona_node", invoke_persona)
workflow.add_node("process_feedback_node", process_human_feedback)

#设置入口点
# 设置入口点为一个条件路由器
workflow.set_conditional_entry_point(
    entry_router,
    {
        "aether_node": "aether_node",
        "process_feedback_node": "process_feedback_node"
    }
)

#添加边
# 1. 生成世界观后，结束当前轮次，等待人类输入。
workflow.add_edge("aether_node", END)

# 2. 角色生成后，结束POC流程。
workflow.add_edge("persona_node", END)
#添加逻辑边
workflow.add_conditional_edges(
    "process_feedback_node",  # 起始节点
    after_feedback_router,       # 判断函数
    {
        # path_map: 将判断函数的返回值映射到下一个节点
        "regenerate": "aether_node", # 如果函数返回 'regenerate', 则跳回 aether_node
        "continue": "persona_node"   # 如果函数返回 'continue', 则跳到 persona_node
    }
)

#编译图
app = workflow.compile()

# 可以生成一张图的可视化图片来检查逻辑
#from IPython.display import Image, display
#display(Image(app.get_graph().draw_png()))