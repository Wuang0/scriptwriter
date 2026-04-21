#state.py
from typing import TypedDict, Dict, Optional, List, Literal
from enum import Enum


class StageData(TypedDict):
    """用于存储每个创作阶段的数据"""
    draft: Optional[str]
    final: Optional[str]
    feedback: Optional[str]


class ProjectStage(str, Enum):
    """创作阶段枚举"""
    WORLDVIEW = "worldview"
    CHARACTERS = "characters"
    TRICK = "trick"
    CLUES = "clues"
    SCRIPT = "script"
    REVIEW = "review"
    COMPLETED = "completed"


class EraType(str, Enum):
    """时代背景类型"""
    ANCIENT = "古代"
    MING_QING = "明清"
    REPUBLIC = "民国"
    MODERN = "现代"
    FUTURE = "未来"
    CYBERPUNK = "赛博朋克"
    FANTASY = "奇幻"
    OTHER = "其他"


class LocationType(str, Enum):
    """地点类型"""
    MANSION = "庄园"
    HOTEL = "酒店"
    SCHOOL = "学校"
    HOSPITAL = "医院"
    TEMPLE = "寺庙"
    VILLAGE = "村庄"
    CITY = "城市"
    ISLAND = "岛屿"
    TRAIN = "列车"
    SHIP = "轮船"
    OTHER = "其他"


class PlotStyle(str, Enum):
    """剧情风格"""
    CLASSIC = "经典推理"
    SUSPENSE = "悬疑惊悚"
    HORROR = "恐怖"
    COMEDY = "喜剧"
    ROMANCE = "爱情"
    POLITICS = "权谋"
    SUPERNATURAL = "超自然"
    PSYCHOLOGICAL = "心理"
    OTHER = "其他"


class DifficultyLevel(str, Enum):
    """难度等级"""
    EASY = "简单"
    MEDIUM = "中等"
    HARD = "困难"
    EXPERT = "专家"


class RoleFunction(str, Enum):
    """角色功能类型"""
    KILLER = "凶手"
    DETECTIVE = "侦探"
    RED_HERRING = "误导位"
    KEY_WITNESS = "关键证人"
    SUSPECT = "嫌疑人"
    BYSTANDER = "旁观者"


class CharacterRoleConfig(TypedDict, total=False):
    """单个角色配置"""
    name: str
    function: str
    secret: Optional[str]
    motivation: Optional[str]
    stance: Optional[str]


class CharacterConfig(TypedDict, total=False):
    """角色配置参数"""
    player_count: int
    role_distribution: Optional[List[CharacterRoleConfig]]
    special_requirements: Optional[str]
    relationship_complexity: str
    generate_backstory: bool


class TrickType(str, Enum):
    """诡计类型"""
    LOCKED_ROOM = "密室诡计"
    ALIBI = "不在场证明"
    POISON = "毒杀诡计"
    DISGUISE = "伪装诡计"
    PSYCHOLOGICAL = "心理诡计"
    TIMING = "时间诡计"
    MECHANICAL = "机械诡计"
    OTHER = "其他"


class TrickConfig(TypedDict, total=False):
    """诡计配置参数"""
    trick_type: str
    difficulty: str
    use_rag: bool
    special_requirements: Optional[str]
    rag_context: Optional[str]


class ClueLayer(str, Enum):
    """线索层次"""
    SURFACE = "表层"
    DEEP = "深层"
    CORE = "核心"


class ClueDistributionType(str, Enum):
    """线索分配类型"""
    PUBLIC = "公共线索"
    PRIVATE = "私有线索"
    SCENE = "场景线索"
    TIMELINE = "时间线线索"


class ClueConfig(TypedDict, total=False):
    """线索配置参数"""
    clue_count: int
    layer_distribution: Optional[dict]
    special_requirements: Optional[str]
    balance_control: bool


class ScriptRoleConfig(TypedDict, total=False):
    """角色剧本配置"""
    role_name: str
    include_personal_story: bool
    include_secrets: bool
    include_objectives: bool
    include_task_guidance: bool
    word_count_min: int
    word_count_max: int


class ScriptConfig(TypedDict, total=False):
    """剧本配置参数"""
    generate_individual_scripts: bool
    role_configs: Optional[List[ScriptRoleConfig]]
    include_timeline: bool
    include_story_background: bool
    include_game_rules: bool
    special_requirements: Optional[str]


class ReviewCheckType(str, Enum):
    """审查检查类型"""
    TIMELINE = "时间线校验"
    CHARACTER_BEHAVIOR = "角色行为校验"
    MURDER_PROCESS = "作案过程校验"
    DEATH_TIME = "死亡时间校验"
    EVIDENCE_CHAIN = "证据链校验"
    CAUSALITY = "因果关系校验"
    SETTING_CONFLICT = "设定冲突校验"


class ReviewConfig(TypedDict, total=False):
    """审查配置参数"""
    check_types: List[str]
    strict_mode: bool
    check_timeline_paradox: bool
    check_causality_conflict: bool
    check_setting_conflict: bool
    check_evidence_chain: bool
    check_character_behavior: bool
    special_requirements: Optional[str]


class WorldviewConfig(TypedDict, total=False):
    """世界观配置参数"""
    theme: str
    era: str
    era_detail: Optional[str]
    location_type: str
    location_name: Optional[str]
    plot_style: str
    difficulty: str
    player_count: int
    special_elements: Optional[List[str]]
    additional_requirements: Optional[str]
    rag_context: Optional[str]


class ScriptState(TypedDict, total=False):
    """定义整个图的共享状态"""
    project_id: Optional[str]
    initial_prompt: str
    
    worldview_config: Optional[WorldviewConfig]
    character_config: Optional[CharacterConfig]
    trick_config: Optional[TrickConfig]
    clue_config: Optional[ClueConfig]
    script_config: Optional[ScriptConfig]
    review_config: Optional[ReviewConfig]

    worldview: StageData
    characters: StageData
    trick: StageData
    clues: StageData
    script: StageData
    review: StageData

    current_stage: Literal["worldview", "characters", "trick", "clues", "script", "review", "completed"]
    decision: Optional[str]
    error: Optional[str]

    created_at: Optional[str]
    updated_at: Optional[str]


def get_initial_state(
    prompt: str,
    project_id: Optional[str] = None,
    worldview_config: Optional[WorldviewConfig] = None,
    character_config: Optional[CharacterConfig] = None,
    trick_config: Optional[TrickConfig] = None,
    clue_config: Optional[ClueConfig] = None,
    script_config: Optional[ScriptConfig] = None,
    review_config: Optional[ReviewConfig] = None,
) -> ScriptState:
    """创建初始状态，确保所有必需字段都被初始化"""
    from datetime import datetime

    return {
        "project_id": project_id,
        "initial_prompt": prompt,
        "worldview_config": worldview_config,
        "character_config": character_config,
        "trick_config": trick_config,
        "clue_config": clue_config,
        "script_config": script_config,
        "review_config": review_config,
        "worldview": {"draft": None, "final": None, "feedback": None},
        "characters": {"draft": None, "final": None, "feedback": None},
        "trick": {"draft": None, "final": None, "feedback": None},
        "clues": {"draft": None, "final": None, "feedback": None},
        "script": {"draft": None, "final": None, "feedback": None},
        "review": {"draft": None, "final": None, "feedback": None},
        "current_stage": ProjectStage.WORLDVIEW,
        "decision": None,
        "error": None,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }


def get_stage_order() -> List[ProjectStage]:
    """获取创作阶段的执行顺序"""
    return [
        ProjectStage.WORLDVIEW,
        ProjectStage.CHARACTERS,
        ProjectStage.TRICK,
        ProjectStage.CLUES,
        ProjectStage.SCRIPT,
        ProjectStage.REVIEW
    ]


def get_next_stage(current_stage: ProjectStage) -> Optional[ProjectStage]:
    """获取下一个创作阶段"""
    stages = get_stage_order()
    try:
        current_index = stages.index(current_stage)
        if current_index < len(stages) - 1:
            return stages[current_index + 1]
        return ProjectStage.COMPLETED
    except ValueError:
        return ProjectStage.WORLDVIEW


def create_worldview_config(
    theme: str,
    era: str = "现代",
    era_detail: Optional[str] = None,
    location_type: str = "庄园",
    location_name: Optional[str] = None,
    plot_style: str = "经典推理",
    difficulty: str = "中等",
    player_count: int = 5,
    special_elements: Optional[List[str]] = None,
    additional_requirements: Optional[str] = None,
) -> WorldviewConfig:
    """创建世界观配置"""
    return {
        "theme": theme,
        "era": era,
        "era_detail": era_detail,
        "location_type": location_type,
        "location_name": location_name,
        "plot_style": plot_style,
        "difficulty": difficulty,
        "player_count": player_count,
        "special_elements": special_elements,
        "additional_requirements": additional_requirements,
    }


def create_character_config(
    player_count: int = 5,
    role_distribution: Optional[List[CharacterRoleConfig]] = None,
    special_requirements: Optional[str] = None,
    relationship_complexity: str = "复杂",
    generate_backstory: bool = True,
) -> CharacterConfig:
    """创建角色配置"""
    return {
        "player_count": player_count,
        "role_distribution": role_distribution,
        "special_requirements": special_requirements,
        "relationship_complexity": relationship_complexity,
        "generate_backstory": generate_backstory,
    }


def create_trick_config(
    trick_type: str = "密室诡计",
    difficulty: str = "中等",
    use_rag: bool = True,
    special_requirements: Optional[str] = None,
) -> TrickConfig:
    """创建诡计配置"""
    return {
        "trick_type": trick_type,
        "difficulty": difficulty,
        "use_rag": use_rag,
        "special_requirements": special_requirements,
    }


def create_clue_config(
    clue_count: int = 10,
    layer_distribution: Optional[dict] = None,
    special_requirements: Optional[str] = None,
    balance_control: bool = True,
) -> ClueConfig:
    """创建线索配置"""
    return {
        "clue_count": clue_count,
        "layer_distribution": layer_distribution or {
            "表层": 0.3,
            "深层": 0.4,
            "核心": 0.3,
        },
        "special_requirements": special_requirements,
        "balance_control": balance_control,
    }


def create_script_role_config(
    role_name: str,
    include_personal_story: bool = True,
    include_secrets: bool = True,
    include_objectives: bool = True,
    include_task_guidance: bool = True,
    word_count_min: int = 800,
    word_count_max: int = 1500,
) -> ScriptRoleConfig:
    """创建角色剧本配置"""
    return {
        "role_name": role_name,
        "include_personal_story": include_personal_story,
        "include_secrets": include_secrets,
        "include_objectives": include_objectives,
        "include_task_guidance": include_task_guidance,
        "word_count_min": word_count_min,
        "word_count_max": word_count_max,
    }


def create_script_config(
    generate_individual_scripts: bool = True,
    role_configs: Optional[List[ScriptRoleConfig]] = None,
    include_timeline: bool = True,
    include_story_background: bool = True,
    include_game_rules: bool = True,
    special_requirements: Optional[str] = None,
) -> ScriptConfig:
    """创建剧本配置"""
    return {
        "generate_individual_scripts": generate_individual_scripts,
        "role_configs": role_configs,
        "include_timeline": include_timeline,
        "include_story_background": include_story_background,
        "include_game_rules": include_game_rules,
        "special_requirements": special_requirements,
    }


def create_review_config(
    check_types: Optional[List[str]] = None,
    strict_mode: bool = True,
    check_timeline_paradox: bool = True,
    check_causality_conflict: bool = True,
    check_setting_conflict: bool = True,
    check_evidence_chain: bool = True,
    check_character_behavior: bool = True,
    special_requirements: Optional[str] = None,
) -> ReviewConfig:
    """创建审查配置"""
    return {
        "check_types": check_types or [
            "时间线校验",
            "角色行为校验",
            "作案过程校验",
            "死亡时间校验",
            "证据链校验",
            "因果关系校验",
            "设定冲突校验",
        ],
        "strict_mode": strict_mode,
        "check_timeline_paradox": check_timeline_paradox,
        "check_causality_conflict": check_causality_conflict,
        "check_setting_conflict": check_setting_conflict,
        "check_evidence_chain": check_evidence_chain,
        "check_character_behavior": check_character_behavior,
        "special_requirements": special_requirements,
    }
