#main.py
from graph import app
from state import ScriptState
import json


def run_session():
    """运行一个完整的创作回话"""
    initial_prompt = input("请输入剧本杀的核心创意：")

    # 初始化状态
    inputs = {
        "initial_prompt": initial_prompt
    }

    print("\n--- [第1轮] 开始生成世界观 ---")
    # 启动图的执行，它会在 aether_node 执行后暂停
    worldview_state = app.invoke(inputs)
    
    worldview_draft = worldview_state['worldview']['draft']
    print("\n--- AI已生成世界观草稿 ---")
    print(worldview_draft)
    
    print("\n--- 请审核 ---")
    print("1. [直接接受] 请直接按 Enter")
    print("2. [修改后接受] 请输入你的修改意见")
    print("3. [拒绝并重写] 请输入 'REJECT'")
    
    feedback = input("> ")

    # 准备下一次调用的输入。
    # 我们需要传递完整的上一个状态，并添加反馈。
    # 这样 LangGraph 才能在旧状态的基础上进行更新。
    resume_inputs = worldview_state.copy()
    resume_inputs['worldview']['feedback'] = feedback or worldview_draft

    print("\n--- [第2轮] 处理反馈并继续创作 ---")

    final_state = app.invoke(resume_inputs, {"recursion_limit": 5})

    print("\n--- POC流程结束 ---")
    
    if final_state:
        if final_state.get('characters') and final_state['characters'].get('draft'):
            print("\n最终生成的角色:")
            print(final_state['characters']['draft'])
        else:
            print("\n流程结束，但未生成角色（可能因为被拒绝并重试）。最终状态：")
            print(json.dumps(final_state, indent=2, ensure_ascii=False))
    else:
        print("\n流程未返回最终状态。")

if __name__ == "__main__":
    run_session()