import React, { useState, useEffect } from 'react';
import { Map, FileText, Users, Eye, Plus, Trash2, Save, Shuffle, Target, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import MarkdownEditor, { MarkdownDisplay } from './MarkdownEditor';

const ClueStage = ({ project, onSubmitFeedback, isLoading }) => {
  const [clueDistribution, setClueDistribution] = useState({
    public_clues: [],
    private_clues: {},
    scene_clues: [],
    timeline_clues: []
  });
  const [selectedCharacter, setSelectedCharacter] = useState('');
  const [previewMode, setPreviewMode] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);

  useEffect(() => {
    // 加载项目的线索数据
    const clueState = project?.graph_state?.clues || {};
    if (clueState.draft && typeof clueState.draft === 'object') {
      setClueDistribution(clueState.draft);
    }

    // 从角色数据中提取角色列表
    const characterData = project?.graph_state?.characters?.final;
    if (characterData) {
      if (Array.isArray(characterData) && characterData.length > 0) {
        // 新格式：数组
        setSelectedCharacter(characterData[0].name);
      } else if (typeof characterData === 'string') {
        // 旧格式：字符串，尝试解析角色名称
        const lines = characterData.split('\n');
        const names = [];
        for (const line of lines) {
          // 使用相同的正则表达式和过滤逻辑
          let match = line.match(/^\s*(?:\*\*?)*([^:*：]+?)[:：]\s*(.+?)(?:\n|$)/);
          if (match) {
            const roleName = match[1].trim();
            // 基本过滤：确保是合理的角色名
            if (roleName &&
                roleName.length > 1 && // 至少2个字符
                roleName.length < 50 && // 角色名不会太长
                !roleName.match(/^(姓名|年龄|职业|性格|背景|秘密|外貌|特征|动机|关系|简介|描述)$/)) {
              names.push(roleName);
            }
          }
        }
        // 去重并选择第一个有效角色名
        const uniqueNames = [...new Set(names.filter(name => name && name.trim()))];
        if (uniqueNames.length > 0) {
          setSelectedCharacter(uniqueNames[0]);
        }
      }
    }
  }, [project]);

  const generateAIClues = async () => {
    const hasTrick = project?.graph_state?.trick?.final;
    const hasCharacters = project?.graph_state?.characters?.final;

    if (!hasTrick || !hasCharacters) {
      toast.error('请先完成核心诡计设计和角色创建');
      return;
    }

    setIsGenerating(true);
    try {
      // 模拟AI生成线索分发
      await new Promise(resolve => setTimeout(resolve, 3000));

      const generatedClues = {
        public_clues: [
          "尸体旁的破碎茶杯",
          "死者最后的日记内容",
          "房间窗户的异常痕迹",
          "案发当天的天气记录"
        ],
        private_clues: {},
        scene_clues: [
          { location: "客厅", clue: "地毯上的不明污渍", importance: "high" },
          { location: "书房", clue: "被撕毁的信件残片", importance: "medium" },
          { location: "花园", clue: "泥土中的脚印", importance: "low" },
          { location: "厨房", clue: "异常的药品包装", importance: "high" }
        ],
        timeline_clues: [
          { time: "案发前2小时", clue: "目击者看到可疑人员", character: "路人甲" },
          { time: "案发前1小时", clue: "受害者接到神秘电话", character: "未知" },
          { time: "案发时间", clue: "邻居听到争吵声", character: "邻居" },
          { time: "案发后30分钟", clue: "有人匆忙离开", character: "保安" }
        ]
      };

      // 为每个角色生成私有线索
      const characterData = project.graph_state.characters.final;
      if (Array.isArray(characterData)) {
        characterData.forEach(character => {
          generatedClues.private_clues[character.name] = [
            `${character.name}的秘密日记`,
            `${character.name}的不在场证明证据`,
            `${character.name}与死者的私人关系`,
            `${character.name}拥有的关键物品`
          ];
        });
      }

      setClueDistribution(generatedClues);
      toast.success('AI线索分发生成成功！');
    } catch {
      toast.error('生成失败，请重试');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSubmit = () => {
    // 验证线索分发是否完整
    if (!clueDistribution.public_clues || (clueDistribution.public_clues || []).length === 0) {
      toast.error('请添加公共线索');
      return;
    }

    // 使用与现有组件一致的数据结构
    onSubmitFeedback({
      clues: {
        feedback: 'ACCEPT',
        final: clueDistribution
      }
    });
  };

  const addPublicClue = () => {
    setClueDistribution(prev => ({
      ...prev,
      public_clues: [...prev.public_clues, '']
    }));
  };

  const updatePublicClue = (index, value) => {
    setClueDistribution(prev => ({
      ...prev,
      public_clues: prev.public_clues.map((clue, i) => i === index ? value : clue)
    }));
  };

  const removePublicClue = (index) => {
    setClueDistribution(prev => ({
      ...prev,
      public_clues: prev.public_clues.filter((_, i) => i !== index)
    }));
  };

  const addPrivateClue = () => {
    if (!selectedCharacter) {
      toast.error('请选择一个角色');
      return;
    }

    setClueDistribution(prev => ({
      ...prev,
      private_clues: {
        ...prev.private_clues,
        [selectedCharacter]: [...(prev.private_clues[selectedCharacter] || []), '']
      }
    }));
  };

  const updatePrivateClue = (character, index, value) => {
    setClueDistribution(prev => ({
      ...prev,
      private_clues: {
        ...prev.private_clues,
        [character]: (prev.private_clues[character] || []).map((clue, i) => i === index ? value : clue)
      }
    }));
  };

  const removePrivateClue = (character, index) => {
    setClueDistribution(prev => ({
      ...prev,
      private_clues: {
        ...prev.private_clues,
        [character]: (prev.private_clues[character] || []).filter((_, i) => i !== index)
      }
    }));
  };

  const addSceneClue = () => {
    setClueDistribution(prev => ({
      ...prev,
      scene_clues: [...prev.scene_clues, { location: '', clue: '', importance: 'medium' }]
    }));
  };

  const updateSceneClue = (index, field, value) => {
    setClueDistribution(prev => ({
      ...prev,
      scene_clues: prev.scene_clues.map((clue, i) =>
        i === index ? { ...clue, [field]: value } : clue
      )
    }));
  };

  const removeSceneClue = (index) => {
    setClueDistribution(prev => ({
      ...prev,
      scene_clues: prev.scene_clues.filter((_, i) => i !== index)
    }));
  };

  const addTimelineClue = () => {
    setClueDistribution(prev => ({
      ...prev,
      timeline_clues: [...prev.timeline_clues, { time: '', clue: '', character: '' }]
    }));
  };

  const updateTimelineClue = (index, field, value) => {
    setClueDistribution(prev => ({
      ...prev,
      timeline_clues: prev.timeline_clues.map((clue, i) =>
        i === index ? { ...clue, [field]: value } : clue
      )
    }));
  };

  const removeTimelineClue = (index) => {
    setClueDistribution(prev => ({
      ...prev,
      timeline_clues: prev.timeline_clues.filter((_, i) => i !== index)
    }));
  };

  if (previewMode) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-black-100 flex items-center gap-2">
            <Eye className="w-5 h-5 text-primary" />
            线索分发预览
          </h2>
          <button
            className="btn btn-sm btn-primary gap-2"
            onClick={() => setPreviewMode(false)}
          >
            <FileText className="w-4 h-4" />
            返回编辑
          </button>
        </div>

        {/* 公共线索 */}
        <div className="bg-base-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-black-100 mb-4 flex items-center gap-2">
            <Map className="w-4 h-4" />
            公共线索（所有玩家可见）
          </h3>
          <div className="grid gap-3">
            {(clueDistribution.public_clues || []).filter(clue => clue && clue.trim()).map((clue, index) => (
              <div key={index} className="bg-base-100 p-3 rounded border-l-4 border-primary">
                <span className="text-black-300">{clue}</span>
              </div>
            ))}
          </div>
        </div>

        {/* 角色私有线索 */}
        <div className="bg-base-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-black-200 mb-4 flex items-center gap-2">
            <Users className="w-4 h-4" />
            角色私有线索
          </h3>
          <div className="space-y-4">
            {Object.entries(clueDistribution.private_clues || {}).map(([character, clues]) => (
              <div key={character} className="bg-base-100 rounded-lg p-4">
                <h4 className="font-medium text-primary mb-3">{character}</h4>
                <div className="space-y-2">
                  {(clues || []).filter(clue => clue && clue.trim()).map((clue, index) => (
                    <div key={index} className="text-black-300 pl-4 border-l-2 border-secondary">
                      {clue}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* 场景线索 */}
        <div className="bg-base-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-black-200 mb-4 flex items-center gap-2">
            <Target className="w-4 h-4" />
            场景线索
          </h3>
          <div className="space-y-3">
            {(clueDistribution.scene_clues || [])
              .filter(clue => clue.location.trim() && clue.clue.trim())
              .map((clue, index) => (
              <div key={index} className="bg-base-100 p-3 rounded flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="badge badge-outline">{clue.location}</span>
                  <span className="text-black-300">{clue.clue}</span>
                </div>
                <span className={`badge badge-sm ${
                  clue.importance === 'high' ? 'badge-error' :
                  clue.importance === 'medium' ? 'badge-warning' : 'badge-success'
                }`}>
                  {clue.importance === 'high' ? '重要' :
                   clue.importance === 'medium' ? '一般' : '次要'}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* 时间线索 */}
        <div className="bg-base-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-black-200 mb-4">时间线索</h3>
          <div className="space-y-3">
            {(clueDistribution.timeline_clues || [])
              .filter(clue => clue.time.trim() && clue.clue.trim())
              .map((clue, index) => (
              <div key={index} className="bg-base-100 p-3 rounded">
                <div className="flex items-center gap-3 mb-2">
                  <span className="text-primary font-medium">{clue.time}</span>
                  {clue.character && <span className="badge badge-secondary badge-sm">{clue.character}</span>}
                </div>
                <div className="text-black-300 pl-4">{clue.clue}</div>
              </div>
            ))}
          </div>
        </div>

        <div className="flex justify-end">
          <button className="btn btn-primary" onClick={handleSubmit} disabled={isLoading}>
            {isLoading ? (
              <>
                <span className="loading loading-spinner"></span>
                保存中...
              </>
            ) : (
              <>
                <Save className="w-4 h-4" />
                保存并继续
              </>
            )}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* AI生成按钮 */}
      <div className="bg-gradient-to-r from-info to-accent rounded-lg p-6 text-center">
        <Shuffle className="w-12 h-12 text-white mx-auto mb-4" />
        <h3 className="text-xl font-semibold text-white mb-2">AI智能线索分发</h3>
        <p className="text-white/80 mb-4">
          基于核心诡计和角色设定，AI将为您分配各种线索，确保游戏的平衡性和可玩性
        </p>
        <button
          className="btn btn-lg btn-outline border-white text-white hover:bg-white hover:text-info gap-2"
          onClick={generateAIClues}
          disabled={isGenerating}
        >
          {isGenerating ? (
            <>
              <Shuffle className="w-5 h-5 animate-spin" />
              生成中...
            </>
          ) : (
            <>
              <Shuffle className="w-5 h-5" />
              生成线索分发
            </>
          )}
        </button>
      </div>

      {/* 操作按钮 */}
      <div className="flex gap-2 justify-end">
        <button
          className="btn btn-sm btn-ghost gap-2"
          onClick={() => setPreviewMode(true)}
        >
          <Eye className="w-4 h-4" />
          预览线索
        </button>
      </div>

      {/* 公共线索 */}
      <div className="bg-base-200 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-medium text-black-300 flex items-center gap-2">
            <Map className="w-4 h-4" />
            公共线索（所有玩家可见）
          </h3>
          <button className="btn btn-sm btn-primary" onClick={addPublicClue}>
            <Plus className="w-4 h-4" />
            添加线索
          </button>
        </div>
        <div className="space-y-3">
          {(clueDistribution.public_clues || []).map((clue, index) => (
            <div key={index} className="flex gap-2">
              <input
                type="text"
                className="input input-bordered flex-1 bg-base-100 text-black-100"
                placeholder={`公共线索 ${index + 1}`}
                value={clue || ''}
                onChange={(e) => updatePublicClue(index, e.target.value)}
              />
              {(clueDistribution.public_clues || []).length > 1 && (
                <button
                  className="btn btn-error btn-sm"
                  onClick={() => removePublicClue(index)}
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 角色私有线索 */}
      <div className="bg-base-200 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-medium text-black-300 flex items-center gap-2">
            <Users className="w-4 h-4" />
            角色私有线索
          </h3>
          <div className="flex gap-2 items-center">
            <select
              className="select select-bordered select-sm bg-base-100 text-black-100"
              value={selectedCharacter}
              onChange={(e) => setSelectedCharacter(e.target.value)}
              disabled
            >
              <option value="">角色选择功能暂时禁用</option>
            </select>
            <button className="btn btn-sm btn-secondary" onClick={addPrivateClue} disabled>
              <Plus className="w-4 h-4" />
              添加线索
            </button>
            <span className="text-xs text-gray-500">角色选择功能维护中</span>
          </div>
        </div>

        <div className="space-y-4">
          {Object.entries(clueDistribution.private_clues || {}).map(([character, clues]) => (
            <div key={character} className="bg-base-100 rounded-lg p-4">
              <h4 className="font-medium text-primary mb-3">{character}</h4>
              <div className="space-y-2">
                {(clues || []).map((clue, index) => (
                  <div key={index} className="flex gap-2">
                    <input
                      type="text"
                      className="input input-bordered flex-1 bg-base-200 text-black-100 text-sm"
                      placeholder={`${character}的私有线索 ${index + 1}`}
                      value={clue || ''}
                      onChange={(e) => updatePrivateClue(character, index, e.target.value)}
                    />
                    {(clues || []).length > 1 && (
                      <button
                        className="btn btn-error btn-xs"
                        onClick={() => removePrivateClue(character, index)}
                      >
                        <Trash2 className="w-3 h-3" />
                      </button>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 场景线索 */}
      <div className="bg-base-200 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-medium text-black-300 flex items-center gap-2">
            <Target className="w-4 h-4" />
            场景线索
          </h3>
          <button className="btn btn-sm btn-accent" onClick={addSceneClue}>
            <Plus className="w-4 h-4" />
            添加场景线索
          </button>
        </div>
        <div className="space-y-3">
          {(clueDistribution.scene_clues || []).map((clue, index) => (
            <div key={index} className="flex gap-2">
              <input
                type="text"
                className="input input-bordered w-1/3 bg-base-100 text-black-100"
                placeholder="地点"
                value={clue.location}
                onChange={(e) => updateSceneClue(index, 'location', e.target.value)}
              />
              <input
                type="text"
                className="input input-bordered flex-1 bg-base-100 text-black-100"
                placeholder="线索描述"
                value={clue.clue}
                onChange={(e) => updateSceneClue(index, 'clue', e.target.value)}
              />
              <select
                className="select select-bordered bg-base-100 text-black-100"
                value={clue.importance}
                onChange={(e) => updateSceneClue(index, 'importance', e.target.value)}
              >
                <option value="high">重要</option>
                <option value="medium">一般</option>
                <option value="low">次要</option>
              </select>
              {(clueDistribution.scene_clues || []).length > 1 && (
                <button
                  className="btn btn-error btn-sm"
                  onClick={() => removeSceneClue(index)}
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 时间线索 */}
      <div className="bg-base-200 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-medium text-black-300">时间线索</h3>
          <button className="btn btn-sm btn-warning" onClick={addTimelineClue}>
            <Plus className="w-4 h-4" />
            添加时间线索
          </button>
        </div>
        <div className="space-y-3">
          {(clueDistribution.timeline_clues || []).map((clue, index) => (
            <div key={index} className="flex gap-2">
              <input
                type="text"
                className="input input-bordered w-1/4 bg-base-100 text-black-100"
                placeholder="时间点"
                value={clue.time}
                onChange={(e) => updateTimelineClue(index, 'time', e.target.value)}
              />
              <input
                type="text"
                className="input input-bordered flex-1 bg-base-100 text-black-100"
                placeholder="线索内容"
                value={clue.clue}
                onChange={(e) => updateTimelineClue(index, 'clue', e.target.value)}
              />
              <input
                type="text"
                className="input input-bordered w-1/4 bg-base-100 text-black-100"
                placeholder="相关人物（可选）"
                value={clue.character}
                onChange={(e) => updateTimelineClue(index, 'character', e.target.value)}
              />
              {(clueDistribution.timeline_clues || []).length > 1 && (
                <button
                  className="btn btn-error btn-sm"
                  onClick={() => removeTimelineClue(index)}
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 提交按钮 */}
      <div className="flex justify-end">
        <button className="btn btn-primary" onClick={handleSubmit} disabled={isLoading}>
          {isLoading ? (
            <>
              <span className="loading loading-spinner"></span>
              保存中...
            </>
          ) : (
            <>
              <Save className="w-4 h-4" />
              保存并继续
            </>
          )}
        </button>
      </div>

      {/* 提示信息 */}
      <div className="alert alert-info">
        <AlertCircle className="w-4 h-4" />
        <span>
          线索分发是剧本杀游戏的核心环节，请确保线索的平衡性：既不能太明显，也不能太隐蔽。
          每个角色都应该有足够的信息来参与推理，但又不能掌握全部真相。
        </span>
      </div>
    </div>
  );
};

export default ClueStage;