import React, { useState } from 'react';
import { FileText, Copy, Check } from 'lucide-react';
import toast from 'react-hot-toast';

const MarkdownTemplate = ({ type, onInsert }) => {
  const [copied, setCopied] = useState(false);

  const templates = {
    worldview: `# 世界观设定

## 基本信息
- **时代背景**: [描述故事发生的时代]
- **地理环境**: [描述主要场景和地理特征]
- **社会结构**: [描述社会的组织方式和规则]

## 文化特色
- **宗教信仰**: [描述主要信仰体系]
- **价值观念**: [描述社会的主流价值观]
- **生活方式**: [描述人们的日常生活特征]

## 特殊设定
- **科技水平**: [描述科技发展程度]
- **魔法/超能力**: [如果有，详细描述规则体系]
- **重要禁忌**: [描述社会中的重要禁忌和规则]`,

    character: `# 角色设定

## 基本信息
- **姓名**: [角色姓名]
- **年龄**: [年龄]
- **性别**: [性别]
- **职业**: [职业]

## 外貌特征
- **身材体型**: [描述身高体型特征]
- **面部特征**: [描述面部特征]
- **着装风格**: [描述着装特点]
- **明显标记**: [疤痕、纹身等特殊标记]

## 性格特点
- **主要性格**: [描述核心性格特征]
- **兴趣爱好**: [兴趣爱好]
- **习惯动作**: [标志性动作或习惯]
- **语言风格**: [说话方式和特色]

## 背景故事
### 成长经历
[描述角色的成长背景和重要经历]

### 家庭关系
[描述家庭成员和关系状况]

### 重要事件
[描述对角色产生重大影响的事件]`,

    trick: `# 核心诡计设计

## 案件基本信息
- **案件类型**: [凶杀案/盗窃案/绑架案等]
- **死者/受害者**: [受害者基本信息]
- **死亡方式**: [具体死亡方式和时间]
- **第一现场**: [案发地点描述]

## 核心诡计
### 作案手法
[详细描述凶手的具体作案方法]

### 诡计核心
[解释诡计的关键点和迷惑性所在]

### 时间安排
1. **案发前X小时**: [相关事件]
2. **案发前Y小时**: [关键准备]
3. **案发时间**: [作案过程]
4. **案发后**: [掩盖手法]

## 关键线索
### 公开线索
- [所有玩家都能发现的线索]
- [现场明显特征]
- [证人证言等]

### 隐蔽线索
- [需要推理才能发现的线索]
- [隐藏在细节中的关键信息]

## 误导设计
### 红鲱鱼
- [错误但看似合理的线索]
- [误导性的证言]
- [偶然因素的干扰]`,

    script: `# 剧本大纲

## 基本信息
- **剧本名称**: [剧本名称]
- **参与人数**: [玩家人数]
- **游戏时长**: [预计游戏时长]
- **难度等级**: [简单/中等/困难]

## 故事背景
欢迎来到 **[剧本名称]**！

这是一个发生在 **[时代背景]** 的 **[案件类型]** 故事。各位将扮演不同的角色，通过搜集线索、推理分析，找出隐藏在事件背后的真相。

### 游戏规则
1. 游戏分为X个阶段进行
2. 每位玩家都有自己的秘密和目标
3. 通过合理推理找出真相
4. 最终投票指认凶手/真相

## 角色设定

### 👤 [角色A姓名]
**身份**: [职业/身份]
**背景**: [角色背景介绍]
**秘密**: [隐藏的秘密信息]
**目标**: [角色的游戏目标]

### 👤 [角色B姓名]
**身份**: [职业/身份]
**背景**: [角色背景介绍]
**秘密**: [隐藏的秘密信息]
**目标**: [角色的游戏目标]

## 剧本结构

### 📍 第一幕：案件发生
**时长**: [X分钟]
**目标**: [本阶段目标]
**流程**:
1. 玩家自我介绍
2. 发现案件
3. 初步现场调查
4. 第一轮线索分享

### 📍 第二幕：深入调查
**时长**: [X分钟]
**目标**: [本阶段目标]
**流程**:
1. 一对一私下交流
2. 深入搜证
3. 矛盾激化
4. 第二轮推理

### 📍 第三幕：真相揭晓
**时长**: [X分钟]
**目标**: [本阶段目标]
**流程**:
1. 最后陈述
2. 投票指认
3. 真相揭晓
4. 游戏复盘

## 线索分配

### 公开线索
- [线索1描述]
- [线索2描述]
- [线索3描述]

### 角色专属线索
**[角色A]**:
- [专属线索1]
- [专属线索2]

**[角色B]**:
- [专属线索1]
- [专属线索2]

## 游戏提示
- 建议主持人熟悉完整剧本
- 提前准备好线索卡片
- 确保每个玩家了解自己的角色设定
- 准备计时器和游戏道具`
  };

  const currentTemplate = templates[type] || '';

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(currentTemplate);
      setCopied(true);
      toast.success('模板已复制到剪贴板');
      setTimeout(() => setCopied(false), 2000);
    } catch {
      toast.error('复制失败，请手动复制');
    }
  };

  const handleInsert = () => {
    if (onInsert) {
      onInsert(currentTemplate);
    }
  };

  return (
    <div className="bg-base-200 rounded-lg p-4 border border-base-300">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-medium text-gray-300 flex items-center gap-2">
          <FileText className="w-4 h-4" />
          {type === 'worldview' && '世界观模板'}
          {type === 'character' && '角色模板'}
          {type === 'trick' && '诡计模板'}
          {type === 'script' && '剧本模板'}
        </h3>
        <div className="flex gap-2">
          <button
            className="btn btn-sm btn-outline gap-1"
            onClick={handleCopy}
          >
            {copied ? (
              <>
                <Check className="w-3 h-3" />
                已复制
              </>
            ) : (
              <>
                <Copy className="w-3 h-3" />
                复制
              </>
            )}
          </button>
          {onInsert && (
            <button
              className="btn btn-sm btn-primary gap-1"
              onClick={handleInsert}
            >
              <FileText className="w-3 h-3" />
              插入
            </button>
          )}
        </div>
      </div>

      <div className="bg-base-100 p-3 rounded text-sm max-h-64 overflow-y-auto">
        <pre className="text-base-content/80 whitespace-pre-wrap font-mono text-xs">
          {currentTemplate}
        </pre>
      </div>

      <div className="mt-3 text-xs text-base-content/70">
        💡 提示：你可以复制或插入此模板，然后根据自己的需求进行修改
      </div>
    </div>
  );
};

export default MarkdownTemplate;