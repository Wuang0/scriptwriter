#agents.py
import os
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.chat_models import ChatZhipuAI

from .state import ScriptState

# 从环境变量加载API密钥
load_dotenv()

#初始化LLM
llm = ChatZhipuAI(
    model="glm-4",
    temperature=0.7,
    api_key=os.environ.get("ZHIPU_API_KEY")
)

async def invoke_aether(state: ScriptState) -> dict:
    """节点：调用世界观架构师(Aether)"""
    print("正在调用世界观架构师(Aether)...")

    prompt = ChatPromptTemplate.from_template(
        """你是一位顶级的剧本杀世界观架构师。
请根据以下核心创意，构建一个引人入胜的剧本杀世界观背景。
要求：
1. 设定详细的时代背景和地点（如：赛博朋克2077年的重庆，或民国时期的上海滩）。
2. 描述核心冲突或诡异的氛围。
3. 包含300字左右的描述。

核心创意: {prompt}"""
    )
    
    chain = prompt | llm
    print(f"initial_prompt: {state.get('initial_prompt')}")
    result = chain.invoke({"prompt": state["initial_prompt"]})

    # 返回生成的世界观描述,更新draft
    return {
        "worldview": {
            "draft": result.content,
            "final": None,
            "feedback": None
        }
    }

async def invoke_persona(state: ScriptState) -> dict:
    """节点：调用角色塑造师(Persona)"""
    print("正在调用角色塑造师(Persona)...")

    worldview_content = state["worldview"].get("final") or state["worldview"].get("draft")
    prompt = ChatPromptTemplate.from_template(
        """你是一位富有想象力的剧本杀角色塑造师。
请根据以下确定的世界观，创造 4 个角色。

要求：
1. 每个角色包含：姓名、年龄、职业、性格关键词、一句话秘密。
2. 角色之间必须有错综复杂的关系（如：情侣、仇敌、合伙人）。
3. 输出格式清晰。

世界观背景: 
{worldview}"""
    )

    chain = prompt | llm
    result = chain.invoke({"worldview": worldview_content})

    return{
        "characters": {
            "draft": result.content,
            "final": None,
            "feedback": None
        }
    }