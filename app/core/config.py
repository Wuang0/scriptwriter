#config.py
"""配置管理模块"""

try:
    from pydantic_settings import BaseSettings
    from pydantic import Field
except ImportError:
    from pydantic import BaseSettings, Field
from typing import Optional


class Settings(BaseSettings):
    """应用配置类"""

    # AI模型配置
    zhipu_api_key: str
    zhipu_api_base: Optional[str] = None  # 留空使用默认值
    zhipu_model: str = "glm-4.7"
    zhipu_temperature: float = 0.7
    zhipu_timeout: int = 300

    # 数据库配置
    mongo_connection_string: str
    mongo_database_name: str = "scriptwriter"
    mongo_timeout: int = 30

    # 应用配置
    app_name: str = "AI Scriptwriter MVP"
    app_version: str = "1.0.0"
    debug: bool = False

    # CORS配置
    allowed_origins: list = Field(
        default_factory=lambda: [
            "http://localhost",
            "http://localhost:3000",
            "http://localhost:5173",
            "http://localhost:8080"
        ]
    )

    # 日志配置
    log_level: str = "INFO"
    log_format: str = "json"  # "json" or "text"

    # 安全配置
    secret_key: Optional[str] = None
    access_token_expire_minutes: int = 30

    # 性能配置
    max_concurrent_requests: int = 10
    request_timeout: int = 300

    # 速率限制配置
    rate_limit_interval: float = 10.0
    rate_limit_max_retries: int = 5
    rate_limit_base_wait_time: float = 30.0
    rate_limit_lock_file: Optional[str] = None

    # 世界观配置
    worldview_core_elements: str = "时间轮回、执念、探寻真相"

    # JSON解析默认值配置
    trick_default_murder_method: str = "待补充"
    trick_default_mystery_core: str = "待补充"
    trick_default_key_clues: list = Field(
        default_factory=lambda: ["线索1", "线索2", "线索3", "线索4"]
    )
    trick_default_red_herrings: list = Field(
        default_factory=lambda: ["误导1", "误导2", "误导3", "误导4"]
    )
    trick_default_motivation: str = "待补充"
    trick_default_opportunity: str = "待补充"
    trick_default_cover_story: str = "待补充"

    clue_default_public_clues: list = Field(
        default_factory=lambda: [
            "公共线索1：现场发现的一枚纽扣",
            "公共线索2：地上的拖拽痕迹",
            "公共线索3：破碎的茶杯",
            "公共线索4：窗户上的指纹"
        ]
    )
    script_default_setting: str = "待补充，请根据世界观设定具体背景"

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
        config = {
            "model": settings.zhipu_model,
            "temperature": settings.zhipu_temperature,
            "api_key": settings.zhipu_api_key,
            "timeout": settings.zhipu_timeout
        }
        if settings.zhipu_api_base:
            api_base = settings.zhipu_api_base
            if not api_base.endswith("/chat/completions"):
                api_base = api_base.rstrip("/") + "/chat/completions"
            config["zhipuai_api_base"] = api_base
        return config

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


class RateLimitSettings:
    """速率限制配置
    
    注意：当前实现使用进程内锁，仅适用于单进程部署。
    在多进程部署时，每个进程有独立的速率限制状态，可能导致总体请求速率超过预期。
    
    多进程部署建议：
    1. 使用外部 API 网关（如 Kong, Nginx）进行速率限制
    2. 配置 rate_limit_lock_file 使用文件锁实现跨进程同步
    3. 使用 Redis 等分布式存储实现共享状态
    """

    @staticmethod
    def get_interval() -> float:
        """获取请求间隔时间（秒）"""
        return settings.rate_limit_interval

    @staticmethod
    def get_max_retries() -> int:
        """获取最大重试次数"""
        return settings.rate_limit_max_retries

    @staticmethod
    def get_base_wait_time() -> float:
        """获取基础等待时间（秒）"""
        return settings.rate_limit_base_wait_time

    @staticmethod
    def get_lock_file() -> Optional[str]:
        """获取跨进程锁文件路径
        
        如果配置了此路径，将使用文件锁实现跨进程速率限制。
        注意：文件锁在 Windows 和 Unix 系统上的行为可能不同。
        """
        return settings.rate_limit_lock_file


# 剧本创作配置类
class ScriptCreationSettings:
    """剧本创作配置"""

    @staticmethod
    def get_worldview_core_elements() -> str:
        """获取世界观核心元素"""
        return settings.worldview_core_elements


# JSON 默认值配置类
class DefaultValuesSettings:
    """JSON 解析默认值配置"""

    @staticmethod
    def get_trick_defaults() -> dict:
        """获取诡计设计的默认值"""
        return {
            "murder_method": settings.trick_default_murder_method,
            "mystery_core": settings.trick_default_mystery_core,
            "key_clues": settings.trick_default_key_clues,
            "red_herrings": settings.trick_default_red_herrings,
            "timeline": [
                {"time": "时间点1", "event": "事件1"},
                {"time": "时间点2", "event": "事件2"},
                {"time": "时间点3", "event": "事件3"},
                {"time": "时间点4", "event": "事件4"}
            ],
            "motivation": settings.trick_default_motivation,
            "opportunity": settings.trick_default_opportunity,
            "cover_story": settings.trick_default_cover_story
        }

    @staticmethod
    def get_clue_defaults() -> dict:
        """获取线索设计的默认值"""
        return {
            "public_clues": settings.clue_default_public_clues,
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

    @staticmethod
    def get_script_defaults() -> dict:
        """获取剧本创作的默认值"""
        return {
            "game_info": {
                "title": "神秘谋杀案",
                "duration": "3-4小时",
                "player_count": "6人",
                "difficulty": "中等",
                "theme": "推理"
            },
            "story_background": {
                "setting": settings.script_default_setting,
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

    @staticmethod
    def get_review_defaults() -> dict:
        """获取审查的默认值"""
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
                    "cleverness": "诡计设计中等以上",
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