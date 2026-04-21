"""
标签提取器 - 自动为数据记录打标签
"""
import re
from typing import List, Dict, Any, Optional

from ..models.tags import (
    TAG_SYSTEM,
    TrickType,
    CrimeMethod,
    PoisonCategory,
    ForensicKnowledge,
    MotiveType,
    extract_tags_from_text,
    find_tag_alias,
)


class TagExtractor:
    """标签提取器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.min_confidence = self.config.get("min_confidence", 0.5)
        
        self._build_keyword_maps()

    def _build_keyword_maps(self) -> None:
        """构建关键词映射"""
        self.trick_keywords = {
            TrickType.ROOM_TRICK: ["密室", "密闭", "锁门", "无法进出", "封闭房间"],
            TrickType.ALIBI_TRICK: ["不在场证明", "不在场", "时间差", "时刻表", "列车"],
            TrickType.IDENTITY_TRICK: ["身份", "冒充", "替身", "双胞胎", "伪装身份"],
            TrickType.TIME_TRICK: ["时间", "时刻", "时钟", "时间差", "时差"],
            TrickType.BODY_TRICK: ["尸体", "尸体处理", "尸体移动", "尸体隐藏", "分尸"],
            TrickType.PSYCHOLOGY_TRICK: ["心理", "暗示", "误导", "催眠", "心理盲点"],
            TrickType.NARRATIVE_TRICK: ["叙述", "视角", "第一人称", "不可靠叙述"],
            TrickType.MURDER_EXCHANGE: ["交换杀人", "互换", "约定杀人"],
            TrickType.FAKE_DEATH: ["假死", "装死", "伪造死亡", "诈死"],
            TrickType.DISGUISE_TRICK: ["伪装", "化妆", "变装", "易容"],
            TrickType.TRAP_TRICK: ["陷阱", "机关", "装置", "自动"],
            TrickType.POISON_TRICK: ["毒杀", "投毒", "下毒", "毒药"],
            TrickType.WEAPON_TRICK: ["凶器", "武器", "作案工具"],
            TrickType.WITNESS_TRICK: ["证人", "目击", "证词", "证言"],
            TrickType.EVIDENCE_TRICK: ["证据", "伪造证据", "销毁证据", "栽赃"],
        }
        
        self.crime_keywords = {
            CrimeMethod.POISONING: ["投毒", "毒杀", "下毒", "中毒死亡"],
            CrimeMethod.STABBING: ["刺杀", "刺死", "刀伤", "捅死"],
            CrimeMethod.BLUNT_FORCE: ["钝器", "击打", "重击", "锤杀"],
            CrimeMethod.STRANGULATION: ["勒死", "勒杀", "窒息", "绞杀"],
            CrimeMethod.DROWNING: ["溺死", "淹死", "溺水"],
            CrimeMethod.BURNING: ["烧死", "焚尸", "火灾"],
            CrimeMethod.SHOOTING: ["枪杀", "枪击", "射击"],
            CrimeMethod.SUFFOCATION: ["窒息", "闷死", "捂死"],
            CrimeMethod.FALLING: ["高坠", "坠楼", "摔死"],
            CrimeMethod.ELECTROCUTION: ["电击", "触电"],
            CrimeMethod.FREEZING: ["冻死", "低温"],
            CrimeMethod.MEDICAL: ["医疗", "手术", "药物"],
            CrimeMethod.VEHICLE: ["车祸", "交通事故", "碾压"],
        }
        
        self.poison_keywords = {
            PoisonCategory.CYANIDE: ["氰化物", "氰化钾", "氰化钠", "氰"],
            PoisonCategory.ARSENIC: ["砷", "砒霜", "三氧化二砷"],
            PoisonCategory.PESTICIDE: ["农药", "敌敌畏", "百草枯", "有机磷"],
            PoisonCategory.DRUGS: ["药物", "安眠药", "镇静剂", "巴比妥"],
            PoisonCategory.PLANT_TOXIN: ["植物毒素", "乌头", "马钱子", "蓖麻"],
            PoisonCategory.ANIMAL_TOXIN: ["蛇毒", "河豚", "蜘蛛毒", "动物毒素"],
            PoisonCategory.HEAVY_METAL: ["重金属", "铅", "汞", "铊", "镉"],
            PoisonCategory.GAS: ["一氧化碳", "氯气", "毒气"],
            PoisonCategory.CHEMICAL: ["化学毒物", "化学品"],
            PoisonCategory.FOOD_POISON: ["食物中毒", "蘑菇", "变质"],
            PoisonCategory.ALCOHOL: ["酒精", "乙醇", "甲醇"],
            PoisonCategory.NARCOTIC: ["麻醉剂", "麻醉药", "麻醉"],
        }
        
        self.forensic_keywords = {
            ForensicKnowledge.DEATH_TIME: ["死亡时间", "推断死亡", "死后时间"],
            ForensicKnowledge.CAUSE_OF_DEATH: ["死因", "死亡原因", "致死原因"],
            ForensicKnowledge.AUTOPSY: ["尸检", "解剖", "尸体检验"],
            ForensicKnowledge.BLOOD_ANALYSIS: ["血迹", "血型", "血液分析"],
            ForensicKnowledge.FINGERPRINT: ["指纹", "指纹鉴定"],
            ForensicKnowledge.DNA_TEST: ["DNA", "基因", "遗传物质"],
            ForensicKnowledge.WOUND_ANALYSIS: ["伤痕", "伤口", "创伤"],
            ForensicKnowledge.TOXICOLOGY: ["毒物检测", "毒理", "毒物分析"],
            ForensicKnowledge.TRACE_EVIDENCE: ["痕迹", "微量物证", "纤维"],
            ForensicKnowledge.BODY_CHANGES: ["尸斑", "尸僵", "尸温", "尸体现象"],
            ForensicKnowledge.IDENTITY: ["身份识别", "身份鉴定", "个人识别"],
            ForensicKnowledge.WEAPON_IDENTIFICATION: ["凶器鉴定", "作案工具"],
            ForensicKnowledge.SCENE_INVESTIGATION: ["现场勘查", "案发现场"],
        }
        
        self.motive_keywords = {
            MotiveType.MONEY: ["金钱", "财产", "遗产", "保险金", "债务"],
            MotiveType.LOVE: ["爱情", "恋爱", "情杀", "感情"],
            MotiveType.REVENGE: ["复仇", "报仇", "仇恨", "报复"],
            MotiveType.JEALOUSY: ["嫉妒", "妒忌", "吃醋"],
            MotiveType.POWER: ["权力", "地位", "职位", "继承"],
            MotiveType.FEAR: ["恐惧", "害怕", "威胁", "被杀"],
            MotiveType.PROTECTION: ["保护", "守护", "救人"],
            MotiveType.INSANITY: ["精神", "疯狂", "变态", "心理异常"],
            MotiveType.ACCIDENT: ["意外", "过失", "误杀"],
            MotiveType.SELF_DEFENSE: ["自卫", "正当防卫", "防卫"],
            MotiveType.HONOR: ["名誉", "声誉", "面子"],
            MotiveType.FAMILY: ["家庭", "亲人", "子女"],
            MotiveType.BLACKMAIL: ["勒索", "被勒索", "敲诈"],
            MotiveType.SECRET: ["秘密", "隐私", "隐瞒"],
            MotiveType.IDEOLOGY: ["信仰", "理想", "主义"],
        }

    def extract_tags(self, title: str, content: str, data_type: str) -> List[str]:
        """提取标签"""
        text = f"{title} {content}".lower()
        tags = set()
        
        if data_type == "trick":
            tags.update(self._extract_by_keywords(text, self.trick_keywords))
            tags.update(self._extract_by_keywords(text, self.crime_keywords))
            tags.update(self._extract_by_keywords(text, self.motive_keywords))
        
        elif data_type == "poison":
            tags.update(self._extract_by_keywords(text, self.poison_keywords))
            tags.update(self._extract_by_keywords(text, self.crime_keywords))
        
        elif data_type == "forensic":
            tags.update(self._extract_by_keywords(text, self.forensic_keywords))
            tags.update(self._extract_by_keywords(text, self.crime_keywords))
        
        extracted = extract_tags_from_text(text)
        for category_tags in extracted.values():
            tags.update(category_tags)
        
        return list(tags)

    def _extract_by_keywords(
        self, 
        text: str, 
        keyword_map: Dict[Any, List[str]]
    ) -> List[str]:
        """根据关键词提取标签"""
        tags = []
        for tag_enum, keywords in keyword_map.items():
            for keyword in keywords:
                if keyword in text:
                    tags.append(tag_enum.value)
                    break
        return tags

    def get_tag_suggestions(self, text: str) -> Dict[str, List[str]]:
        """获取标签建议"""
        suggestions = {}
        
        suggestions["trick_type"] = self._extract_by_keywords(text, self.trick_keywords)
        suggestions["crime_method"] = self._extract_by_keywords(text, self.crime_keywords)
        suggestions["poison_category"] = self._extract_by_keywords(text, self.poison_keywords)
        suggestions["forensic_knowledge"] = self._extract_by_keywords(text, self.forensic_keywords)
        suggestions["motive_type"] = self._extract_by_keywords(text, self.motive_keywords)
        
        return {k: v for k, v in suggestions.items() if v}
