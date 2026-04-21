"""
悬疑推理领域标签体系
"""
from enum import Enum
from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass, field


class TrickType(str, Enum):
    """诡计类型"""
    
    ROOM_TRICK = "密室诡计"
    ALIBI_TRICK = "不在场证明"
    IDENTITY_TRICK = "身份诡计"
    TIME_TRICK = "时间诡计"
    BODY_TRICK = "尸体诡计"
    PSYCHOLOGY_TRICK = "心理诡计"
    NARRATIVE_TRICK = "叙述性诡计"
    MURDER_EXCHANGE = "交换杀人"
    FAKE_DEATH = "假死诡计"
    DISGUISE_TRICK = "伪装诡计"
    TRAP_TRICK = "陷阱诡计"
    POISON_TRICK = "毒杀诡计"
    WEAPON_TRICK = "凶器诡计"
    WITNESS_TRICK = "证人诡计"
    EVIDENCE_TRICK = "证据诡计"


class CrimeMethod(str, Enum):
    """作案方式"""
    
    POISONING = "投毒"
    STABBING = "刺杀"
    BLUNT_FORCE = "钝器击打"
    STRANGULATION = "勒杀"
    DROWNING = "溺杀"
    BURNING = "烧死"
    SHOOTING = "枪杀"
    SUFFOCATION = "窒息"
    FALLING = "高坠"
    ELECTROCUTION = "电击"
    FREEZING = "冷冻"
    STARVATION = "饥饿"
    DEHYDRATION = "脱水"
    MEDICAL = "医疗手段"
    VEHICLE = "交通工具"


class PoisonCategory(str, Enum):
    """毒物类别"""
    
    CYANIDE = "氰化物"
    ARSENIC = "砷化物"
    PESTICIDE = "农药"
    DRUGS = "药物"
    PLANT_TOXIN = "植物毒素"
    ANIMAL_TOXIN = "动物毒素"
    HEAVY_METAL = "重金属"
    GAS = "有毒气体"
    CHEMICAL = "化学毒物"
    FOOD_POISON = "食物中毒"
    ALCOHOL = "酒精"
    NARCOTIC = "麻醉剂"


class ForensicKnowledge(str, Enum):
    """法医知识"""
    
    DEATH_TIME = "死亡时间推断"
    CAUSE_OF_DEATH = "死因鉴定"
    AUTOPSY = "尸体检验"
    BLOOD_ANALYSIS = "血迹分析"
    FINGERPRINT = "指纹鉴定"
    DNA_TEST = "DNA鉴定"
    WOUND_ANALYSIS = "伤痕分析"
    TOXICOLOGY = "毒物检测"
    TRACE_EVIDENCE = "痕迹检验"
    TIME_OF_DEATH = "死亡时间"
    BODY_CHANGES = "尸体现象"
    IDENTITY = "身份识别"
    WEAPON_IDENTIFICATION = "凶器鉴定"
    SCENE_INVESTIGATION = "现场勘查"


class MotiveType(str, Enum):
    """人物动机"""
    
    MONEY = "金钱"
    LOVE = "爱情"
    REVENGE = "复仇"
    JEALOUSY = "嫉妒"
    POWER = "权力"
    FEAR = "恐惧"
    PROTECTION = "保护"
    INSANITY = "精神异常"
    ACCIDENT = "意外"
    SELF_DEFENSE = "自卫"
    HONOR = "名誉"
    FAMILY = "家庭"
    BLACKMAIL = "被勒索"
    SECRET = "保守秘密"
    IDEOLOGY = "意识形态"


@dataclass
class TagCategory:
    """标签分类"""
    name: str
    description: str
    tags: List[str]
    aliases: Dict[str, str] = field(default_factory=dict)


TAG_SYSTEM: Dict[str, TagCategory] = {
    "trick_type": TagCategory(
        name="诡计类型",
        description="推理小说中的诡计分类",
        tags=[t.value for t in TrickType],
        aliases={
            "密室": "密室诡计",
            "不在场": "不在场证明",
            "身份": "身份诡计",
            "时间": "时间诡计",
            "尸体": "尸体诡计",
            "心理": "心理诡计",
            "叙述": "叙述性诡计",
        }
    ),
    "crime_method": TagCategory(
        name="作案方式",
        description="犯罪实施的具体手段",
        tags=[m.value for m in CrimeMethod],
        aliases={
            "毒杀": "投毒",
            "刺": "刺杀",
            "打": "钝器击打",
            "勒": "勒杀",
            "溺": "溺杀",
            "烧": "烧死",
            "枪": "枪杀",
        }
    ),
    "poison_category": TagCategory(
        name="毒物类别",
        description="毒物的分类体系",
        tags=[p.value for p in PoisonCategory],
        aliases={
            "氰": "氰化物",
            "砷": "砷化物",
            "农药": "农药",
            "药": "药物",
            "植物": "植物毒素",
            "动物": "动物毒素",
            "金属": "重金属",
        }
    ),
    "forensic_knowledge": TagCategory(
        name="法医知识",
        description="法医学相关知识",
        tags=[f.value for f in ForensicKnowledge],
        aliases={
            "死亡时间": "死亡时间推断",
            "死因": "死因鉴定",
            "尸检": "尸体检验",
            "血": "血迹分析",
            "指纹": "指纹鉴定",
            "DNA": "DNA鉴定",
            "伤": "伤痕分析",
        }
    ),
    "motive_type": TagCategory(
        name="人物动机",
        description="犯罪动机分类",
        tags=[m.value for m in MotiveType],
        aliases={
            "钱": "金钱",
            "爱": "爱情",
            "仇": "复仇",
            "妒": "嫉妒",
            "权": "权力",
            "怕": "恐惧",
        }
    ),
}


def get_all_tags() -> List[str]:
    """获取所有标签"""
    tags = []
    for category in TAG_SYSTEM.values():
        tags.extend(category.tags)
    return tags


def get_tags_by_category(category_name: str) -> List[str]:
    """获取指定分类的标签"""
    category = TAG_SYSTEM.get(category_name)
    return category.tags if category else []


def find_tag_alias(text: str) -> Optional[str]:
    """查找标签别名"""
    text_lower = text.lower()
    for category in TAG_SYSTEM.values():
        for alias, tag in category.aliases.items():
            if alias in text_lower:
                return tag
    return None


def extract_tags_from_text(text: str) -> Dict[str, List[str]]:
    """从文本中提取标签"""
    result = {}
    text_lower = text.lower()
    
    for category_name, category in TAG_SYSTEM.items():
        found_tags = []
        
        for tag in category.tags:
            if tag in text_lower:
                found_tags.append(tag)
        
        for alias, tag in category.aliases.items():
            if alias in text_lower and tag not in found_tags:
                found_tags.append(tag)
        
        if found_tags:
            result[category_name] = found_tags
    
    return result


def get_tag_category(tag: str) -> Optional[str]:
    """获取标签所属分类"""
    for category_name, category in TAG_SYSTEM.items():
        if tag in category.tags:
            return category_name
    return None


def validate_tags(tags: List[str]) -> Dict[str, Any]:
    """验证标签列表"""
    all_tags = get_all_tags()
    valid_tags = []
    invalid_tags = []
    
    for tag in tags:
        if tag in all_tags:
            valid_tags.append(tag)
        else:
            alias = find_tag_alias(tag)
            if alias:
                valid_tags.append(alias)
            else:
                invalid_tags.append(tag)
    
    return {
        "valid": valid_tags,
        "invalid": invalid_tags,
        "valid_count": len(valid_tags),
        "invalid_count": len(invalid_tags),
    }


def get_tag_statistics(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """统计标签分布"""
    stats = {
        "total_records": len(records),
        "categories": {},
        "top_tags": [],
    }
    
    tag_counts: Dict[str, int] = {}
    
    for category_name in TAG_SYSTEM:
        stats["categories"][category_name] = {}
    
    for record in records:
        tags = record.get("tags", [])
        for tag in tags:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
            category = get_tag_category(tag)
            if category:
                stats["categories"][category][tag] = stats["categories"][category].get(tag, 0) + 1
    
    sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)
    stats["top_tags"] = sorted_tags[:20]
    
    return stats
