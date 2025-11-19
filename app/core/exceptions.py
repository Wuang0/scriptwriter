#exceptions.py
"""异常处理模块"""

from typing import Optional, Dict, Any


class ScriptwriterException(Exception):
    """基础异常类"""

    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}


class AIServiceError(ScriptwriterException):
    """AI服务相关错误"""

    def __init__(
        self,
        message: str,
        service: Optional[str] = None,
        model: Optional[str] = None,
        **kwargs
    ):
        super().__init__(message, "AI_SERVICE_ERROR", kwargs)
        self.service = service
        self.model = model


class DatabaseError(ScriptwriterException):
    """数据库相关错误"""

    def __init__(
        self,
        message: str,
        operation: Optional[str] = None,
        collection: Optional[str] = None,
        **kwargs
    ):
        super().__init__(message, "DATABASE_ERROR", kwargs)
        self.operation = operation
        self.collection = collection


class ValidationError(ScriptwriterException):
    """数据验证错误"""

    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        value: Optional[Any] = None,
        **kwargs
    ):
        super().__init__(message, "VALIDATION_ERROR", kwargs)
        self.field = field
        self.value = value


class StateMachineError(ScriptwriterException):
    """状态机相关错误"""

    def __init__(
        self,
        message: str,
        current_state: Optional[str] = None,
        target_state: Optional[str] = None,
        **kwargs
    ):
        super().__init__(message, "STATE_MACHINE_ERROR", kwargs)
        self.current_state = current_state
        self.target_state = target_state


class ProjectError(ScriptwriterException):
    """项目相关错误"""

    def __init__(
        self,
        message: str,
        project_id: Optional[str] = None,
        **kwargs
    ):
        super().__init__(message, "PROJECT_ERROR", kwargs)
        self.project_id = project_id


class PromptError(ScriptwriterException):
    """提示词相关错误"""

    def __init__(
        self,
        message: str,
        stage: Optional[str] = None,
        template: Optional[str] = None,
        **kwargs
    ):
        super().__init__(message, "PROMPT_ERROR", kwargs)
        self.stage = stage
        self.template = template


# 异常处理装饰器
def handle_exceptions(logger=None):
    """异常处理装饰器"""
    if logger is None:
        from .logging import get_logger
        logger = get_logger("exception_handler")

    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except ScriptwriterException as e:
                logger.error(
                    f"Business exception in {func.__name__}",
                    exception_type=type(e).__name__,
                    message=e.message,
                    error_code=e.error_code,
                    details=e.details
                )
                raise
            except Exception as e:
                logger.error(
                    f"Unexpected exception in {func.__name__}",
                    exception_type=type(e).__name__,
                    message=str(e)
                )
                raise ScriptwriterException(
                    f"Unexpected error in {func.__name__}",
                    "UNEXPECTED_ERROR",
                    {"original_error": str(e)}
                )

        return wrapper
    return decorator


def handle_async_exceptions(logger=None):
    """异步异常处理装饰器"""
    if logger is None:
        from .logging import get_logger
        logger = get_logger("exception_handler")

    def decorator(func):
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except ScriptwriterException as e:
                logger.error(
                    f"Business exception in {func.__name__}",
                    exception_type=type(e).__name__,
                    message=e.message,
                    error_code=e.error_code,
                    details=e.details
                )
                raise
            except Exception as e:
                logger.error(
                    f"Unexpected exception in {func.__name__}",
                    exception_type=type(e).__name__,
                    message=str(e)
                )
                raise ScriptwriterException(
                    f"Unexpected error in {func.__name__}",
                    "UNEXPECTED_ERROR",
                    {"original_error": str(e)}
                )

        return wrapper
    return decorator


# 异常恢复策略
class RecoveryStrategy:
    """异常恢复策略基类"""

    def can_recover(self, exception: Exception) -> bool:
        """判断是否可以恢复"""
        return False

    async def recover(self, exception: Exception, context: Dict[str, Any]) -> Any:
        """执行恢复操作"""
        raise NotImplementedError


class AIServiceRecovery(RecoveryStrategy):
    """AI服务异常恢复策略"""

    def can_recover(self, exception: Exception) -> bool:
        return isinstance(exception, AIServiceError)

    async def recover(self, exception: AIServiceError, context: Dict[str, Any]) -> Any:
        """AI服务恢复策略"""
        # 可以实现重试逻辑、降级策略等
        from .logging import get_logger
        logger = get_logger("recovery")

        logger.warning(f"Attempting recovery from AI service error: {exception.message}")

        # 简单的恢复策略：返回默认内容
        return {
            "draft": "AI服务暂时不可用，请稍后重试。",
            "final": None,
            "feedback": None
        }


class ExceptionRecoveryManager:
    """异常恢复管理器"""

    def __init__(self):
        self.strategies = [
            AIServiceRecovery()
        ]

    async def handle_exception(
        self,
        exception: Exception,
        context: Dict[str, Any]
    ) -> Any:
        """处理异常并尝试恢复"""
        from .logging import get_logger
        logger = get_logger("recovery_manager")

        for strategy in self.strategies:
            if strategy.can_recover(exception):
                try:
                    result = await strategy.recover(exception, context)
                    logger.info(f"Successfully recovered from {type(exception).__name__}")
                    return result
                except Exception as recovery_error:
                    logger.error(
                        f"Recovery failed for {type(exception).__name__}",
                        recovery_error=str(recovery_error)
                    )
                    continue

        # 如果没有恢复策略可用，重新抛出异常
        raise exception


# 全局异常恢复管理器
recovery_manager = ExceptionRecoveryManager()