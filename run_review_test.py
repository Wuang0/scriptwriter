#!/usr/bin/env python
"""逻辑审查与一致性校验模块测试脚本"""
import asyncio
import json
from dotenv import load_dotenv

load_dotenv()

from app.core.state import (
    get_initial_state,
    create_review_config,
    ReviewCheckType,
)
from app.core.agents import ReviewAgent


async def test_basic_review():
    """测试基础审查"""
    print("=" * 60)
    print("测试1: 基础审查（默认配置）")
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
        },
        "deep_clues": {
            "public": ["指甲炭灰"],
        },
    }
    
    script_content = {
        "game_info": {"title": "迷雾山庄的复仇"},
        "complete_timeline": [
            {"time": "20:00", "event": "送餐"},
            {"time": "21:00", "event": "启动暖气"},
            {"time": "23:00", "event": "发现尸体"},
        ],
    }
    
    state = get_initial_state(prompt="一个庄园密室杀人案件")
    state["worldview"]["draft"] = worldview_content
    state["characters"]["draft"] = characters_content
    state["trick"]["draft"] = trick_content
    state["clues"]["draft"] = clues_content
    state["script"]["draft"] = script_content
    
    agent = ReviewAgent()
    result = await agent.invoke(state)
    
    print("\n审查结果:")
    print("-" * 40)
    draft = result.get("review", {}).get("draft")
    if draft:
        if isinstance(draft, dict):
            if "logic_validation" in draft:
                print("【逻辑校验结果】")
                lv = draft["logic_validation"]
                for check_name, check_data in lv.items():
                    status = check_data.get("status", "unknown")
                    status_icon = "✓" if status == "pass" else ("⚠" if status == "warning" else "✗")
                    print(f"  {status_icon} {check_name}: {status}")
                    if check_data.get("issues") or check_data.get("paradoxes"):
                        issues = check_data.get("issues") or check_data.get("paradoxes") or []
                        for issue in issues[:2]:
                            print(f"      - {issue.get('description', issue.get('issue', 'N/A'))}")
            
            if "evaluation_scores" in draft:
                print("\n【评分结果】")
                scores = draft["evaluation_scores"]
                total = 0
                for name, data in scores.items():
                    score = data.get("score", 0)
                    max_score = data.get("max_score", 0)
                    total += score
                    print(f"  {name}: {score}/{max_score}")
                print(f"  总分: {total}/100")
            
            if "final_decision" in draft:
                print("\n【最终判定】")
                decision = draft["final_decision"]
                passed = decision.get("passed", False)
                print(f"  通过: {'是' if passed else '否'}")
                print(f"  理由: {decision.get('reason', 'N/A')}")
        else:
            print(draft[:500])
    else:
        print("无结果")
    print()
    
    return result


async def test_strict_review():
    """测试严格模式审查"""
    print("=" * 60)
    print("测试2: 严格模式审查")
    print("=" * 60)
    
    review_config = create_review_config(
        check_types=[
            ReviewCheckType.TIMELINE.value,
            ReviewCheckType.CHARACTER_BEHAVIOR.value,
            ReviewCheckType.EVIDENCE_CHAIN.value,
        ],
        strict_mode=True,
        check_timeline_paradox=True,
        check_causality_conflict=True,
        check_setting_conflict=True,
        check_evidence_chain=True,
        check_character_behavior=True,
        special_requirements="重点检查时间线是否自洽，证据链是否完整",
    )
    
    print("\n审查配置:")
    print("-" * 40)
    print(json.dumps(review_config, ensure_ascii=False, indent=2))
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
                "secret": "曾收到庄园主人的威胁信",
            },
        ]
    }
    
    trick_content = {
        "murder_method": "利用暖气系统注入一氧化碳杀人",
        "mystery_core": "核心在于利用一氧化碳的物理特性制造不在场证明",
        "key_clues": ["暖气管道痕迹", "指甲炭灰"],
        "timeline": [
            {"time": "20:00", "event": "林管家送餐"},
            {"time": "21:00", "event": "启动暖气系统"},
            {"time": "22:00", "event": "死者死亡"},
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
    
    script_content = {
        "game_info": {"title": "迷雾山庄的复仇"},
        "complete_timeline": [
            {"time": "20:00", "event": "林管家送餐", "witnesses": ["女仆"]},
            {"time": "21:00", "event": "启动暖气系统", "witnesses": []},
            {"time": "22:00", "event": "死者死亡", "witnesses": []},
            {"time": "23:00", "event": "发现尸体", "witnesses": ["林管家", "女仆"]},
        ],
    }
    
    state = get_initial_state(
        prompt="一个庄园密室杀人案件",
        review_config=review_config,
    )
    state["worldview"]["draft"] = worldview_content
    state["characters"]["draft"] = characters_content
    state["trick"]["draft"] = trick_content
    state["clues"]["draft"] = clues_content
    state["script"]["draft"] = script_content
    
    agent = ReviewAgent()
    result = await agent.invoke(state)
    
    print("\n审查结果:")
    print("-" * 40)
    draft = result.get("review", {}).get("draft")
    if draft:
        if isinstance(draft, dict):
            if "logic_validation" in draft:
                print("【逻辑校验结果】")
                lv = draft["logic_validation"]
                for check_name, check_data in lv.items():
                    status = check_data.get("status", "unknown")
                    status_icon = "✓" if status == "pass" else ("⚠" if status == "warning" else "✗")
                    print(f"\n  {status_icon} {check_name}: {status}")
                    print(f"      总结: {check_data.get('summary', 'N/A')}")
                    issues = check_data.get("issues") or check_data.get("paradoxes") or check_data.get("conflicts") or check_data.get("inconsistencies") or []
                    if issues:
                        print(f"      问题数: {len(issues)}")
                        for issue in issues[:3]:
                            severity = issue.get("severity", "unknown")
                            desc = issue.get("description") or issue.get("issue") or issue.get("conflict") or "N/A"
                            print(f"        [{severity}] {desc}")
            
            if "evaluation_scores" in draft:
                print("\n【评分结果】")
                scores = draft["evaluation_scores"]
                total = 0
                for name, data in scores.items():
                    score = data.get("score", 0)
                    max_score = data.get("max_score", 0)
                    total += score
                    print(f"  {name}: {score}/{max_score} - {data.get('comment', '')[:30]}...")
                print(f"  总分: {total}/100")
            
            if "final_decision" in draft:
                print("\n【最终判定】")
                decision = draft["final_decision"]
                passed = decision.get("passed", False)
                print(f"  通过: {'是' if passed else '否'}")
                print(f"  理由: {decision.get('reason', 'N/A')}")
                if decision.get("required_changes"):
                    print("  必须修改:")
                    for change in decision.get("required_changes", [])[:3]:
                        print(f"    - {change}")
        else:
            print(draft[:500])
    else:
        print("无结果")
    print()
    
    return result


async def main():
    """主测试函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="逻辑审查与一致性校验模块测试")
    parser.add_argument("--test", "-t", choices=["basic", "strict", "all"], 
                        default="all", help="测试类型")
    
    args = parser.parse_args()
    
    print("\n" + "=" * 60)
    print("逻辑审查与一致性校验模块测试")
    print("=" * 60 + "\n")
    
    if args.test in ["basic", "all"]:
        try:
            await test_basic_review()
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg:
                print(f"\n基础测试失败: API速率限制错误 (429 Too Many Requests)")
                print("\n可能的原因:")
                print("  1. 账户API配额已用完")
                print("  2. 短时间内请求过于密集")
                print("  3. 当前处于高峰期（工作日白天、15:00-18:00）")
                print("\n建议解决方案:")
                print("  1. 检查智谱AI控制台的API配额状态")
                print("  2. 等待一段时间后重试")
                print("  3. 考虑升级账户权益等级")
                print("  4. 联系智谱AI客服申请提升速率限制")
                print(f"\n详细错误: {error_msg}\n")
            else:
                print(f"基础测试失败: {e}\n")
                import traceback
                traceback.print_exc()
    
    if args.test in ["strict", "all"]:
        try:
            await test_strict_review()
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg:
                print(f"\n严格模式测试失败: API速率限制错误 (429 Too Many Requests)")
                print("\n可能的原因:")
                print("  1. 账户API配额已用完")
                print("  2. 短时间内请求过于密集")
                print("  3. 当前处于高峰期（工作日白天、15:00-18:00）")
                print("\n建议解决方案:")
                print("  1. 检查智谱AI控制台的API配额状态")
                print("  2. 等待一段时间后重试")
                print("  3. 考虑升级账户权益等级")
                print("  4. 联系智谱AI客服申请提升速率限制")
                print(f"\n详细错误: {error_msg}\n")
            else:
                print(f"严格模式测试失败: {e}\n")
                import traceback
                traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
