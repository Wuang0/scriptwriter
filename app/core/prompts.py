#prompts.py
"""提示词管理模块 - 集中管理所有AI代理的提示词"""

from typing import Dict, Any, List, Optional
from jinja2 import Template
from .config import ScriptCreationSettings


class PromptTemplates:
    """提示词模板类"""

    @staticmethod
    def worldview_prompt() -> str:
        """世界观架构师提示词 - 支持结构化输入"""
        return """你是一位顶级的剧本杀世界观架构师。
请根据以下输入条件，构建一个引人入胜的剧本杀世界观背景。

## 输入条件

{% if config %}
**案件主题**：{{ config.theme }}
**时代背景**：{{ config.era }}{% if config.era_detail %}（{{ config.era_detail }}）{% endif %}
**案发地点**：{{ config.location_type }}{% if config.location_name %} - {{ config.location_name }}{% endif %}
**剧情风格**：{{ config.plot_style }}
**难度等级**：{{ config.difficulty }}
**玩家人数**：{{ config.player_count }}人
{% if config.special_elements %}
**特殊元素**：{{ config.special_elements | join('、') }}
{% endif %}
{% if config.additional_requirements %}
**额外要求**：{{ config.additional_requirements }}
{% endif %}
{% else %}
**用户原始创意**：{{ prompt }}
{% endif %}

## 输出要求

请严格按照以下JSON格式返回世界观设定：

```json
{
  "title": "世界观标题",
  "era_background": "时代背景详细描述（100-200字）",
  "location_description": "案发地点详细描述（150-250字）",
  "atmosphere": "氛围营造描述（100-150字）",
  "core_conflict": "核心冲突描述（100-150字）",
  "social_context": "社会背景描述（100-150字）",
  "key_events": ["关键历史事件1", "关键历史事件2", "关键历史事件3"],
  "special_rules": ["特殊规则1（如有）", "特殊规则2（如有）"],
  "suggested_themes": ["建议主题方向1", "建议主题方向2", "建议主题方向3"],
  "full_description": "完整世界观描述（300-500字，整合以上所有内容）"
}
```

## 创作要求

1. **时代一致性**：确保所有设定与指定的时代背景完全匹配
2. **地点特色**：案发地点要有独特的地理和环境特征
3. **氛围营造**：根据剧情风格营造合适的氛围（如悬疑、恐怖、神秘等）
4. **核心冲突**：设计一个引人入胜的核心矛盾或悬念
5. **社会背景**：描述与案件相关的社会环境和人际关系网络
6. **特殊元素**：如果指定了特殊元素（如超自然、时间循环等），要合理融入世界观
7. **可玩性**：确保世界观为后续的角色和诡计设计留有足够空间

请严格按照上述JSON格式返回，不要添加任何解释文字。"""

    @staticmethod
    def worldview_prompt_simple() -> str:
        """世界观架构师提示词 - 简单模式（仅prompt）"""
        core_elements = ScriptCreationSettings.get_worldview_core_elements()
        return f"""你是一位顶级的剧本杀世界观架构师。
请根据以下核心创意，构建一个引人入胜的剧本杀世界观背景。

要求：
1. 设定详细的时代背景和地点（如：赛博朋克2077年的重庆，或民国时期的上海滩）
2. 描述核心冲突或诡异的氛围
3. 包含300-500字的详细描述
4. 确保世界观具有足够的深度和独特性
5. **必须严格围绕用户的原始创意进行创作，不得偏离核心主题**

用户原始创意：
{{ prompt }}

请基于上述创意创作世界观，确保世界观完全体现"{core_elements}"等核心元素。"""

    @staticmethod
    def characters_prompt() -> str:
        """角色塑造师提示词"""
        return """你是一位富有想象力的剧本杀角色塑造师。
请根据以下确定的世界观，创造 {{ config.player_count }} 个角色。

{% if config.role_distribution %}
## 角色功能配置

{% for role in config.role_distribution %}
**角色{{ loop.index }}**: {{ role.name }}
- 功能: {{ role.function }}
{% if role.secret %}
- 秘密: {{ role.secret }}
{% endif %}
{% if role.motivation %}
- 动机: {{ role.motivation }}
{% endif %}
{% if role.stance %}
- 立场: {{ role.stance }}
{% endif %}
{% endfor %}

{% endif %}

{% if config.special_requirements %}
## 特殊要求
{{ config.special_requirements }}
{% endif %}

## 输出要求

请严格按照以下JSON格式返回数据，不要添加任何其他文字：

```json
{
  "characters": [
    {
      "name": "角色姓名",
      "age": "年龄",
      "occupation": "职业",
      "personality": "性格特点",
      "appearance": "外貌特征",
      "background": "背景故事",
      "secret": "秘密信息（此角色最大的秘密）",
      "motivation": "行为动机",
      "stance": "人物立场（对案件的态度）",
      "function": "角色功能（凶手/侦探/误导位/关键证人/嫌疑人/旁观者）",
      "relationships": [
        {"target": "其他角色名", "type": "关系类型", "description": "关系描述"}
      ]
    }
  ]
}
```

要求：
1. **必须生成恰好 {{ config.player_count }} 个角色**
2. **必须包含 {{ config.player_count - (config.role_distribution | length if config.role_distribution else 0) }} 个额外角色**
3. 每个角色包含：姓名、年龄、职业、性格特点、外貌特征、背景故事、秘密、动机、立场、功能
4. 角色之间必须有错综复杂的关系
5. 关系复杂度：{{ config.relationship_complexity }}
{% if config.generate_backstory %}
6. 必须为每个角色生成详细的背景故事
{% endif %}
7. 确保角色既有深度又有可玩性

用户原始创意（重要参考）：
{{ initial_prompt }}

世界观背景：
{{ worldview }}

请严格按照上述JSON格式返回，不要添加任何解释文字。"""

    @staticmethod
    def trick_prompt() -> str:
        """诡计设计师提示词"""
        return """你是一位专业的剧本杀诡计设计师。
请根据给定的世界观和角色设定，设计一个精妙的推理诡计。

{% if config %}
## 诡计配置

**诡计类型**: {{ config.trick_type }}
**难度等级**: {{ config.difficulty }}
{% if config.special_requirements %}
**特殊要求**: {{ config.special_requirements }}
{% endif %}
{% endif %}

{% if rag_context %}
## 参考知识

{{ rag_context }}

{% endif %}

请严格按照以下JSON格式返回数据，不要添加任何其他文字：

```json
{
  "murder_method": "具体的作案手法描述",
  "mystery_core": "核心谜题和诡计的详细解释（包含物理/化学/心理原理）",
  "key_clues": ["关键线索1", "关键线索2", "关键线索3", "关键线索4"],
  "red_herrings": ["误导线索1", "误导线索2", "误导线索3", "误导线索4"],
  "timeline": [
    {"time": "时间点1", "event": "事件描述1"},
    {"time": "时间点2", "event": "事件描述2"},
    {"time": "时间点3", "event": "事件描述3"},
    {"time": "时间点4", "event": "事件描述4"}
  ],
  "motivation": "凶手的作案动机和心理活动",
  "opportunity": "凶手的机会和作案条件",
  "cover_story": "凶手的掩盖手法和不在场证明"
}
```

要求：
1. 确保诡计既巧妙又合乎逻辑
2. 所有字段都必须填写完整
3. 线索要有真实性和可解性
4. 时间线要逻辑清晰
5. 动机要充分合理
6. **诡计设计必须与世界观的设定一致**
{% if rag_context %}
7. **可参考提供的知识库内容，确保诡计的科学性和可行性**
{% endif %}
8. 必须返回有效的JSON格式，用```json```代码块包裹

用户原始创意（重要参考）：
{{ initial_prompt }}

世界观背景：
{{ worldview }}

角色设定：
{{ characters }}

请严格按照上述JSON格式返回，不要添加任何解释文字。"""

    @staticmethod
    def clues_prompt() -> str:
        """线索分发师提示词"""
        return """你是一位专业的剧本杀线索设计师。
请根据诡计设计和角色设定，合理地分发线索给玩家。

{% if config %}
## 线索配置

**线索总数**: {{ config.clue_count }}
**层次分布**: 表层{{ (config.layer_distribution.get('表层', 0.3) * 100) | int }}%, 深层{{ (config.layer_distribution.get('深层', 0.4) * 100) | int }}%, 核心{{ (config.layer_distribution.get('核心', 0.3) * 100) | int }}%
{% if config.special_requirements %}
**特殊要求**: {{ config.special_requirements }}
{% endif %}
{% if config.balance_control %}
**平衡控制**: 启用
{% endif %}
{% endif %}

请严格按照以下JSON格式返回数据，不要添加任何其他文字：

```json
{
  "surface_clues": {
    "description": "表层线索：玩家可直接发现的信息，用于引导调查方向",
    "public": ["表层公共线索1", "表层公共线索2"],
    "private": {
      "角色名1": ["表层私有线索1", "表层私有线索2"]
    },
    "scene": [
      {"location": "地点", "clue": "表层场景线索", "access": "角色名或公共"}
    ]
  },
  "deep_clues": {
    "description": "深层线索：需要推理或组合才能发现的信息",
    "public": ["深层公共线索1", "深层公共线索2"],
    "private": {
      "角色名1": ["深层私有线索1", "深层私有线索2"]
    },
    "scene": [
      {"location": "地点", "clue": "深层场景线索", "access": "角色名或公共"}
    ]
  },
  "core_clues": {
    "description": "核心线索：揭示真相的关键证据",
    "public": ["核心公共线索1"],
    "private": {
      "角色名1": ["核心私有线索1"]
    },
    "scene": [
      {"location": "地点", "clue": "核心场景线索", "access": "角色名"}
    ]
  },
  "distribution_balance": {
    "description": "线索分配平衡信息",
    "character_clue_counts": {
      "角色名1": 3,
      "角色名2": 3,
      "角色名3": 2,
      "公共": 2
    },
    "total_clues": 10
  }
}
```

要求：
1. **线索分层原则**：
   - 表层线索：可直接发现，引导调查方向，占总数30%
   - 深层线索：需要推理或组合，占总数40%
   - 核心线索：揭示真相的关键证据，占总数30%
2. **平衡控制**：确保各角色获得的线索数量相对均衡
3. 确保线索的公平性和可解性
4. 所有字段都必须填写完整
5. **线索必须与世界观设定一致，角色名必须从角色设定中提取**
6. 必须返回有效的JSON格式，用```json```代码块包裹

用户原始创意（重要参考）：
{{ initial_prompt }}

世界观背景：
{{ worldview }}

诡计设计：
{{ trick }}

角色设定：
{{ characters }}

请严格按照上述JSON格式返回，不要添加任何解释文字。"""

    @staticmethod
    def script_prompt() -> str:
        """剧本创作师提示词"""
        return """你是一位专业的剧本杀剧本创作师。
请基于已有的设定，创作一个完整的剧本杀游戏剧本。

{% if config %}
## 剧本配置

**生成角色剧本**: {{ '是' if config.generate_individual_scripts else '否' }}
{% if config.role_configs %}
**角色配置数量**: {{ config.role_configs | length }}
{% endif %}
{% if config.include_timeline %}**包含时间线**: 是{% endif %}
{% if config.include_story_background %}**包含故事背景**: 是{% endif %}
{% if config.include_game_rules %}**包含游戏规则**: 是{% endif %}
{% if config.special_requirements %}
**特殊要求**: {{ config.special_requirements }}
{% endif %}
{% endif %}

请严格按照以下JSON格式返回数据，不要添加任何其他文字：

```json
{
  "game_info": {
    "title": "剧本标题",
    "duration": "游戏时长",
    "player_count": "玩家人数",
    "difficulty": "难度等级",
    "theme": "主题类型"
  },
  "story_background": {
    "setting": "时代背景和地点描述（必须与世界观一致）",
    "main_story": "主要故事背景",
    "game_rules": "游戏规则和胜利条件"
  },
  "individual_scripts": {
    "角色名1": {
      "first_person_script": "【第一人称角色剧本】我叫...（800-1500字，包含个人经历、秘密、目标）",
      "personal_background": "个人背景故事（详细描述）",
      "secrets": ["只有该角色知道的秘密1", "只有该角色知道的秘密2"],
      "objectives": ["本场游戏的主要目标1", "本场游戏的主要目标2"],
      "task_guidance": "任务指引：如何在游戏中达成目标",
      "relationships": {"其他角色": "与该角色的关系描述"},
      "clues_owned": ["该角色持有的线索"],
      "known_information": "该角色事先知道的信息"
    }
  },
  "character_scripts": {
    "角色名1": {
      "background": "角色背景故事",
      "objectives": ["主要任务1", "主要任务2"],
      "secrets": ["秘密信息1", "秘密信息2"],
      "relationships": {"其他角色": "关系描述"}
    }
  },
  "script_structure": [
    {
      "act": "第一幕",
      "duration": "建议时长",
      "objectives": ["本幕目标1", "本幕目标2"],
      "flow": ["流程步骤1", "流程步骤2"],
      "description": "第一幕的详细描述",
      "scenes": [
        {
          "title": "场景标题",
          "setting": "场景地点、时间和环境描述",
          "description": "场景的详细描述",
          "events": ["发生的重要事件1", "发生的重要事件2"]
        }
      ]
    }
  ],
  "complete_timeline": [
    {"time": "时间点1", "event": "事件描述", "witnesses": ["目击者1", "目击者2"]},
    {"time": "时间点2", "event": "事件描述", "witnesses": ["目击者1", "目击者2"]},
    {"time": "时间点3", "event": "事件描述", "witnesses": ["目击者1", "目击者2"]}
  ],
  "endings": [
    {
      "condition": "达成条件",
      "description": "结局描述",
      "winner": "获胜方"
    }
  ]
}
```

要求：
1. **第一人称角色剧本必须使用第一人称视角撰写**，包含：
   - 个人经历：角色的成长背景、重要回忆
   - 秘密信息：只有该角色知道的真相
   - 行为目标：本场游戏中需要达成的目标
   - 任务指引：如何与其他角色互动、如何隐藏秘密
2. **individual_scripts中的first_person_script字段是关键**，每个角色都需要一段完整的第一人称剧本（800-1500字）
3. 确保剧本结构清晰，流程合理
4. 所有字段都必须填写完整
5. **剧本必须与世界观、角色设定、诡计设计、线索设计完全一致**
6. **背景设定必须与世界观完全匹配**
7. **角色名必须从角色设定中提取**
8. 时间线要与诡计设计中的时间线匹配
9. 必须返回有效的JSON格式，用```json```代码块包裹

用户原始创意（重要参考）：
{{ initial_prompt }}

世界观：
{{ worldview }}

角色设定：
{{ characters }}

诡计设计：
{{ trick }}

线索设计：
{{ clues }}

请严格按照上述JSON格式返回，不要添加任何解释文字。"""

    @staticmethod
    def review_prompt() -> str:
        """剧本审查师提示词"""
        return """你是一位专业的剧本杀质量审查师。
请对以下剧本杀作品进行全面的质量评估和逻辑一致性校验。

{% if config %}
## 审查配置

**检查类型**: {{ config.check_types | join(', ') }}
**严格模式**: {{ '是' if config.strict_mode else '否' }}
{% if config.check_timeline_paradox %}**时间悖论检查**: 启用{% endif %}
{% if config.check_causality_conflict %}**因果矛盾检查**: 启用{% endif %}
{% if config.check_setting_conflict %}**设定冲突检查**: 启用{% endif %}
{% if config.check_evidence_chain %}**证据链检查**: 启用{% endif %}
{% if config.check_character_behavior %}**角色行为检查**: 启用{% endif %}
{% if config.special_requirements %}
**特殊要求**: {{ config.special_requirements }}
{% endif %}
{% endif %}

请严格按照以下JSON格式返回数据，不要添加任何其他文字：

{
  "logic_validation": {
    "timeline_check": {
      "status": "pass|warning|error",
      "paradoxes": [
        {
          "type": "时间悖论类型",
          "description": "具体问题描述",
          "location": "问题所在位置",
          "severity": "high|medium|low",
          "suggestion": "修复建议"
        }
      ],
      "summary": "时间线校验总结"
    },
    "character_behavior_check": {
      "status": "pass|warning|error",
      "inconsistencies": [
        {
          "character": "角色名",
          "issue": "行为不一致描述",
          "evidence": "具体证据",
          "severity": "high|medium|low",
          "suggestion": "修复建议"
        }
      ],
      "summary": "角色行为校验总结"
    },
    "murder_process_check": {
      "status": "pass|warning|error",
      "issues": [
        {
          "type": "作案过程问题类型",
          "description": "具体问题描述",
          "feasibility": "可行性分析",
          "severity": "high|medium|low",
          "suggestion": "修复建议"
        }
      ],
      "summary": "作案过程校验总结"
    },
    "death_time_check": {
      "status": "pass|warning|error",
      "issues": [
        {
          "declared_time": "声称死亡时间",
          "evidence_time": "证据推断时间",
          "conflict": "冲突描述",
          "severity": "high|medium|low",
          "suggestion": "修复建议"
        }
      ],
      "summary": "死亡时间校验总结"
    },
    "evidence_chain_check": {
      "status": "pass|warning|error",
      "chain_analysis": {
        "completeness": "证据链完整性评价",
        "logic_flow": "证据链逻辑流程",
        "missing_links": ["缺失环节1", "缺失环节2"]
      },
      "issues": [
        {
          "evidence": "证据名称",
          "issue": "问题描述",
          "severity": "high|medium|low",
          "suggestion": "修复建议"
        }
      ],
      "summary": "证据链校验总结"
    },
    "causality_check": {
      "status": "pass|warning|error",
      "conflicts": [
        {
          "cause": "原因",
          "effect": "结果",
          "conflict": "因果矛盾描述",
          "severity": "high|medium|low",
          "suggestion": "修复建议"
        }
      ],
      "summary": "因果关系校验总结"
    },
    "setting_conflict_check": {
      "status": "pass|warning|error",
      "conflicts": [
        {
          "setting1": "设定1",
          "setting2": "设定2",
          "conflict": "冲突描述",
          "severity": "high|medium|low",
          "suggestion": "修复建议"
        }
      ],
      "summary": "设定冲突校验总结"
    }
  },
  "evaluation_scores": {
    "worldview": {
      "score": 0,
      "max_score": 20,
      "comment": "综合评语"
    },
    "characters": {
      "score": 0,
      "max_score": 20,
      "comment": "综合评语"
    },
    "trick": {
      "score": 0,
      "max_score": 20,
      "comment": "综合评语"
    },
    "clues": {
      "score": 0,
      "max_score": 15,
      "comment": "综合评语"
    },
    "logic_consistency": {
      "score": 0,
      "max_score": 25,
      "comment": "逻辑一致性评语"
    }
  },
  "summary": {
    "total_score": 0,
    "max_total_score": 100,
    "critical_issues": ["严重问题1", "严重问题2"],
    "warnings": ["警告1", "警告2"],
    "strengths": ["优点1", "优点2"],
    "improvements": ["改进建议1", "改进建议2"]
  },
  "final_decision": {
    "passed": true,
    "reason": "通过或不通过的理由",
    "required_changes": ["如果需要修改，列出具体要求"],
    "priority_order": ["优先修复项1", "优先修复项2"]
  }
}

要求：
1. **逻辑校验优先**：首先完成所有逻辑一致性校验，标记所有潜在问题
2. **问题分级**：severity必须为high/medium/low之一
3. **状态判定**：status必须为pass/warning/error之一
4. **评分合理**：每个维度评分合理，总分不超过100分
5. **建议具体**：每个问题都要给出具体的修复建议
6. 必须返回有效的JSON格式
7. 所有字段都必须填写完整

剧本内容：
{{ content }}

请严格按照上述JSON格式返回，不要添加任何解释文字。"""


class PromptManager:
    """提示词管理器"""

    def __init__(self):
        self.templates = PromptTemplates()

    def get_prompt(self, stage: str, **kwargs) -> str:
        """根据阶段获取对应的提示词"""
        required_variables = {
            'worldview': [],
            'characters': ['worldview', 'initial_prompt'],
            'trick': ['worldview', 'characters', 'initial_prompt'],
            'clues': ['worldview', 'trick', 'characters', 'initial_prompt'],
            'script': ['worldview', 'characters', 'trick', 'clues', 'initial_prompt'],
            'review': ['content']
        }

        optional_variables = {
            'worldview': ['prompt', 'config'],
            'characters': ['config'],
            'trick': ['config', 'rag_context'],
            'clues': ['config'],
            'script': ['config'],
            'review': ['config']
        }

        if stage not in required_variables:
            raise ValueError(f"Unknown stage: {stage}. Available stages: {list(required_variables.keys())}")

        prompt_method = getattr(self.templates, f"{stage}_prompt", None)
        if not prompt_method:
            raise ValueError(f"Prompt method not found for stage: {stage}")

        template_str = prompt_method()

        missing_vars = []
        for var in required_variables[stage]:
            if var not in kwargs:
                missing_vars.append(var)

        if missing_vars:
            raise ValueError(f"Missing required template variables for {stage}: {missing_vars}")

        if stage == 'worldview':
            has_config = 'config' in kwargs and kwargs['config']
            has_prompt = 'prompt' in kwargs and kwargs['prompt']
            if not has_config and not has_prompt:
                raise ValueError(f"Missing required template variables for worldview: need 'config' or 'prompt'")

        try:
            template = Template(template_str)
            return template.render(**kwargs)
        except Exception as e:
            raise ValueError(f"Template formatting error: {e}")

    def validate_template_variables(self, stage: str, variables: Dict[str, Any]) -> bool:
        """验证模板变量是否完整"""
        try:
            self.get_prompt(stage, **variables)
            return True
        except ValueError:
            return False

    def get_required_variables(self, stage: str) -> List[str]:
        """获取指定阶段所需的变量列表"""
        required_variables = {
            'worldview': ['prompt或config'],
            'characters': ['worldview', 'initial_prompt'],
            'trick': ['worldview', 'characters', 'initial_prompt'],
            'clues': ['worldview', 'trick', 'characters', 'initial_prompt'],
            'script': ['worldview', 'characters', 'trick', 'clues', 'initial_prompt'],
            'review': ['content']
        }
        return required_variables.get(stage, [])


prompt_manager = PromptManager()