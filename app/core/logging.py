#logging.py
"""日志管理模块"""

import logging
import sys
from typing import Any, Dict
from datetime import datetime
import json

from .config import LoggingSettings


class JSONFormatter(logging.Formatter):
    """JSON格式的日志格式化器"""

    def format(self, record: logging.LogRecord) -> str:
        """格式化日志记录为JSON"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }

        # 添加异常信息
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        # 添加额外的字段
        if hasattr(record, "extra_fields"):
            log_entry.update(record.extra_fields)

        return json.dumps(log_entry, ensure_ascii=False)


class TextFormatter(logging.Formatter):
    """文本格式的日志格式化器"""

    def __init__(self):
        fmt = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        super().__init__(fmt, datefmt="%Y-%m-%d %H:%M:%S")


class StructuredLogger:
    """结构化日志记录器"""

    def __init__(self, name: str):
        self.logger = logging.getLogger(name)

    def _log(self, level: int, message: str, **kwargs):
        """内部日志方法"""
        extra_fields = {k: v for k, v in kwargs.items() if k != "exc_info"}
        if extra_fields:
            record = self.logger.makeRecord(
                self.logger.name, level, "", 0, message, (), None
            )
            record.extra_fields = extra_fields
            self.logger.handle(record)
        else:
            self.logger.log(level, message)

    def info(self, message: str, **kwargs):
        """信息级别日志"""
        self._log(logging.INFO, message, **kwargs)

    def warning(self, message: str, **kwargs):
        """警告级别日志"""
        self._log(logging.WARNING, message, **kwargs)

    def error(self, message: str, **kwargs):
        """错误级别日志"""
        self._log(logging.ERROR, message, **kwargs)

    def debug(self, message: str, **kwargs):
        """调试级别日志"""
        self._log(logging.DEBUG, message, **kwargs)

    def critical(self, message: str, **kwargs):
        """严重错误级别日志"""
        self._log(logging.CRITICAL, message, **kwargs)

    # 专门的业务日志方法
    def log_ai_request(self, agent_name: str, stage: str, prompt_length: int, **kwargs):
        """记录AI请求日志"""
        self.info(
            f"AI request: {agent_name} for {stage}",
            agent_name=agent_name,
            stage=stage,
            prompt_length=prompt_length,
            **kwargs
        )

    def log_ai_response(self, agent_name: str, stage: str, response_length: int, duration_ms: int, **kwargs):
        """记录AI响应日志"""
        self.info(
            f"AI response: {agent_name} for {stage}",
            agent_name=agent_name,
            stage=stage,
            response_length=response_length,
            duration_ms=duration_ms,
            **kwargs
        )

    def log_graph_execution(self, current_stage: str, action: str, **kwargs):
        """记录图执行日志"""
        self.info(
            f"Graph execution: {action} at {current_stage}",
            current_stage=current_stage,
            action=action,
            **kwargs
        )

    def log_api_request(self, method: str, endpoint: str, user_id: str = None, **kwargs):
        """记录API请求日志"""
        self.info(
            f"API request: {method} {endpoint}",
            method=method,
            endpoint=endpoint,
            user_id=user_id,
            **kwargs
        )

    def log_project_action(self, project_id: str, action: str, **kwargs):
        """记录项目操作日志"""
        self.info(
            f"Project action: {action} for {project_id}",
            project_id=project_id,
            action=action,
            **kwargs
        )


def setup_logging():
    """设置日志系统"""
    config = LoggingSettings.get_log_config()

    # 创建根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, config["level"]))

    # 清除现有处理器
    root_logger.handlers.clear()

    # 创建控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)

    # 选择格式化器
    if config["format"] == "json":
        formatter = JSONFormatter()
    else:
        formatter = TextFormatter()

    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # 设置第三方库的日志级别
    logging.getLogger("langchain").setLevel(logging.WARNING)
    logging.getLogger("langgraph").setLevel(logging.WARNING)
    logging.getLogger("motor").setLevel(logging.WARNING)
    logging.getLogger("beanie").setLevel(logging.WARNING)

    return root_logger


def get_logger(name: str) -> StructuredLogger:
    """获取结构化日志记录器"""
    return StructuredLogger(name)


# 预定义的日志记录器
app_logger = get_logger("app")
api_logger = get_logger("api")
ai_logger = get_logger("ai")
graph_logger = get_logger("graph")
db_logger = get_logger("db")


# 日志装饰器
def log_function_calls(logger: StructuredLogger = None):
    """记录函数调用的装饰器"""
    if logger is None:
        logger = get_logger("function")

    def decorator(func):
        def wrapper(*args, **kwargs):
            logger.debug(f"Calling function: {func.__name__}")
            try:
                result = func(*args, **kwargs)
                logger.debug(f"Function {func.__name__} completed successfully")
                return result
            except Exception as e:
                logger.error(f"Function {func.__name__} failed", error=str(e))
                raise

        return wrapper
    return decorator


def log_async_function_calls(logger: StructuredLogger = None):
    """记录异步函数调用的装饰器"""
    if logger is None:
        logger = get_logger("async_function")

    def decorator(func):
        async def wrapper(*args, **kwargs):
            logger.debug(f"Calling async function: {func.__name__}")
            try:
                result = await func(*args, **kwargs)
                logger.debug(f"Async function {func.__name__} completed successfully")
                return result
            except Exception as e:
                logger.error(f"Async function {func.__name__} failed", error=str(e))
                raise

        return wrapper
    return decorator


# 性能监控装饰器
def log_performance(logger: StructuredLogger = None):
    """记录性能的装饰器"""
    if logger is None:
        logger = get_logger("performance")

    def decorator(func):
        def wrapper(*args, **kwargs):
            import time
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                logger.info(
                    f"Performance: {func.__name__}",
                    function=func.__name__,
                    duration_ms=int(duration * 1000),
                    success=True
                )
                return result
            except Exception as e:
                duration = time.time() - start_time
                logger.error(
                    f"Performance: {func.__name__}",
                    function=func.__name__,
                    duration_ms=int(duration * 1000),
                    success=False,
                    error=str(e)
                )
                raise

        return wrapper
    return decorator


def log_async_performance(logger: StructuredLogger = None):
    """记录异步性能的装饰器"""
    if logger is None:
        logger = get_logger("performance")

    def decorator(func):
        async def wrapper(*args, **kwargs):
            import time
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                duration = time.time() - start_time
                logger.info(
                    f"Performance: {func.__name__}",
                    function=func.__name__,
                    duration_ms=int(duration * 1000),
                    success=True
                )
                return result
            except Exception as e:
                duration = time.time() - start_time
                logger.error(
                    f"Performance: {func.__name__}",
                    function=func.__name__,
                    duration_ms=int(duration * 1000),
                    success=False,
                    error=str(e)
                )
                raise

        return wrapper
    return decorator