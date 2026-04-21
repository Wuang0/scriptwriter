#!/usr/bin/env python
"""角色剧本自动生成模块测试脚本"""
import asyncio
import json
from dotenv import load_dotenv

load_dotenv()

from app.core.state import (
    get_initial_state,
    create_script_config,
    create_script_role_config,
)
from app.core.agents import ScriptAgent


async def test_basic_script():
    """测试基础剧本生成"""
    print("=" * 60)
    print("测试1: 基础剧本生成（默认配置）")
    print("=" * 60)
    
    worldview_content = {
        "title": "迷雾山庄的复仇",
        "era_background": "1930年代民国时期",
        "location_description": "郊外古老庄园",
        "atmosphere": "阴森恐怖",
        "core_conflict": "庄园主人神秘死亡",
    }
    
    characters_content = {
        "characters": [
            {
                "name": "林管家",
                "function": "凶手",
                "secret": "林家后裔",
                "motivation": "为家族复仇",
            },
            {
                "name": "赵探长",
                "function": "侦探",
            },
            {
                "name": "张医生",
                "function": "证人",
            },
        ]
    }
    
    trick_content = {
        "murder_method": "利用暖气系统注入一氧化碳",
        "mystery_core": "核心在于一氧化碳的物理特性",
        "timeline": [
            {"time": "20:00", "event": "送餐"},
            {"time": "21:00", "event": "启动暖气"},
            {"time": "23:00", "event": "发现尸体"},
        ],
    }
    
    clues_content = {
        "surface_clues": {
            "public": ["暖气管道痕迹"],
            "private": {"林管家": ["手帕化学气味"]},
        },
        "deep_clues": {
            "public": ["指甲炭灰"],
            "private": {"林管家": ["锅炉房"]},
        },
    }
    
    state = get_initial_state(prompt="一个庄园密室杀人案件")
    state["worldview"]["draft"] = worldview_content
    state["characters"]["draft"] = characters_content
    state["trick"]["draft"] = trick_content
    state["clues"]["draft"] = clues_content
    
    agent = ScriptAgent()
    result = await agent.invoke(state)
    
    print("\n生成结果（部分展示）:")
    print("-" * 40)
    draft = result.get("script", {}).get("draft")
    if draft:
        if isinstance(draft, dict):
            print(f"游戏标题: {draft.get('game_info', {}).get('title', 'N/A')}")
            if "individual_scripts" in draft:
                print(f"\n角色剧本数量: {len(draft['individual_scripts'])}")
                for name, script_data in draft["individual_scripts"].items():
                    print(f"\n角色: {name}")
                    first_person = script_data.get("first_person_script", "")
                    print(f"第一人称剧本预览（前200字）: {first_person[:200]}...")
            else:
                print("无individual_scripts字段")
        else:
            print(draft[:500])
    else:
        print("无结果")
    print()
    
    return result


async def test_individual_scripts():
    """测试角色剧本生成"""
    print("=" * 60)
    print("测试2: 角色剧本生成（自定义配置）")
    print("=" * 60)
    
    script_config = create_script_config(
        generate_individual_scripts=True,
        role_configs=[
            create_script_role_config("林管家"),
            create_script_role_config("赵探长"),
            create_script_role_config("张医生"),
        ],
        include_timeline=True,
        include_story_background=True,
        include_game_rules=True,
        special_requirements="每个角色的第一人称剧本需要包含详细心理活动",
    )
    
    print("\n输入配置:")
    print("-" * 40)
    print(json.dumps(script_config, ensure_ascii=False, indent=2))
    print()
    
    worldview_content = {
        "title": "迷雾山庄的复仇",
        "era_background": "1930年代民国时期",
        "location_description": "郊外古老庄园",
        "atmosphere": "阴森恐怖",
        "core_conflict": "庄园主人神秘死亡",
    }
    
    characters_content = {
        "characters": [
            {
                "name": "林管家",
                "function": "凶手",
                "secret": "林家后裔，家族曾被庄园主人陷害",
                "motivation": "为家族复仇",
            },
            {
                "name": "赵探长",
                "function": "侦探",
                "secret": "暗中调查林家旧案",
            },
            {
                "name": "张医生",
                "function": "证人",
                "secret": "曾收到过庄园主人的威胁信",
            },
        ]
    }
    
    trick_content = {
        "murder_method": "利用暖气系统注入一氧化碳杀人",
        "mystery_core": "核心在于利用一氧化碳的物理特性制造不在场证明",
        "key_clues": ["暖气管道痕迹", "指甲炭灰"],
        "timeline": [
            {"time": "20:00", "event": "送餐"},
            {"time": "21:00", "event": "启动暖气系统"},
            {"time": "23:00", "event": "发现尸体"},
        ],
    }
    
    clues_content = {
        "surface_clues": {
            "public": ["暖气管道有明显改装痕迹", "死者面部呈粉红色"],
            "private": {
                "林管家": ["手帕有化学溶剂气味", "案发前检查锅炉房"]
            },
        },
        "deep_clues": {
            "public": ["指甲缝有炭灰", "暖气系统被调至最高"],
            "private": {
                "林管家": ["地下室有化学溶剂桶", "曾独自前往锅炉房"]
            },
        },
        "core_clues": {
            "public": ["血液一氧化碳浓度极高"],
            "private": {
                "林管家": ["口袋有配方笔记"]
            },
        },
    }
    
    state = get_initial_state(
        prompt="一个庄园密室杀人案件",
        script_config=script_config,
    )
    state["worldview"]["draft"] = worldview_content
    state["characters"]["draft"] = characters_content
    state["trick"]["draft"] = trick_content
    state["clues"]["draft"] = clues_content
    
    agent = ScriptAgent()
    result = await agent.invoke(state)
    
    print("\n生成结果（部分展示）:")
    print("-" * 40)
    draft = result.get("script", {}).get("draft")
    if draft:
        if isinstance(draft, dict):
            print(f"游戏标题: {draft.get('game_info', {}).get('title', 'N/A')}")
            if "individual_scripts" in draft:
                print(f"\n角色剧本数量: {len(draft['individual_scripts'])}")
                for name, script_data in draft["individual_scripts"].items():
                    print(f"\n{'='*40}")
                    print(f"角色: {name}")
                    first_person = script_data.get("first_person_script", "")
                    print(f"第一人称剧本（前300字）:\n{first_person[:300]}...")
                    print(f"\n秘密: {script_data.get('secrets', [])}")
                    print(f"目标: {script_data.get('objectives', [])}")
            else:
                print("无individual_scripts字段")
        else:
            print(draft[:500])
    else:
        print("无结果")
    print()
    
    return result


async def main():
    """主测试函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="角色剧本自动生成模块测试")
    parser.add_argument("--test", "-t", choices=["basic", "individual", "all"], 
                        default="all", help="测试类型")
    
    args = parser.parse_args()
    
    print("\n" + "=" * 60)
    print("角色剧本自动生成模块测试")
    print("=" * 60 + "\n")
    
    if args.test in ["basic", "all"]:
        try:
            await test_basic_script()
        except Exception as e:
            print(f"基础测试失败: {e}\n")
            import traceback
            traceback.print_exc()
    
    if args.test in ["individual", "all"]:
        try:
            await test_individual_scripts()
        except Exception as e:
            print(f"角色剧本测试失败: {e}\n")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
