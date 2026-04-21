#!/usr/bin/env python
"""线索分层与分配模块测试脚本"""
import asyncio
import json
from dotenv import load_dotenv

load_dotenv()

from app.core.state import (
    get_initial_state,
    create_clue_config,
    ClueLayer,
)
from app.core.agents import ClueAgent


async def test_basic_clues():
    """测试基础线索生成"""
    print("=" * 60)
    print("测试1: 基础线索生成（默认配置）")
    print("=" * 60)
    
    trick_content = {
        "murder_method": "凶手利用庄园暖气系统注入一氧化碳",
        "mystery_core": "核心诡计在于利用一氧化碳的物理特性",
        "key_clues": [
            "暖气管道改装痕迹",
            "死者指甲炭灰",
            "林管家手帕化学气味",
        ],
        "red_herrings": [
            "野狗活动",
            "财务纠纷",
            "地下室斧头",
        ],
        "timeline": [
            {"time": "20:00", "event": "林管家送餐"},
            {"time": "21:00", "event": "启动暖气"},
            {"time": "23:00", "event": "发现尸体"},
        ],
        "motivation": "为家族复仇",
        "opportunity": "熟悉庄园系统",
        "cover_story": "一直在房间休息",
    }
    
    characters_content = {
        "characters": [
            {
                "name": "林管家",
                "function": "凶手",
                "secret": "林家后裔",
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
    
    worldview_content = {
        "title": "迷雾山庄的复仇",
        "era_background": "1930年代民国时期",
        "location_description": "郊外古老庄园",
        "atmosphere": "阴森恐怖",
        "core_conflict": "庄园主人神秘死亡",
    }
    
    state = get_initial_state(prompt="一个发生在庄园的密室杀人案件")
    state["worldview"]["draft"] = worldview_content
    state["characters"]["draft"] = characters_content
    state["trick"]["draft"] = trick_content
    
    agent = ClueAgent()
    result = await agent.invoke(state)
    
    print("\n生成结果:")
    print("-" * 40)
    draft = result.get("clues", {}).get("draft")
    if draft:
        if isinstance(draft, dict):
            print(json.dumps(draft, ensure_ascii=False, indent=2))
        else:
            print(draft)
    else:
        print("无结果")
    print()
    
    return result


async def test_layered_clues():
    """测试分层线索生成"""
    print("=" * 60)
    print("测试2: 分层线索生成（自定义配置）")
    print("=" * 60)
    
    clue_config = create_clue_config(
        clue_count=12,
        layer_distribution={
            "表层": 0.25,
            "深层": 0.5,
            "核心": 0.25,
        },
        special_requirements="确保林管家获得关键线索，但不过于明显",
        balance_control=True,
    )
    
    print("\n输入配置:")
    print("-" * 40)
    print(json.dumps(clue_config, ensure_ascii=False, indent=2))
    print()
    
    trick_content = {
        "murder_method": "林管家通过书房暗门和隐藏通道进入书房，在茶水中下毒",
        "mystery_core": "核心诡计在于双重机关：物理机关和时间机关",
        "key_clues": [
            "书房门锁内部磨损痕迹",
            "古董座钟钟摆调整",
            "茶杯毒药成分",
            "镜子后方杠杆装置",
        ],
        "red_herrings": [
            "窗户外部破坏痕迹",
            "财产纠纷传言",
            "奇怪声响",
        ],
        "timeline": [
            {"time": "22:00", "event": "林管家调整座钟"},
            {"time": "23:30", "event": "死者喝茶"},
            {"time": "03:00", "event": "座钟机关触发"},
            {"time": "08:00", "event": "发现尸体"},
        ],
        "motivation": "为家族复仇",
        "opportunity": "熟悉庄园建筑",
        "cover_story": "一直在房间休息",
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
            {
                "name": "王小姐",
                "function": "关键证人",
            },
        ]
    }
    
    worldview_content = {
        "title": "迷雾山庄的复仇",
        "era_background": "1930年代民国时期",
        "location_description": "郊外古老庄园",
        "atmosphere": "阴森恐怖",
        "core_conflict": "庄园主人神秘死亡",
    }
    
    state = get_initial_state(
        prompt="一个发生在庄园的密室杀人案件",
        clue_config=clue_config,
    )
    state["worldview"]["draft"] = worldview_content
    state["characters"]["draft"] = characters_content
    state["trick"]["draft"] = trick_content
    
    agent = ClueAgent()
    result = await agent.invoke(state)
    
    print("\n生成结果:")
    print("-" * 40)
    draft = result.get("clues", {}).get("draft")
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
    
    parser = argparse.ArgumentParser(description="线索分层与分配模块测试")
    parser.add_argument("--test", "-t", choices=["basic", "layered", "all"], 
                        default="all", help="测试类型")
    
    args = parser.parse_args()
    
    print("\n" + "=" * 60)
    print("线索分层与分配模块测试")
    print("=" * 60 + "\n")
    
    if args.test in ["basic", "all"]:
        try:
            await test_basic_clues()
        except Exception as e:
            print(f"基础测试失败: {e}\n")
            import traceback
            traceback.print_exc()
    
    if args.test in ["layered", "all"]:
        try:
            await test_layered_clues()
        except Exception as e:
            print(f"分层测试失败: {e}\n")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
