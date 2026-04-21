#agents.py
import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.chat_models import ChatZhipuAI
import time
from jinja2 import Template
import json
import re
import asyncio
from functools import wraps
from pathlib import Path

from .state import ScriptState, ProjectStage
from .prompts import prompt_manager
from .config import AISettings, validate_settings, DefaultValuesSettings, RateLimitSettings
from .exceptions import AIServiceError, handle_async_exceptions
from .logging import get_logger, log_async_performance

_last_request_time = 0.0
_request_lock = asyncio.Lock()
_file_lock_path: Optional[str] = None


def _init_rate_limit():
    """初始化速率限制配置"""
    global _file_lock_path
    _file_lock_path = RateLimitSettings.get_lock_file()
    if _file_lock_path:
        lock_dir = Path(_file_lock_path).parent
        lock_dir.mkdir(parents=True, exist_ok=True)


_init_rate_limit()


class CrossProcessRateLimiter:
    """跨进程速率限制器
    
    使用文件锁实现跨进程的速率限制。
    注意：此实现仅在使用 rate_limit_lock_file 配置时启用。
    """
    
    def __init__(self, lock_file_path: str, interval: float):
        self.lock_file_path = lock_file_path
        self.interval = interval
        self.state_file = Path(lock_file_path).with_suffix('.state')
    
    async def acquire(self):
        """获取速率限制锁，确保请求间隔"""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._sync_acquire)
    
    def _sync_acquire(self):
        """同步获取锁"""
        if os.name == 'nt':
            self._windows_acquire()
        else:
            self._unix_acquire()
    
    def _windows_acquire(self):
        """Windows 平台的文件锁实现"""
        import msvcrt
        with open(self.lock_file_path, 'a+') as f:
            msvcrt.lock(f.fileno(), msvcrt.LK_LOCK)
            try:
                self._wait_and_update()
            finally:
                msvcrt.lock(f.fileno(), msvcrt.LK_UNLCK)
    
    def _unix_acquire(self):
        """Unix 平台的文件锁实现"""
        import fcntl
        with open(self.lock_file_path, 'a+') as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                self._wait_and_update()
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
    
    def _wait_and_update(self):
        """等待并更新时间戳"""
        now = time.time()
        last_time = self._read_last_time()
        
        if last_time > 0:
            elapsed = now - last_time
            interval = RateLimitSettings.get_interval()
            if elapsed < interval:
                wait_time = interval - elapsed
                logger = get_logger("rate_limit")
                logger.info(f"Cross-process rate limit: waiting {wait_time:.1f}s")
                time.sleep(wait_time)
        
        self._write_last_time(time.time())
    
    def _read_last_time(self) -> float:
        """读取上次请求时间"""
        try:
            if self.state_file.exists():
                return float(self.state_file.read_text().strip())
        except (ValueError, IOError):
            pass
        return 0.0
    
    def _write_last_time(self, timestamp: float):
        """写入当前请求时间"""
        try:
            self.state_file.write_text(str(timestamp))
        except IOError as e:
            logger = get_logger("rate_limit")
            logger.warning(f"Failed to write rate limit state file: {e}")


def rate_limit_delay(func):
    """速率限制装饰器 - 确保请求串行执行
    
    支持两种模式：
    1. 单进程模式（默认）：使用进程内 asyncio.Lock
    2. 跨进程模式：配置 rate_limit_lock_file 后使用文件锁
    
    注意：跨进程模式需要配置 RATE_LIMIT_LOCK_FILE 环境变量。
    """
    @wraps(func)
    async def wrapper(*args, **kwargs):
        global _last_request_time
        
        if _file_lock_path:
            limiter = CrossProcessRateLimiter(
                _file_lock_path, 
                RateLimitSettings.get_interval()
            )
            await limiter.acquire()
            return await func(*args, **kwargs)
        
        async with _request_lock:
            elapsed = time.time() - _last_request_time
            interval = RateLimitSettings.get_interval()
            if elapsed < interval:
                wait_time = interval - elapsed
                logger = get_logger("rate_limit")
                logger.info(f"Rate limit: waiting {wait_time:.1f}s before next request")
                await asyncio.sleep(wait_time)
            _last_request_time = time.time()
            return await func(*args, **kwargs)
    return wrapper

# 从环境变量加载API密钥
load_dotenv()

# 验证配置
validate_settings()


class CustomChatZhipuAI(ChatZhipuAI):
    """自定义ChatZhipuAI，支持自定义超时时间"""
    
    request_timeout: int = 300
    
    async def _agenerate(
        self,
        messages: list,
        stop: list | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> Any:
        import httpx
        
        if self.zhipuai_api_key is None:
            raise ValueError("Did not find zhipuai_api_key.")
        
        api_base = self.zhipuai_api_base or "https://open.bigmodel.cn/api/paas/v4/chat/completions"
        
        message_dicts, params = self._create_message_dicts(messages, stop)
        payload = {**params, **kwargs, "messages": message_dicts}
        
        headers = {
            "Authorization": f"Bearer {self.zhipuai_api_key}",
            "Content-Type": "application/json",
        }
        
        async with httpx.AsyncClient(headers=headers, timeout=self.request_timeout) as client:
            response = await client.post(api_base, json=payload)
            response.raise_for_status()
        return self._create_chat_result(response.json())


# 初始化LLM
try:
    model_config = AISettings.get_model_config()
    llm = CustomChatZhipuAI(**model_config)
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
        return await self._invoke_with_monitoring(state)

    @rate_limit_delay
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
        """创建LangChain链（带重试机制）"""
        try:
            prompt = ChatPromptTemplate.from_template(prompt_str, template_format="jinja2")
        except Exception:
            prompt = ChatPromptTemplate.from_template(prompt_str)
        
        chain = prompt | llm
        
        return chain.with_retry(
            retry_if_exception_type=(Exception,),
            wait_exponential_jitter=True,
            stop_after_attempt=RateLimitSettings.get_max_retries(),
        )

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
        json_pattern = r'```json\s*([\s\S]*?)\s*```'
        match = re.search(json_pattern, content, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(1).strip())
                logger.debug("成功从```json```代码块解析", stage="json_parser", method="code_block")
                return data
            except json.JSONDecodeError as e:
                logger.debug(f"```json```代码块解析失败: {e}", stage="json_parser", method="code_block", error=str(e))

        start_idx = content.find('{')
        if start_idx != -1:
            stack = []
            for i in range(start_idx, len(content)):
                if content[i] == '{':
                    stack.append('{')
                elif content[i] == '}':
                    if not stack:
                        continue
                    stack.pop()
                    if not stack:
                        json_str = content[start_idx:i+1]
                        try:
                            data = json.loads(json_str)
                            logger.debug("成功通过括号匹配解析JSON", stage="json_parser", method="bracket_match")
                            return data
                        except json.JSONDecodeError as e:
                            logger.debug(f"括号匹配解析失败: {e}", stage="json_parser", method="bracket_match", error=str(e))
                        break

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
            project_id=state.get("project_id"),
        )

        variables = self._prepare_prompt_variables(state)

        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        chain = self._create_chain(prompt_str)
        result = await chain.ainvoke(variables)

        logger.info(f"{self.name}生成完成", agent=self.name, stage=self.stage)
        return self._format_result(result.content)

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        variables: Dict[str, Any] = {}
        
        worldview_config = state.get("worldview_config")
        if worldview_config:
            variables["config"] = worldview_config
            logger.debug(
                "使用结构化配置生成世界观",
                agent=self.name,
                theme=worldview_config.get("theme"),
                era=worldview_config.get("era"),
            )
        else:
            variables["prompt"] = state.get("initial_prompt", "")
            logger.debug("使用简单模式生成世界观", agent=self.name)
        
        return variables

    def _format_result(self, result_content: str) -> dict:
        """格式化返回结果，尝试解析JSON"""
        parsed = self._parse_json_content(result_content)
        if parsed:
            logger.debug("世界观JSON解析成功", agent=self.name)
            return {
                self.stage: {
                    "draft": parsed,
                    "final": None,
                    "feedback": None
                }
            }
        logger.warning("世界观JSON解析失败，返回原始内容", agent=self.name)
        return {
            self.stage: {
                "draft": result_content,
                "final": None,
                "feedback": None
            }
        }


class CharacterAgent(AIAgent):
    """角色塑造师代理"""

    def __init__(self):
        super().__init__("角色塑造师", "characters")

    async def invoke(self, state: ScriptState) -> dict:
        """调用角色塑造师"""
        logger.info(f"正在调用{self.name}", agent=self.name, stage=self.stage)

        variables = self._prepare_prompt_variables(state)

        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        chain = self._create_chain(prompt_str)
        result = await chain.ainvoke(variables)

        logger.info(f"{self.name}生成完成", agent=self.name, stage=self.stage)
        
        parsed = self._parse_json_content(result.content)
        if parsed:
            return {
                self.stage: {
                    "draft": parsed,
                    "final": None,
                    "feedback": None
                }
            }
        
        return {
            self.stage: {
                "draft": result.content,
                "final": None,
                "feedback": None
            }
        }

    def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
        worldview_content = (
            state["worldview"].get("final") or
            state["worldview"].get("draft") or
            "暂无世界观设定"
        )
        initial_prompt = state.get("initial_prompt", "")
        
        variables = {
            "worldview": worldview_content,
            "initial_prompt": initial_prompt,
        }
        
        character_config = state.get("character_config")
        if character_config:
            variables["config"] = character_config
            logger.debug(
                "使用角色配置生成角色",
                agent=self.name,
                player_count=character_config.get("player_count"),
            )
        else:
            variables["config"] = {
                "player_count": 5,
                "role_distribution": [],
                "special_requirements": "",
                "relationship_complexity": "复杂",
                "generate_backstory": True,
            }
            logger.debug("使用默认角色配置", agent=self.name)
        
        return variables


class TrickAgent(AIAgent):
    """诡计设计师代理"""

    def __init__(self, use_rag: bool = False):
        super().__init__("诡计设计师", "trick")
        self.use_rag = use_rag
        self._rag_searcher = None

    def _get_rag_searcher(self):
        """获取RAG检索器（延迟加载）"""
        if self._rag_searcher is None and self.use_rag:
            try:
                from app.etl.vectordb import HybridSearcher
                self._rag_searcher = HybridSearcher.create(
                    persist_directory="./data/chromadb",
                    collection_name="scriptwriter_knowledge",
                )
            except Exception as e:
                logger.warning(f"RAG检索器初始化失败: {e}", agent=self.name)
                self._rag_searcher = None
        return self._rag_searcher

    async def _retrieve_rag_context(self, query: str, top_k: int = 5) -> str:
        """检索RAG上下文"""
        searcher = self._get_rag_searcher()
        if not searcher:
            return ""
        
        try:
            from app.etl.embedding import BatchEmbedder, EmbeddingConfig
            import os
            
            api_key = os.getenv("ZHIPUAI_API_KEY") or os.getenv("ZHIPU_API_KEY")
            embedder = BatchEmbedder(
                EmbeddingConfig(
                    provider="zhipu",
                    model="embedding-3",
                    api_key=api_key,
                )
            )
            
            query_embedding = await embedder.embed_single(query)
            
            results = searcher.search(query, query_embedding, top_k=top_k)
            
            if results:
                context_parts = []
                for i, r in enumerate(results, 1):
                    title = r.metadata.get('title', '未知') if hasattr(r, 'metadata') else '未知'
                    text = r.text if hasattr(r, 'text') else str(r)
                    context_parts.append(f"【参考{i}】{title}\n{text[:500]}...")
                return "\n\n".join(context_parts)
        except Exception as e:
            logger.warning(f"RAG检索失败: {e}", agent=self.name)
        
        return ""

    async def invoke(self, state: ScriptState) -> dict:
        """调用诡计设计师"""
        logger.info(f"正在调用{self.name}", agent=self.name, stage=self.stage)

        variables = await self._prepare_prompt_variables(state)

        prompt_str = prompt_manager.get_prompt(self.stage, **variables)

        chain = self._create_chain(prompt_str)
        result = await chain.ainvoke(variables)

        logger.info(f"{self.name}生成完成", agent=self.name, stage=self.stage)

        parsed = self._parse_json_content(result.content)
        if parsed:
            return {
                self.stage: {
                    "draft": parsed,
                    "final": None,
                    "feedback": None
                }
            }
        
        return {
            self.stage: {
                "draft": result.content,
                "final": None,
                "feedback": None
            }
        }

    async def _prepare_prompt_variables(self, state: ScriptState) -> Dict[str, Any]:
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
        
        variables = {
            "worldview": worldview_content,
            "characters": characters_content,
            "initial_prompt": initial_prompt,
        }
        
        trick_config = state.get("trick_config")
        if trick_config:
            variables["config"] = trick_config
            logger.debug(
                "使用诡计配置生成诡计",
                agent=self.name,
                trick_type=trick_config.get("trick_type"),
            )
            
            if trick_config.get("use_rag", False) or self.use_rag:
                query = f"{trick_config.get('trick_type', '')} {initial_prompt}"
                rag_context = await self._retrieve_rag_context(query)
                if rag_context:
                    variables["rag_context"] = rag_context
                    logger.debug("添加RAG上下文", agent=self.name, context_length=len(rag_context))
        
        return variables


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

        variables = {
            "trick": trick_content,
            "characters": characters_content,
            "worldview": worldview_content,
            "initial_prompt": initial_prompt
        }
        
        clue_config = state.get("clue_config")
        if clue_config:
            variables["config"] = clue_config
            logger.debug(
                "使用线索配置生成线索",
                agent=self.name,
                clue_count=clue_config.get("clue_count"),
                layer_distribution=clue_config.get("layer_distribution"),
            )
        
        return variables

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

        variables = {
            "worldview": worldview_content,
            "characters": characters_content,
            "trick": trick_content,
            "clues": clues_content,
            "initial_prompt": initial_prompt
        }
        
        script_config = state.get("script_config")
        if script_config:
            variables["config"] = script_config
            logger.debug(
                "使用剧本配置生成剧本",
                agent=self.name,
                generate_individual=script_config.get("generate_individual_scripts"),
            )
        
        return variables

    def _parse_script_result(self, content: str) -> dict:
        """解析剧本结果，尝试提取JSON数据"""
        parsed_data = self._parse_json_content(content)

        if parsed_data:
            return parsed_data

        logger.warning("JSON解析失败，尝试提取部分数据", agent=self.name, content_preview=content[:500])
        
        extracted = {}
        try:
            title_match = re.search(r'"title"\s*:\s*"([^"]+)"', content)
            if title_match:
                extracted["title"] = title_match.group(1)
            
            scripts_match = re.search(r'"individual_scripts"\s*:\s*\{([\s\S]*?)\n\s*\}', content)
            if scripts_match:
                extracted["has_individual_scripts"] = True
                
        except Exception as e:
            logger.debug(f"部分提取失败: {e}", agent=self.name)
        
        if extracted:
            return extracted
        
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
        content_sections = []

        stages = ["worldview", "characters", "trick", "clues", "script"]
        stage_names = ["世界观", "角色", "诡计", "线索", "剧本"]

        for stage, name in zip(stages, stage_names):
            content = state[stage].get("final") or state[stage].get("draft")
            if content:
                if isinstance(content, dict):
                    formatted_content = json.dumps(content, ensure_ascii=False, indent=2)
                else:
                    formatted_content = str(content)
                content_sections.append(f"## {name}\n\n{formatted_content}")

        all_content = "\n\n".join(content_sections) if content_sections else "暂无内容"
        
        variables = {"content": all_content}
        
        review_config = state.get("review_config")
        if review_config:
            variables["config"] = review_config
            logger.debug(
                "使用审查配置进行校验",
                agent=self.name,
                check_types=review_config.get("check_types"),
                strict_mode=review_config.get("strict_mode"),
            )
        
        return variables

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