#!/usr/bin/env python
"""角色生成模块测试脚本"""
import asyncio
import json
from dotenv import load_dotenv

load_dotenv()

from app.core.state import (
    get_initial_state,
    create_character_config,
    create_worldview_config,
    RoleFunction,
)
from app.core.agents import CharacterAgent


async def test_simple_mode():
    """测试简单模式"""
    print("=" * 60)
    print("测试1: 简单模式（无角色配置）")
    print("=" * 60)
    
    worldview_content = {
        "title": "迷雾山庄的复仇",
        "era_background": "1930年代的民国时期，上海表面繁华却暗流涌动",
        "location_description": "一座位于郊外的古老庄园，常年被浓雾笼罩",
        "atmosphere": "阴森恐怖，充满悬疑",
        "core_conflict": "庄园主人神秘死亡，各方势力角逐",
    }
    
    state = get_initial_state(prompt="一个发生在庄园的密室杀人案件")
    state["worldview"]["draft"] = worldview_content
    
    agent = CharacterAgent()
    result = await agent.invoke(state)
    
    print("\n生成结果:")
    print("-" * 40)
    draft = result.get("characters", {}).get("draft")
    if draft:
        if isinstance(draft, dict):
            print(json.dumps(draft, ensure_ascii=False, indent=2))
        else:
            print(draft)
    else:
        print("无结果")
    print()
    
    return result


async def test_structured_mode():
    """测试结构化输入模式"""
    print("=" * 60)
    print("测试2: 结构化输入模式")
    print("=" * 60)
    
    character_config = create_character_config(
        player_count=5,
        role_distribution=[
            {
                "name": "林管家",
                "function": RoleFunction.KILLER.value,
                "secret": "他是二十年前被灭门的林家后裔",
                "motivation": "为家族复仇",
                "stance": "表面上效忠庄园主人，实则暗中策划复仇",
            },
            {
                "name": "赵探长",
                "function": RoleFunction.DETECTIVE.value,
                "secret": "他与被杀者有金钱纠纷",
            },
        ],
        special_requirements="需要有复杂的情感纠葛和利益冲突",
        relationship_complexity="非常复杂",
        generate_backstory=True,
    )
    
    print("\n输入配置:")
    print("-" * 40)
    print(json.dumps(character_config, ensure_ascii=False, indent=2))
    print()
    
    worldview_content = {
        "title": "迷雾山庄的复仇",
        "era_background": "1930年代的民国时期，上海表面繁华却暗流涌动",
        "location_description": "一座位于郊外的古老庄园，常年被浓雾笼罩",
        "atmosphere": "阴森恐怖，充满悬疑",
        "core_conflict": "庄园主人神秘死亡，各方势力角逐",
    }
    
    state = get_initial_state(
        prompt="一个发生在庄园的密室杀人案件",
        character_config=character_config,
    )
    state["worldview"]["draft"] = worldview_content
    
    agent = CharacterAgent()
    result = await agent.invoke(state)
    
    print("\n生成结果:")
    print("-" * 40)
    draft = result.get("characters", {}).get("draft")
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
    
    parser = argparse.ArgumentParser(description="角色生成模块测试")
    parser.add_argument("--test", "-t", choices=["simple", "structured", "all"], 
                        default="all", help="测试类型")
    
    args = parser.parse_args()
    
    print("\n" + "=" * 60)
    print("角色生成模块测试")
    print("=" * 60 + "\n")
    
    if args.test in ["simple", "all"]:
        try:
            await test_simple_mode()
        except Exception as e:
            print(f"简单模式测试失败: {e}\n")
            import traceback
            traceback.print_exc()
    
    if args.test in ["structured", "all"]:
        try:
            await test_structured_mode()
        except Exception as e:
            print(f"结构化模式测试失败: {e}\n")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
