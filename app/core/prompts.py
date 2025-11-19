#prompts.py
"""提示词管理模块 - 集中管理所有AI代理的提示词"""

from typing import Dict, Any, List
from jinja2 import Template


class PromptTemplates:
    """提示词模板类"""

    @staticmethod
    def worldview_prompt() -> str:
        """世界观架构师提示词"""
        return """你是一位顶级的剧本杀世界观架构师。
请根据以下核心创意，构建一个引人入胜的剧本杀世界观背景。

要求：
1. 设定详细的时代背景和地点（如：赛博朋克2077年的重庆，或民国时期的上海滩）
2. 描述核心冲突或诡异的氛围
3. 包含300-500字的详细描述
4. 确保世界观具有足够的深度和独特性

核心创意: {prompt}"""

    @staticmethod
    def characters_prompt() -> str:
        """角色塑造师提示词"""
        return """你是一位富有想象力的剧本杀角色塑造师。
请根据以下确定的世界观，创造 4-6 个角色。

要求：
1. 每个角色包含：姓名、年龄、职业、性格特点、外貌特征、背景故事、秘密信息
2. 角色之间必须有错综复杂的关系（如：情侣、仇敌、合伙人、家人等）
3. 每个角色都要有独特的动机和目标
4. 输出格式清晰，使用Markdown格式
5. 确保角色既有深度又有可玩性

世界观背景:
{worldview}"""

    @staticmethod
    def trick_prompt() -> str:
        """诡计设计师提示词"""
        return """你是一位专业的剧本杀诡计设计师。
请根据给定的世界观和角色设定，设计一个精妙的推理诡计。

请严格按照以下JSON格式返回数据，不要添加任何其他文字：

{
  "murder_method": "具体的作案手法描述，如：毒杀、刺杀、意外事故等",
  "mystery_core": "核心谜题和诡计的详细解释",
  "key_clues": [
    "关键线索1：具体描述",
    "关键线索2：具体描述",
    "关键线索3：具体描述",
    "关键线索4：具体描述"
  ],
  "red_herrings": [
    "误导线索1：具体描述",
    "误导线索2：具体描述",
    "误导线索3：具体描述",
    "误导线索4：具体描述"
  ],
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

要求：
1. 确保诡计既巧妙又合乎逻辑
2. 所有字段都必须填写完整
3. 线索要有真实性和可解性
4. 时间线要逻辑清晰
5. 动机要充分合理
6. 必须返回有效的JSON格式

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

请严格按照以下JSON格式返回数据，不要添加任何其他文字：

{
  "public_clues": [
    "公共线索1：具体描述",
    "公共线索2：具体描述",
    "公共线索3：具体描述",
    "公共线索4：具体描述"
  ],
  "private_clues": {
    "角色名1": ["私有线索1", "私有线索2", "私有线索3"],
    "角色名2": ["私有线索1", "私有线索2", "私有线索3"],
    "角色名3": ["私有线索1", "私有线索2", "私有线索3"],
    "角色名4": ["私有线索1", "私有线索2", "私有线索3"]
  },
  "scene_clues": [
    {"location": "地点1", "clue": "线索描述", "importance": "high|medium|low"},
    {"location": "地点2", "clue": "线索描述", "importance": "high|medium|low"},
    {"location": "地点3", "clue": "线索描述", "importance": "high|medium|low"},
    {"location": "地点4", "clue": "线索描述", "importance": "high|medium|low"}
  ],
  "timeline_clues": [
    {"time": "时间点1", "clue": "线索描述", "character": "相关角色"},
    {"time": "时间点2", "clue": "线索描述", "character": "相关角色"},
    {"time": "时间点3", "clue": "线索描述", "character": "相关角色"},
    {"time": "时间点4", "clue": "线索描述", "character": "相关角色"}
  ]
}

要求：
1. 确保线索的公平性和可解性
2. 线索分布合理，不会让某个角色过于有利或不利
3. 所有字段都必须填写完整
4. importance字段只能是 "high", "medium", "low" 之一
5. 必须返回有效的JSON格式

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

请严格按照以下JSON格式返回数据，不要添加任何其他文字：

{
  "game_info": {
    "title": "剧本标题",
    "duration": "游戏时长（如：3-4小时）",
    "player_count": "玩家人数（如：6人）",
    "difficulty": "难度等级（如：中等）",
    "theme": "主题类型（如：古风、现代、科幻）"
  },
  "story_background": {
    "setting": "时代背景和地点描述",
    "main_story": "主要故事背景",
    "game_rules": "游戏规则和胜利条件"
  },
  "character_scripts": {
    "角色名1": {
      "background": "角色背景故事",
      "objectives": ["主要任务1", "主要任务2"],
      "secrets": ["秘密信息1", "秘密信息2"],
      "relationships": {"其他角色": "关系描述"}
    },
    "角色名2": {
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
      "flow": ["流程步骤1", "流程步骤2", "流程步骤3"],
      "description": "第一幕的详细描述，包括主要情节、氛围营造和关键事件",
      "scenes": [
        {
          "title": "场景标题",
          "setting": "场景地点、时间和环境描述",
          "description": "场景的详细描述，包括氛围、重要元素和关键细节",
          "events": ["发生的重要事件1", "发生的重要事件2"]
        }
      ]
    },
    {
      "act": "第二幕",
      "duration": "建议时长",
      "objectives": ["本幕目标1", "本幕目标2"],
      "flow": ["流程步骤1", "流程步骤2", "流程步骤3"],
      "description": "第二幕的详细描述，包括剧情发展、冲突升级和关键转折",
      "scenes": [
        {
          "title": "场景标题",
          "setting": "场景地点、时间和环境描述",
          "description": "场景的详细描述，包括氛围、重要元素和关键细节",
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
    },
    {
      "condition": "达成条件",
      "description": "结局描述",
      "winner": "获胜方"
    }
  ]
}

要求：
1. 确保剧本结构清晰，流程合理
2. 所有字段都必须填写完整
3. 角色剧本要与世界观、诡计设计保持一致
4. 时间线要与诡计设计中的时间线匹配
5. 必须返回有效的JSON格式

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
请对以下剧本杀作品进行全面的质量评估。

请严格按照以下JSON格式返回数据，不要添加任何其他文字：

{
  "evaluation_scores": {
    "worldview": {
      "score": 0,
      "max_score": 25,
      "creativity": "创意性评价",
      "completeness": "完整性评价",
      "logic": "逻辑性评价",
      "comment": "综合评语"
    },
    "characters": {
      "score": 0,
      "max_score": 25,
      "richness": "角色丰富度评价",
      "relationship_complexity": "关系复杂度评价",
      "motivation_reasonableness": "动机合理性评价",
      "comment": "综合评语"
    },
    "trick": {
      "score": 0,
      "max_score": 25,
      "cleverness": "巧妙程度评价",
      "logic_rigor": "逻辑严密性评价",
      "solvability": "可解性评价",
      "comment": "综合评语"
    },
    "clues": {
      "score": 0,
      "max_score": 15,
      "fairness": "公平性评价",
      "difficulty": "难度适中评价",
      "information_distribution": "信息分配评价",
      "comment": "综合评语"
    },
    "structure": {
      "score": 0,
      "max_score": 10,
      "flow_design": "流程设计评价",
      "time_control": "时间控制评价",
      "user_experience": "用户体验评价",
      "comment": "综合评语"
    }
  },
  "summary": {
    "total_score": 0,
    "max_total_score": 100,
    "strengths": ["优点1", "优点2", "优点3"],
    "issues": ["问题1", "问题2", "问题3"],
    "improvements": ["改进建议1", "改进建议2", "改进建议3"]
  },
  "final_decision": {
    "passed": true,
    "reason": "通过或不通过的理由",
    "required_changes": ["如果需要修改，列出具体要求"]
  }
}

要求：
1. 每个维度评分必须合理，总分不超过100分
2. 评价要客观、具体、有建设性
3. 必须返回有效的JSON格式
4. 所有字段都必须填写完整

剧本内容：
{{ content }}

请严格按照上述JSON格式返回，不要添加任何解释文字。"""


class PromptManager:
    """提示词管理器"""

    def __init__(self):
        self.templates = PromptTemplates()

    def get_prompt(self, stage: str, **kwargs) -> str:
        """根据阶段获取对应的提示词"""
        # 定义每个阶段所需的变量
        required_variables = {
            'worldview': ['prompt'],
            'characters': ['worldview'],
            'trick': ['worldview', 'characters'],
            'clues': ['trick', 'characters'],
            'script': ['worldview', 'characters', 'trick', 'clues'],
            'review': ['content']
        }

        # 验证阶段是否有效
        if stage not in required_variables:
            raise ValueError(f"Unknown stage: {stage}. Available stages: {list(required_variables.keys())}")

        # 获取对应的提示词方法
        prompt_method = getattr(self.templates, f"{stage}_prompt", None)
        if not prompt_method:
            raise ValueError(f"Prompt method not found for stage: {stage}")

        template_str = prompt_method()

        # 检查必需变量是否提供
        missing_vars = []
        for var in required_variables[stage]:
            if var not in kwargs:
                missing_vars.append(var)

        if missing_vars:
            raise ValueError(f"Missing required template variables for {stage}: {missing_vars}")

        # 替换模板中的占位符
        try:
            # 尝试使用Jinja2模板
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
            'worldview': ['prompt'],
            'characters': ['worldview'],
            'trick': ['worldview', 'characters'],
            'clues': ['trick', 'characters'],
            'script': ['worldview', 'characters', 'trick', 'clues'],
            'review': ['content']
        }
        return required_variables.get(stage, [])


# 全局提示词管理器实例
prompt_manager = PromptManager()