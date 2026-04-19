#agents.py
import os
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.chat_models import ChatZhipuAI
import time
from jinja2 import Template
import json
import re

from .state import ScriptState, ProjectStage
from .prompts import prompt_manager
from .config import AISettings, validate_settings, DefaultValuesSettings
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

    @staticmethod
    def _parse_json_content(content: str) -> dict:
        """
        通用的 JSON 解析方法，支持多种解析策略

        策略优先级：
        1. 提取 ```json``` 代码块
        2. 括号匹配找到完整的 JSON 对象
        3. 直接解析

        Args:
            content: 待解析的内容

        Returns:
            解析后的字典，如果解析失败返回 None
        """
        # 方法1. 尝试提取```json```代码块
        json_pattern = r'```json\s*(.*?)\s*```'
        match = re.search(json_pattern, content, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(1).strip())
                logger.debug("成功从```json```代码块解析", stage="json_parser", method="code_block")
                return data
            except json.JSONDecodeError as e:
                logger.debug(f"```json```代码块解析失败: {e}", stage="json_parser", method="code_block", error=str(e))

        # 方法2: 尝试找到第一个完整的JSON对象
        start_idx = content.find('{')
        if start_idx != -1:
            # 使用栈来找到匹配的 }
            stack = []
            for i in range(start_idx, len(content)):
                if content[i] == '{':
                    stack.append('{')
                elif content[i] == '}':
                    if not stack:
                        continue
                    stack.pop()
                    if not stack:
                        # 找到完整的JSON对象
                        json_str = content[start_idx:i+1]
                        try:
                            data = json.loads(json_str)
                            logger.debug("成功通过括号匹配解析JSON", stage="json_parser", method="bracket_match")
                            return data
                        except json.JSONDecodeError as e:
                            logger.debug(f"括号匹配解析失败: {e}", stage="json_parser", method="bracket_match", error=str(e))
                        break

        # 方法3: 尝试直接解析
        try:
            data = json.loads(content.strip())
            logger.debug("成功直接解析JSON", stage="json_parser", method="direct")
            return data
        except json.JSONDecodeError:
            logger.debug("JSON解析失败", stage="json_parser", method="direct")

        return None


class WorldviewAgent(AIAgent):
    """世界观架构师代理"""

    def __init__(self):
        super().__init__("世界观架构师", "worldview")

    async def invoke(self, state: ScriptState) -> dict:
        """调用世界观架构师"""
        logger.info(
            f"正在调用{self.name}",
            agent=self.name,
            stage=self.stage,
            project_id=state.get("project_id")
        )

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用（使用异步调用）
        chain = self._create_chain(prompt_str)
        result = await chain.ainvoke(variables)

        logger.info(f"{self.name}生成完成", agent=self.name, stage=self.stage)
        return self._format_result(result.content)

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        return {"prompt": state.get("initial_prompt", "")}


class CharacterAgent(AIAgent):
    """角色塑造师代理"""

    def __init__(self):
        super().__init__("角色塑造师", "characters")

    async def invoke(self, state: ScriptState) -> dict:
        """调用角色塑造师"""
        logger.info(f"正在调用{self.name}", agent=self.name, stage=self.stage)

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用（使用异步调用）
        chain = self._create_chain(prompt_str)
        result = await chain.ainvoke(variables)

        logger.info(f"{self.name}生成完成", agent=self.name, stage=self.stage)
        return self._format_result(result.content)

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        worldview_content = (
            state["worldview"].get("final") or
            state["worldview"].get("draft") or
            "暂无世界观设定"
        )
        initial_prompt = state.get("initial_prompt", "")
        return {
            "worldview": worldview_content,
            "initial_prompt": initial_prompt
        }


class TrickAgent(AIAgent):
    """诡计设计师代理"""

    def __init__(self):
        super().__init__("诡计设计师", "trick")

    async def invoke(self, state: ScriptState) -> dict:
        """调用诡计设计师"""
        logger.info(f"正在调用{self.name}", agent=self.name, stage=self.stage)

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用（使用异步调用）
        chain = self._create_chain(prompt_str)
        result = await chain.ainvoke(variables)

        logger.info(f"{self.name}生成完成", agent=self.name, stage=self.stage)

        # 尝试解析JSON格式的结果
        formatted_result = self._parse_trick_result(result.content)
        return self._format_result(formatted_result)

    def _parse_trick_result(self, content: str) -> dict:
        """解析诡计结果，尝试提取JSON数据"""
        # 使用通用的 JSON 解析方法
        parsed_data = self._parse_json_content(content)

        if parsed_data:
            return parsed_data

        # 如果JSON解析失败，返回默认结构
        logger.warning("JSON解析失败，返回默认结构", agent=self.name, content_preview=content[:200])
        return DefaultValuesSettings.get_trick_defaults()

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
        initial_prompt = state.get("initial_prompt", "")
        return {
            "worldview": worldview_content,
            "characters": characters_content,
            "initial_prompt": initial_prompt
        }


class ClueAgent(AIAgent):
    """线索分发师代理"""

    def __init__(self):
        super().__init__("线索分发师", "clues")

    async def invoke(self, state: ScriptState) -> dict:
        """调用线索分发师"""
        logger.info(f"正在调用{self.name}", agent=self.name, stage=self.stage)

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用（使用异步调用）
        chain = self._create_chain(prompt_str)
        result = await chain.ainvoke(variables)

        logger.info(f"{self.name}生成完成", agent=self.name, stage=self.stage)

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
        worldview_content = (
            state["worldview"].get("final") or
            state["worldview"].get("draft") or
            "暂无世界观设定"
        )
        initial_prompt = state.get("initial_prompt", "")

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

        if len(str(worldview_content)) > 1000:
            worldview_content = str(worldview_content)[:1000] + "..."

        logger.debug(
            f"ClueAgent输入数据",
            agent=self.name,
            trick_length=len(str(trick_content)),
            characters_length=len(str(characters_content)),
            worldview_length=len(str(worldview_content))
        )

        return {
            "trick": trick_content,
            "characters": characters_content,
            "worldview": worldview_content,
            "initial_prompt": initial_prompt
        }

    def _parse_clue_result(self, content: str) -> dict:
        """解析线索结果，尝试提取JSON数据"""
        # 使用通用的 JSON 解析方法
        parsed_data = self._parse_json_content(content)

        if parsed_data:
            return parsed_data

        # 如果JSON解析失败，返回默认结构
        logger.warning("JSON解析失败，返回默认结构", agent=self.name, content_preview=content[:200])
        return DefaultValuesSettings.get_clue_defaults()


class ScriptAgent(AIAgent):
    """剧本创作师代理"""

    def __init__(self):
        super().__init__("剧本创作师", "script")

    async def invoke(self, state: ScriptState) -> dict:
        """调用剧本创作师"""
        logger.info(f"正在调用{self.name}", agent=self.name, stage=self.stage)

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用（使用异步调用）
        chain = self._create_chain(prompt_str)
        result = await chain.ainvoke(variables)

        logger.info(f"{self.name}生成完成", agent=self.name, stage=self.stage)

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
        initial_prompt = state.get("initial_prompt", "")

        # 保留完整数据，不压缩
        if isinstance(characters_content, dict):
            characters_content = json.dumps(characters_content, ensure_ascii=False, indent=2)

        if isinstance(trick_content, dict):
            trick_content = json.dumps(trick_content, ensure_ascii=False, indent=2)

        if isinstance(clues_content, dict):
            clues_content = json.dumps(clues_content, ensure_ascii=False, indent=2)

        logger.debug(
            f"ScriptAgent输入数据 - 世界观长度: {len(str(worldview_content))}, 角色长度: {len(str(characters_content))}, 诡计长度: {len(str(trick_content))}, 线索长度: {len(str(clues_content))}, 原始创意: {len(str(initial_prompt))}",
            agent=self.name,
            worldview_length=len(str(worldview_content)),
            characters_length=len(str(characters_content)),
            trick_length=len(str(trick_content)),
            clues_length=len(str(clues_content)),
            initial_prompt_length=len(str(initial_prompt))
        )

        return {
            "worldview": worldview_content,
            "characters": characters_content,
            "trick": trick_content,
            "clues": clues_content,
            "initial_prompt": initial_prompt
        }

    def _parse_script_result(self, content: str) -> dict:
        """解析剧本结果，尝试提取JSON数据"""
        # 使用通用的 JSON 解析方法
        parsed_data = self._parse_json_content(content)

        if parsed_data:
            return parsed_data

        # 如果JSON解析失败，返回默认结构
        logger.warning("JSON解析失败，返回默认结构", agent=self.name, content_preview=content[:200])
        return DefaultValuesSettings.get_script_defaults()


class ReviewAgent(AIAgent):
    """剧本审查师代理"""

    def __init__(self):
        super().__init__("剧本审查师", "review")

    async def invoke(self, state: ScriptState) -> dict:
        """调用剧本审查师"""
        logger.info(f"正在调用{self.name}", agent=self.name, stage=self.stage)

        # 准备提示词变量
        variables = self._prepare_prompt_variables(state)

        # 获取提示词
        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        # 创建链并调用（使用异步调用）
        chain = self._create_chain(prompt_str)
        result = await chain.ainvoke(variables)

        logger.info(f"{self.name}生成完成", agent=self.name, stage=self.stage)

        # 尝试解析JSON格式的结果
        formatted_result = self._parse_review_result(result.content)
        return self._format_result(formatted_result)

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        # 收集所有已完成的内容，保留完整数据
        content_sections = []

        stages = ["worldview", "characters", "trick", "clues", "script"]
        stage_names = ["世界观", "角色", "诡计", "线索", "剧本"]

        for stage, name in zip(stages, stage_names):
            content = state[stage].get("final") or state[stage].get("draft")
            if content:
                # 如果是dict类型，格式化为JSON
                if isinstance(content, dict):
                    formatted_content = json.dumps(content, ensure_ascii=False, indent=2)
                else:
                    formatted_content = str(content)
                content_sections.append(f"## {name}\n\n{formatted_content}")

        all_content = "\n\n".join(content_sections) if content_sections else "暂无内容"
        return {"content": all_content}

    def _parse_review_result(self, content: str) -> dict:
        """解析审查结果，尝试提取JSON数据"""
        # 使用通用的 JSON 解析方法
        parsed_data = self._parse_json_content(content)

        if parsed_data:
            return parsed_data

        # 如果JSON解析失败，返回默认结构
        logger.warning("JSON解析失败，返回默认结构", agent=self.name, content_preview=content[:200])
        return DefaultValuesSettings.get_review_defaults()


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