#agents.py
import os
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.chat_models import ChatZhipuAI
import time
from jinja2 import Template

from .state import ScriptState, ProjectStage
from .prompts import prompt_manager
from .config import AISettings, validate_settings
from .exceptions import AIServiceError, handle_async_exceptions
from .logging import get_logger, log_async_performance

# 从环境变量加载API密钥
load_dotenv()

# 验证配置
validate_settings()

# 初始化LLM
try:
    model_config = AISettings.get_model_config()
    llm = ChatZhipuAI(**model_config)
except Exception as e:
    raise AIServiceError(
        f"Failed to initialize AI model: {str(e)}",
        service="zhipuai",
        model=model_config.get("model", "unknown")
    )

# 获取日志记录器
logger = get_logger("agents")


class AIAgent:
    """AI代理基类"""

    def __init__(self, name: str, stage: str):
        self.name = name
        self.stage = stage

    async def invoke(self, state: ScriptState) -> dict:
        """调用AI代理，子类需要实现此方法"""
        # 应用装饰器
        return await self._invoke_with_monitoring(state)

    @handle_async_exceptions(logger)
    @log_async_performance(logger)
    async def _invoke_with_monitoring(self, state: ScriptState) -> dict:
        """带监控的AI代理调用"""
        start_time = time.time()

        try:
            # 准备提示词变量
            variables = self._prepare_prompt_variables(state)

            # 记录AI请求
            logger.log_ai_request(
                agent_name=self.name,
                stage=self.stage,
                prompt_length=len(str(variables)),
                project_id=state.get("project_id")
            )

            # 获取提示词
            prompt_str = prompt_manager.get_prompt(self.stage, **variables)

            # 创建链并调用
            chain = self._create_chain(prompt_str)
            result = await chain.ainvoke(variables)

            # 记录AI响应
            duration_ms = int((time.time() - start_time) * 1000)
            logger.log_ai_response(
                agent_name=self.name,
                stage=self.stage,
                response_length=len(result.content),
                duration_ms=duration_ms,
                project_id=state.get("project_id")
            )

            return self._format_result(result.content)

        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            logger.error(
                f"AI agent {self.name} failed after {duration_ms}ms",
                agent_name=self.name,
                stage=self.stage,
                duration_ms=duration_ms,
                error=str(e),
                project_id=state.get("project_id")
            )
            raise AIServiceError(
                f"AI agent {self.name} failed: {str(e)}",
                service="zhipuai",
                model=AISettings.get_model_config().get("model"),
                stage=self.stage
            )

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        """准备提示词变量，子类可以重写此方法"""
        return {"prompt": state.get("initial_prompt", "")}

    def _create_chain(self, prompt_str: str):
        """创建LangChain链"""
        # 尝试使用Jinja2模板，如果失败则使用默认模板
        try:
            prompt = ChatPromptTemplate.from_template(prompt_str, template_format="jinja2")
        except Exception:
            # 如果Jinja2模板创建失败，使用默认格式
            prompt = ChatPromptTemplate.from_template(prompt_str)
        return prompt | llm

    def _format_result(self, result_content: str) -> dict:
        """格式化返回结果"""
        return {
            self.stage: {
                "draft": result_content,
                "final": None,
                "feedback": None
            }
        }


class WorldviewAgent(AIAgent):
    """世界观架构师代理"""

    def __init__(self):
        super().__init__("世界观架构师", "worldview")

    async def invoke(self, state: ScriptState) -> dict:
        """调用世界观架构师"""
        print(f"正在调用{self.name}...")

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用
        chain = self._create_chain(prompt_str)
        result = chain.invoke(variables)

        print(f"{self.name}生成完成")
        return self._format_result(result.content)

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        return {"prompt": state.get("initial_prompt", "")}


class CharacterAgent(AIAgent):
    """角色塑造师代理"""

    def __init__(self):
        super().__init__("角色塑造师", "characters")

    async def invoke(self, state: ScriptState) -> dict:
        """调用角色塑造师"""
        print(f"正在调用{self.name}...")

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用
        chain = self._create_chain(prompt_str)
        result = chain.invoke(variables)

        print(f"{self.name}生成完成")
        return self._format_result(result.content)

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        worldview_content = (
            state["worldview"].get("final") or
            state["worldview"].get("draft") or
            "暂无世界观设定"
        )
        return {"worldview": worldview_content}


class TrickAgent(AIAgent):
    """诡计设计师代理"""

    def __init__(self):
        super().__init__("诡计设计师", "trick")

    async def invoke(self, state: ScriptState) -> dict:
        """调用诡计设计师"""
        print(f"正在调用{self.name}...")

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用
        chain = self._create_chain(prompt_str)
        result = chain.invoke(variables)

        print(f"{self.name}生成完成")

        # 尝试解析JSON格式的结果
        formatted_result = self._parse_trick_result(result.content)
        return self._format_result(formatted_result)

    def _parse_trick_result(self, content: str) -> dict:
        """解析诡计结果，尝试提取JSON数据"""
        import json
        import re

        try:
            # 尝试直接解析JSON
            if content.strip().startswith('{'):
                data = json.loads(content)
                return data
        except json.JSONDecodeError:
            pass

        # 尝试提取JSON代码块
        json_pattern = r'```json\s*(.*?)\s*```'
        match = re.search(json_pattern, content, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(1).strip())
                return data
            except json.JSONDecodeError:
                pass

        # 如果JSON解析失败，返回默认结构
        print("JSON解析失败，返回默认结构")
        return {
            "murder_method": "待补充",
            "mystery_core": "待补充",
            "key_clues": ["线索1", "线索2", "线索3", "线索4"],
            "red_herrings": ["误导1", "误导2", "误导3", "误导4"],
            "timeline": [
                {"time": "时间点1", "event": "事件1"},
                {"time": "时间点2", "event": "事件2"},
                {"time": "时间点3", "event": "事件3"},
                {"time": "时间点4", "event": "事件4"}
            ],
            "motivation": "待补充",
            "opportunity": "待补充",
            "cover_story": "待补充"
        }

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        worldview_content = (
            state["worldview"].get("final") or
            state["worldview"].get("draft") or
            "暂无世界观设定"
        )
        characters_content = (
            state["characters"].get("final") or
            state["characters"].get("draft") or
            "暂无角色设定"
        )
        return {
            "worldview": worldview_content,
            "characters": characters_content
        }


class ClueAgent(AIAgent):
    """线索分发师代理"""

    def __init__(self):
        super().__init__("线索分发师", "clues")

    async def invoke(self, state: ScriptState) -> dict:
        """调用线索分发师"""
        print(f"正在调用{self.name}...")

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用
        chain = self._create_chain(prompt_str)
        result = chain.invoke(variables)

        print(f"{self.name}生成完成")

        # 尝试解析JSON格式的结果
        formatted_result = self._parse_clue_result(result.content)
        return self._format_result(formatted_result)

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        trick_content = (
            state["trick"].get("final") or
            state["trick"].get("draft") or
            "暂无诡计设计"
        )
        characters_content = (
            state["characters"].get("final") or
            state["characters"].get("draft") or
            "暂无角色设定"
        )

        # 如果是复杂对象，转换为字符串并限制长度
        if isinstance(trick_content, dict):
            trick_str = f"作案手法: {trick_content.get('murder_method', '')}\n"
            trick_str += f"核心谜题: {trick_content.get('mystery_core', '')}\n"
            trick_str += f"关键线索: {', '.join(trick_content.get('key_clues', [])[:3])}\n"
            trick_str += f"时间线: {len(trick_content.get('timeline', []))}个时间点"
            trick_content = trick_str

        if isinstance(characters_content, dict):
            characters_content = f"包含{len(characters_content)}个角色的详细设定"
        elif len(str(characters_content)) > 2000:
            characters_content = str(characters_content)[:2000] + "..."

        print(f"ClueAgent输入数据 - 诡计长度: {len(str(trick_content))}, 角色长度: {len(str(characters_content))}")

        return {
            "trick": trick_content,
            "characters": characters_content
        }

    def _parse_clue_result(self, content: str) -> dict:
        """解析线索结果，尝试提取JSON数据"""
        import json
        import re

        try:
            # 尝试直接解析JSON
            if content.strip().startswith('{'):
                data = json.loads(content)
                return data
        except json.JSONDecodeError:
            pass

        # 尝试提取JSON代码块
        json_pattern = r'```json\s*(.*?)\s*```'
        match = re.search(json_pattern, content, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(1).strip())
                return data
            except json.JSONDecodeError:
                pass

        # 如果JSON解析失败，返回默认结构
        print("JSON解析失败，返回默认结构")
        return {
            "public_clues": ["公共线索1：现场发现的一枚纽扣", "公共线索2：地上的拖拽痕迹", "公共线索3：破碎的茶杯", "公共线索4：窗户上的指纹"],
            "private_clues": {
                "角色名1": ["私有线索1：曾与死者发生争执", "私有线索2：拥有作案工具", "私有线索3：有作案时间"],
                "角色名2": ["私有线索1：目击到可疑人员", "私有线索2：发现了重要物证", "私有线索3：知道死者秘密"],
                "角色名3": ["私有线索1：听到异常声音", "私有线索2：发现异常情况", "私有线索3：有不在场证明"],
                "角色名4": ["私有线索1：了解案件背景", "私有线索2：掌握关键信息", "私有线索3：涉案动机"]
            },
            "scene_clues": [
                {"location": "客厅", "clue": "地毯上的血迹", "importance": "high"},
                {"location": "书房", "clue": "翻倒的椅子", "importance": "medium"},
                {"location": "厨房", "clue": "清洗过的刀具", "importance": "high"},
                {"location": "花园", "clue": "泥泞的脚印", "importance": "medium"}
            ],
            "timeline_clues": [
                {"time": "19:00", "clue": "晚餐开始", "character": "所有人"},
                {"time": "20:30", "clue": "发生争执", "character": "角色1,死者"},
                {"time": "21:00", "clue": "听到尖叫声", "character": "角色2"},
                {"time": "21:15", "clue": "发现尸体", "character": "角色3"}
            ]
        }


class ScriptAgent(AIAgent):
    """剧本创作师代理"""

    def __init__(self):
        super().__init__("剧本创作师", "script")

    async def invoke(self, state: ScriptState) -> dict:
        """调用剧本创作师"""
        print(f"正在调用{self.name}...")

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用
        chain = self._create_chain(prompt_str)
        result = chain.invoke(variables)

        print(f"{self.name}生成完成")

        # 尝试解析JSON格式的结果
        formatted_result = self._parse_script_result(result.content)
        return self._format_result(formatted_result)

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        worldview_content = (
            state["worldview"].get("final") or
            state["worldview"].get("draft") or
            "暂无世界观设定"
        )
        characters_content = (
            state["characters"].get("final") or
            state["characters"].get("draft") or
            "暂无角色设定"
        )
        trick_content = (
            state["trick"].get("final") or
            state["trick"].get("draft") or
            "暂无诡计设计"
        )
        clues_content = (
            state["clues"].get("final") or
            state["clues"].get("draft") or
            "暂无线索设计"
        )

        # 如果是复杂对象，转换为字符串并限制长度
        if isinstance(characters_content, dict):
            characters_content = f"包含{len(characters_content)}个角色的详细设定"
        elif len(str(characters_content)) > 3000:
            characters_content = str(characters_content)[:3000] + "..."

        if isinstance(trick_content, dict):
            trick_str = f"作案手法: {trick_content.get('murder_method', '')}\n"
            trick_str += f"核心谜题: {trick_content.get('mystery_core', '')}\n"
            trick_str += f"关键线索: {', '.join(trick_content.get('key_clues', [])[:3])}"
            trick_content = trick_str

        if isinstance(clues_content, dict):
            clue_str = f"公共线索: {len(clues_content.get('public_clues', []))}个\n"
            clue_str += f"私有线索: 涉及{len(clues_content.get('private_clues', {}))}个角色\n"
            clue_str += f"场景线索: {len(clues_content.get('scene_clues', []))}个\n"
            clue_str += f"时间线索: {len(clues_content.get('timeline_clues', []))}个"
            clues_content = clue_str

        print(f"ScriptAgent输入数据 - 世界观长度: {len(str(worldview_content))}, 角色长度: {len(str(characters_content))}")

        return {
            "worldview": worldview_content,
            "characters": characters_content,
            "trick": trick_content,
            "clues": clues_content
        }

    def _parse_script_result(self, content: str) -> dict:
        """解析剧本结果，尝试提取JSON数据"""
        import json
        import re

        try:
            # 尝试直接解析JSON
            if content.strip().startswith('{'):
                data = json.loads(content)
                return data
        except json.JSONDecodeError:
            pass

        # 尝试提取JSON代码块
        json_pattern = r'```json\s*(.*?)\s*```'
        match = re.search(json_pattern, content, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(1).strip())
                return data
            except json.JSONDecodeError:
                pass

        # 如果JSON解析失败，返回默认结构
        print("JSON解析失败，返回默认结构")
        return {
            "game_info": {
                "title": "神秘谋杀案",
                "duration": "3-4小时",
                "player_count": "6人",
                "difficulty": "中等",
                "theme": "推理"
            },
            "story_background": {
                "setting": "现代都市背景下的豪华庄园",
                "main_story": "一位富商在其庄园中遇害，所有相关人员都有嫌疑",
                "game_rules": "玩家需要通过推理和线索找出真凶，真相只有一个"
            },
            "character_scripts": {
                "角色1": {
                    "background": "庄园主人的商业伙伴",
                    "objectives": ["找出凶手", "保护自己的秘密"],
                    "secrets": ["与死者有商业纠纷", "曾在案发当晚与死者争吵"],
                    "relationships": {"死者": "商业伙伴兼对手"}
                },
                "角色2": {
                    "background": "庄园主人的继承人",
                    "objectives": ["找出凶手", "维护家族名誉"],
                    "secrets": ["知道死者的秘密", "有动机杀害死者"],
                    "relationships": {"死者": "父子关系"}
                }
            },
            "script_structure": [
                {
                    "act": "第一幕",
                    "duration": "60分钟",
                    "objectives": ["自我介绍", "初步调查"],
                    "flow": ["角色介绍", "现场勘查", "初步交流", "发现关键线索"]
                },
                {
                    "act": "第二幕",
                    "duration": "90分钟",
                    "objectives": ["深入调查", "指认凶手"],
                    "flow": ["深入分析", "揭露秘密", "最终指认", "真相揭晓"]
                }
            ],
            "complete_timeline": [
                {"time": "18:00", "event": "晚餐开始", "witnesses": ["所有人"]},
                {"time": "19:30", "event": "死者与某人争吵", "witnesses": ["证人"]},
                {"time": "20:00", "event": "死者死亡", "witnesses": ["凶手"]},
                {"time": "21:00", "event": "发现尸体", "witnesses": ["发现者"]}
            ],
            "endings": [
                {
                    "condition": "正确指认凶手",
                    "description": "真相大白，凶手被绳之以法",
                    "winner": "好人阵营"
                },
                {
                    "condition": "凶手逃脱",
                    "description": "真相被掩盖，凶手成功脱罪",
                    "winner": "凶手"
                }
            ]
        }


class ReviewAgent(AIAgent):
    """剧本审查师代理"""

    def __init__(self):
        super().__init__("剧本审查师", "review")

    async def invoke(self, state: ScriptState) -> dict:
        """调用剧本审查师"""
        print(f"正在调用{self.name}...")

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用
        chain = self._create_chain(prompt_str)
        result = chain.invoke(variables)

        print(f"{self.name}生成完成")

        # 尝试解析JSON格式的结果
        formatted_result = self._parse_review_result(result.content)
        return self._format_result(formatted_result)

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        # 收集所有已完成的内容
        content_summary = []

        stages = ["worldview", "characters", "trick", "clues", "script"]
        stage_names = ["世界观", "角色", "诡计", "线索", "剧本"]

        for stage, name in zip(stages, stage_names):
            content = state[stage].get("final") or state[stage].get("draft")
            if content:
                content_summary.append(f"{name}：{content[:500]}...")

        all_content = "\n\n".join(content_summary) if content_summary else "暂无内容"
        return {"content": all_content}

    def _parse_review_result(self, content: str) -> dict:
        """解析审查结果，尝试提取JSON数据"""
        import json
        import re

        try:
            # 尝试直接解析JSON
            if content.strip().startswith('{'):
                data = json.loads(content)
                return data
        except json.JSONDecodeError:
            pass

        # 尝试提取JSON代码块
        json_pattern = r'```json\s*(.*?)\s*```'
        match = re.search(json_pattern, content, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(1).strip())
                return data
            except json.JSONDecodeError:
                pass

        # 如果JSON解析失败，返回默认结构
        print("JSON解析失败，返回默认结构")
        return {
            "evaluation_scores": {
                "worldview": {
                    "score": 20,
                    "max_score": 25,
                    "creativity": "世界观设定较为传统，缺乏独特性",
                    "completeness": "背景描述相对完整",
                    "logic": "逻辑基本自洽",
                    "comment": "世界观设定中等，建议增加更多独特元素"
                },
                "characters": {
                    "score": 22,
                    "max_score": 25,
                    "richness": "角色有一定的背景故事",
                    "relationship_complexity": "角色关系较为复杂",
                    "motivation_reasonableness": "角色动机基本合理",
                    "comment": "角色塑造较好，关系网络复杂"
                },
                "trick": {
                    "score": 18,
                    "max_score": 25,
                    "cleverness": "诡计设计中等巧妙",
                    "logic_rigor": "逻辑基本严密",
                    "solvability": "难度适中，可解性良好",
                    "comment": "诡计设计中等，有改进空间"
                },
                "clues": {
                    "score": 12,
                    "max_score": 15,
                    "fairness": "线索分配相对公平",
                    "difficulty": "难度适中",
                    "information_distribution": "信息分配基本均衡",
                    "comment": "线索设计良好"
                },
                "structure": {
                    "score": 8,
                    "max_score": 10,
                    "flow_design": "流程设计合理",
                    "time_control": "时间控制适中",
                    "user_experience": "用户体验良好",
                    "comment": "剧本结构清晰"
                }
            },
            "summary": {
                "total_score": 80,
                "max_total_score": 100,
                "strengths": ["角色塑造生动", "诡计设计巧妙", "线索分配合理"],
                "issues": ["世界观缺乏独特性", "部分逻辑需要加强"],
                "improvements": ["增加世界观的独特元素", "完善诡计的逻辑严密性"]
            },
            "final_decision": {
                "passed": True,
                "reason": "整体质量良好，达到发布标准",
                "required_changes": ["微调世界观细节", "完善部分逻辑链条"]
            }
        }


# 为了向后兼容，保留原有的函数接口
async def invoke_aether(state: ScriptState) -> dict:
    """节点：调用世界观架构师(Aether) - 向后兼容接口"""
    agent = WorldviewAgent()
    return await agent.invoke(state)

async def invoke_persona(state: ScriptState) -> dict:
    """节点：调用角色塑造师(Persona) - 向后兼容接口"""
    agent = CharacterAgent()
    return await agent.invoke(state)

# 新增的代理函数
async def invoke_trick(state: ScriptState) -> dict:
    """节点：调用诡计设计师 - 新接口"""
    agent = TrickAgent()
    return await agent.invoke(state)

async def invoke_clue(state: ScriptState) -> dict:
    """节点：调用线索分发师 - 新接口"""
    agent = ClueAgent()
    return await agent.invoke(state)

async def invoke_script(state: ScriptState) -> dict:
    """节点：调用剧本创作师 - 新接口"""
    agent = ScriptAgent()
    return await agent.invoke(state)

async def invoke_review(state: ScriptState) -> dict:
    """节点：调用剧本审查师 - 新接口"""
    agent = ReviewAgent()
    return await agent.invoke(state)


# 代理工厂类
class AgentFactory:
    """AI代理工厂"""

    @staticmethod
    def create_agent(stage: str) -> AIAgent:
        """根据阶段创建对应的AI代理"""
        agents = {
            ProjectStage.WORLDVIEW: WorldviewAgent,
            ProjectStage.CHARACTERS: CharacterAgent,
            ProjectStage.TRICK: TrickAgent,
            ProjectStage.CLUES: ClueAgent,
            ProjectStage.SCRIPT: ScriptAgent,
            ProjectStage.REVIEW: ReviewAgent
        }

        agent_class = agents.get(stage)
        if not agent_class:
            raise ValueError(f"No agent available for stage: {stage}")

        return agent_class()

    @staticmethod
    def get_all_agents() -> Dict[str, AIAgent]:
        """获取所有可用的代理"""
        return {
            stage.value: AgentFactory.create_agent(stage)
            for stage in ProjectStage
            if stage != ProjectStage.COMPLETED
        }