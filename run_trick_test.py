#!/usr/bin/env python
"""诡计生成模块测试脚本"""
import asyncio
import json
from dotenv import load_dotenv

load_dotenv()

from app.core.state import (
    get_initial_state,
    create_trick_config,
    TrickType,
)
from app.core.agents import TrickAgent


async def test_simple_mode():
    """测试简单模式（无RAG）"""
    print("=" * 60)
    print("测试1: 简单模式（无RAG）")
    print("=" * 60)
    
    worldview_content = {
        "title": "迷雾山庄的复仇",
        "era_background": "1930年代的民国时期，上海表面繁华却暗流涌动",
        "location_description": "一座位于郊外的古老庄园，常年被浓雾笼罩",
        "atmosphere": "阴森恐怖，充满悬疑",
        "core_conflict": "庄园主人神秘死亡，各方势力角逐",
    }
    
    characters_content = {
        "characters": [
            {
                "name": "林管家",
                "function": "凶手",
                "secret": "他是林家后裔",
            },
            {
                "name": "赵探长",
                "function": "侦探",
            },
        ]
    }
    
    state = get_initial_state(prompt="一个发生在庄园的密室杀人案件")
    state["worldview"]["draft"] = worldview_content
    state["characters"]["draft"] = characters_content
    
    agent = TrickAgent(use_rag=False)
    result = await agent.invoke(state)
    
    print("\n生成结果:")
    print("-" * 40)
    draft = result.get("trick", {}).get("draft")
    if draft:
        if isinstance(draft, dict):
            print(json.dumps(draft, ensure_ascii=False, indent=2))
        else:
            print(draft)
    else:
        print("无结果")
    print()
    
    return result


async def test_rag_mode():
    """测试RAG增强模式"""
    print("=" * 60)
    print("测试2: RAG增强模式")
    print("=" * 60)
    
    trick_config = create_trick_config(
        trick_type=TrickType.LOCKED_ROOM.value,
        difficulty="困难",
        use_rag=True,
        special_requirements="需要有创新的密室手法",
    )
    
    print("\n输入配置:")
    print("-" * 40)
    print(json.dumps(trick_config, ensure_ascii=False, indent=2))
    print()
    
    worldview_content = {
        "title": "迷雾山庄的复仇",
        "era_background": "1930年代的民国时期",
        "location_description": "一座位于郊外的古老庄园",
        "atmosphere": "阴森恐怖",
        "core_conflict": "庄园主人神秘死亡",
    }
    
    characters_content = {
        "characters": [
            {
                "name": "林管家",
                "function": "凶手",
                "secret": "他是林家后裔",
                "motivation": "为家族复仇",
            },
            {
                "name": "赵探长",
                "function": "侦探",
            },
        ]
    }
    
    state = get_initial_state(
        prompt="一个发生在庄园的密室杀人案件",
        trick_config=trick_config,
    )
    state["worldview"]["draft"] = worldview_content
    state["characters"]["draft"] = characters_content
    
    agent = TrickAgent(use_rag=True)
    result = await agent.invoke(state)
    
    print("\n生成结果:")
    print("-" * 40)
    draft = result.get("trick", {}).get("draft")
    if draft:
        if isinstance(draft, dict):
            print(json.dumps(draft, ensure_ascii=False, indent=2))
        else:
            print(draft)
    else:
        print("无结果")
    print()
    
    return result


async def main():
    """主测试函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="诡计生成模块测试")
    parser.add_argument("--test", "-t", choices=["simple", "rag", "all"], 
                        default="all", help="测试类型")
    
    args = parser.parse_args()
    
    print("\n" + "=" * 60)
    print("诡计生成模块测试")
    print("=" * 60 + "\n")
    
    if args.test in ["simple", "all"]:
        try:
            await test_simple_mode()
        except Exception as e:
            print(f"简单模式测试失败: {e}\n")
            import traceback
            traceback.print_exc()
    
    if args.test in ["rag", "all"]:
        try:
            await test_rag_mode()
        except Exception as e:
            print(f"RAG模式测试失败: {e}\n")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
