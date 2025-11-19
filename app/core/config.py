#config.py
"""配置管理模块"""

try:
    from pydantic_settings import BaseSettings
except ImportError:
    # Fallback for older versions
    from pydantic import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置类"""

    # AI模型配置
    zhipu_api_key: str
    zhipu_model: str = "glm-4"
    zhipu_temperature: float = 0.7
    zhipu_timeout: int = 60

    # 数据库配置
    mongo_connection_string: str
    mongo_database_name: str = "scriptwriter"
    mongo_timeout: int = 30

    # 应用配置
    app_name: str = "AI Scriptwriter MVP"
    app_version: str = "1.0.0"
    debug: bool = False

    # CORS配置
    allowed_origins: list = [
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080"
    ]

    # 日志配置
    log_level: str = "INFO"
    log_format: str = "json"  # "json" or "text"

    # 安全配置
    secret_key: Optional[str] = None
    access_token_expire_minutes: int = 30

    # 性能配置
    max_concurrent_requests: int = 10
    request_timeout: int = 300

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# 全局配置实例
settings = Settings()


# 数据库配置类
class DatabaseSettings:
    """数据库专用配置"""

    @staticmethod
    def get_connection_string() -> str:
        """获取MongoDB连接字符串"""
        return settings.mongo_connection_string

    @staticmethod
    def get_database_name() -> str:
        """获取数据库名称"""
        return settings.mongo_database_name

    @staticmethod
    def get_client_options() -> dict:
        """获取MongoDB客户端选项"""
        return {
            "serverSelectionTimeoutMS": settings.mongo_timeout * 1000,
            "connectTimeoutMS": settings.mongo_timeout * 1000,
            "socketTimeoutMS": settings.request_timeout * 1000,
        }


# AI模型配置类
class AISettings:
    """AI模型专用配置"""

    @staticmethod
    def get_model_config() -> dict:
        """获取AI模型配置"""
        return {
            "model": settings.zhipu_model,
            "temperature": settings.zhipu_temperature,
            "api_key": settings.zhipu_api_key,
            "timeout": settings.zhipu_timeout
        }

    @staticmethod
    def validate_config() -> bool:
        """验证AI配置是否有效"""
        return bool(settings.zhipu_api_key)


# 日志配置类
class LoggingSettings:
    """日志配置"""

    @staticmethod
    def get_log_config() -> dict:
        """获取日志配置"""
        return {
            "level": settings.log_level,
            "format": settings.log_format,
            "handlers": ["console"]
        }


# 安全配置类
class SecuritySettings:
    """安全配置"""

    @staticmethod
    def get_cors_config() -> dict:
        """获取CORS配置"""
        return {
            "allow_origins": settings.allowed_origins,
            "allow_credentials": True,
            "allow_methods": ["*"],
            "allow_headers": ["*"]
        }

    @staticmethod
    def get_secret_key() -> str:
        """获取密钥"""
        return settings.secret_key or "default-secret-key-change-in-production"


# 环境检查函数
def check_environment():
    """检查环境配置"""
    issues = []

    # 检查必需的环境变量
    if not settings.zhipu_api_key:
        issues.append("ZHIPU_API_KEY is required")

    if not settings.mongo_connection_string:
        issues.append("MONGO_CONNECTION_STRING is required")

    # 检查可选但推荐的环境变量
    if not settings.secret_key and not settings.debug:
        issues.append("SECRET_KEY is recommended for production")

    return issues


# 配置验证函数
def validate_settings():
    """验证所有配置"""
    issues = check_environment()

    if issues:
        error_msg = "Configuration validation failed:\n" + "\n".join(f"- {issue}" for issue in issues)
        raise ValueError(error_msg)

    return True