#!/usr/bin/env python
"""世界观生成模块测试脚本"""
import asyncio
import os
import json
from dotenv import load_dotenv

load_dotenv()

from app.core.state import (
    get_initial_state,
    create_worldview_config,
    EraType,
    LocationType,
    PlotStyle,
    DifficultyLevel,
)
from app.core.agents import WorldviewAgent, invoke_aether


async def test_simple_mode():
    """测试简单模式（仅prompt）"""
    print("=" * 60)
    print("测试1: 简单模式（仅prompt）")
    print("=" * 60)
    
    state = get_initial_state(
        prompt="一个发生在民国时期上海滩的密室杀人案件，涉及家族恩怨和商业阴谋",
    )
    
    agent = WorldviewAgent()
    result = await agent.invoke(state)
    
    print("\n生成结果:")
    print("-" * 40)
    draft = result.get("worldview", {}).get("draft")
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
    
    config = create_worldview_config(
        theme="连环凶案",
        era=EraType.REPUBLIC.value,
        era_detail="1930年代",
        location_type=LocationType.MANSION.value,
        location_name="迷雾山庄",
        plot_style=PlotStyle.SUSPENSE.value,
        difficulty=DifficultyLevel.HARD.value,
        player_count=6,
        special_elements=["密室", "不在场证明"],
        additional_requirements="希望有心理层面的博弈，凶手要有复杂的动机",
    )
    
    print("\n输入配置:")
    print("-" * 40)
    print(json.dumps(config, ensure_ascii=False, indent=2))
    print()
    
    state = get_initial_state(
        prompt="",
        worldview_config=config,
    )
    
    agent = WorldviewAgent()
    result = await agent.invoke(state)
    
    print("\n生成结果:")
    print("-" * 40)
    draft = result.get("worldview", {}).get("draft")
    if draft:
        if isinstance(draft, dict):
            print(json.dumps(draft, ensure_ascii=False, indent=2))
        else:
            print(draft)
    else:
        print("无结果")
    print()
    
    return result


async def test_backward_compatibility():
    """测试向后兼容性"""
    print("=" * 60)
    print("测试3: 向后兼容性测试（invoke_aether接口）")
    print("=" * 60)
    
    state = get_initial_state(
        prompt="一个发生在古代寺庙的神秘死亡事件",
    )
    
    result = await invoke_aether(state)
    
    print("\n生成结果:")
    print("-" * 40)
    draft = result.get("worldview", {}).get("draft")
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
    
    parser = argparse.ArgumentParser(description="世界观生成模块测试")
    parser.add_argument("--test", "-t", choices=["simple", "structured", "compat", "all"], 
                        default="all", help="测试类型")
    
    args = parser.parse_args()
    
    print("\n" + "=" * 60)
    print("世界观生成模块测试")
    print("=" * 60 + "\n")
    
    if args.test in ["simple", "all"]:
        try:
            await test_simple_mode()
        except Exception as e:
            print(f"简单模式测试失败: {e}\n")
    
    if args.test in ["structured", "all"]:
        try:
            await test_structured_mode()
        except Exception as e:
            print(f"结构化模式测试失败: {e}\n")
    
    if args.test in ["compat", "all"]:
        try:
            await test_backward_compatibility()
        except Exception as e:
            print(f"兼容性测试失败: {e}\n")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
