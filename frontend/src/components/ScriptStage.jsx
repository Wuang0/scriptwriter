import React, { useState, useEffect } from 'react';
import { BookOpen, Download, FileText, RefreshCw, Play, Save, Eye, AlertCircle, Settings } from 'lucide-react';
import toast from 'react-hot-toast';
import MarkdownEditor, { MarkdownDisplay } from './MarkdownEditor';

const ScriptStage = ({ project, onSubmitFeedback, isLoading }) => {
  const [scriptData, setScriptData] = useState({
    introduction: '',
    acts: [],
    character_scripts: {},
    evidence_list: [],
    timeline: []
  });
  const [selectedCharacter, setSelectedCharacter] = useState('');
  const [previewMode, setPreviewMode] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [generationOptions, setGenerationOptions] = useState({
    style: 'drama',
    length: 'medium',
    detail_level: 'balanced'
  });

  useEffect(() => {
    // 加载项目的剧本数据
    const scriptState = project?.graph_state?.script || {};
    if (scriptState.draft) {
      setScriptData(scriptState.draft);
    }

    // 从角色数据中提取角色列表
    const characterData = project?.graph_state?.characters?.final;
    if (characterData && characterData.length > 0) {
      setSelectedCharacter(characterData[0].name);
    }
  }, [project]);

  const generateScript = async () => {
    const hasClues = project?.graph_state?.clues?.final;
    const hasCharacters = project?.graph_state?.characters?.final;

    if (!hasClues || !hasCharacters) {
      toast.error('请先完成线索分发和角色创建');
      return;
    }

    setIsGenerating(true);
    try {
      // 模拟AI生成剧本
      await new Promise(resolve => setTimeout(resolve, 5000));

      const generatedScript = {
        introduction: `欢迎来到"${project.name}"剧本杀游戏。

这是一个发生在${project.worldview?.setting || '未知时空'}的悬疑推理故事。各位将扮演不同的角色，通过搜集线索、推理分析，找出隐藏在事件背后的真相。

游戏时长：约3-4小时
参与人数：${project.characters.length}人
难度等级：中等

请仔细阅读你们的角色剧本，在游戏过程中请勿泄露自己的秘密信息。祝各位游戏愉快！`,

        acts: [
          {
            title: "第一幕：案发当夜",
            duration: "45分钟",
            description: "故事的开端，玩家进行自我介绍，发现案件，初步调查",
            events: [
              "玩家自我介绍",
              "发现死者",
              "初步现场调查",
              "第一轮线索分享"
            ]
          },
          {
            title: "第二幕：深入调查",
            duration: "60分钟",
            description: "深入调查各个线索，角色之间的秘密逐渐浮出水面",
            events: [
              "一对一私下交流",
              "深入搜证",
              "矛盾激化",
              "第二轮推理"
            ]
          },
          {
            title: "第三幕：真相大白",
            duration: "45分钟",
            description: "最终推理，指认凶手，揭示真相",
            events: [
              "最后陈述",
              "投票指认",
              "真相揭晓",
              "游戏复盘"
            ]
          }
        ],

        character_scripts: {},
        evidence_list: project.graph_state?.clues?.final?.public_clues || [],
        timeline: project.graph_state?.trick?.final?.timeline || []
      };

      // 为每个角色生成剧本
      const characterData = project.graph_state.characters.final;
      if (Array.isArray(characterData)) {
        characterData.forEach(character => {
        generatedScript.character_scripts[character.name] = {
          background: `你是${character.name}，${character.description || '一位神秘的访客'}。

你的秘密：${character.secret || '你隐藏着重要的信息'}
你的目标：${character.goal || '找出真相并保护自己'}
你的不在场证明：${character.alibi || '案发时你独自一人'}`,

          personal_info: {
            age: character.age || '未知',
            occupation: character.occupation || '未知',
            personality: character.personality || '神秘'
          },

          acts: [
            {
              act: 1,
              objectives: [
                "完成自我介绍，展示你的基本人设",
                "参与初步调查，但隐藏关键信息",
                "观察其他人的反应"
              ],
              dialogues: [
                "我是${character.name}，很高兴认识大家。",
                "关于这件事，我也很震惊...",
                "我当时正在房间里，什么也没听到。"
              ]
            },
            {
              act: 2,
              objectives: [
                "与其他角色私下交流",
                "获取关键信息",
                "适时透露一些无关紧要的信息"
              ],
              dialogues: [
                "我们私下谈谈吧。",
                "我发现了一些有趣的事情...",
                "你觉得谁最可疑？"
              ]
            },
            {
              act: 3,
              objectives: [
                "进行最后的推理陈述",
                "指认你认为的凶手",
                "保护自己的秘密不被发现"
              ],
              dialogues: [
                "基于所有的线索，我认为...",
                "我的推理是...",
                "请大家仔细考虑我的话。"
              ]
            }
          ],

          private_clues: project.graph_state.clues?.final?.private_clues?.[character.name] || []
          };
        });
      }

      setScriptData(generatedScript);
      toast.success('剧本生成成功！');
    } catch (error) {
      toast.error('生成失败，请重试');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSubmit = () => {
    if (!scriptData.introduction.trim() || scriptData.acts.length === 0) {
      toast.error('请完善剧本内容');
      return;
    }

    // 使用与现有组件一致的数据结构
    onSubmitFeedback({
      script: {
        feedback: 'ACCEPT',
        final: scriptData
      }
    });
  };

  const downloadScript = (format) => {
    // 这里可以实现下载功能
    toast.success(`开始下载${format === 'pdf' ? 'PDF' : 'Word'}格式剧本`);
  };

  if (previewMode && scriptData.introduction) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-100 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-primary" />
            剧本预览
          </h2>
          <div className="flex gap-2">
            <button
              className="btn btn-sm btn-outline gap-2"
              onClick={() => downloadScript('pdf')}
            >
              <Download className="w-4 h-4" />
              下载PDF
            </button>
            <button
              className="btn btn-sm btn-outline gap-2"
              onClick={() => downloadScript('docx')}
            >
              <FileText className="w-4 h-4" />
              下载Word
            </button>
            <button
              className="btn btn-sm btn-primary gap-2"
              onClick={() => setPreviewMode(false)}
            >
              <Settings className="w-4 h-4" />
              返回编辑
            </button>
          </div>
        </div>

        {/* 剧本介绍 */}
        <div className="bg-base-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-200 mb-4">剧本介绍</h3>
          <div className="bg-base-100 rounded">
            <MarkdownDisplay source={scriptData.introduction} className="p-4" />
          </div>
        </div>

        {/* 幕次结构 */}
        <div className="bg-base-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-200 mb-4">剧本结构</h3>
          <div className="space-y-4">
            {scriptData.acts.map((act, index) => (
              <div key={index} className="bg-base-100 p-4 rounded">
                <div className="flex items-center gap-3 mb-2">
                  <span className="badge badge-primary">第{index + 1}幕</span>
                  <h4 className="font-medium text-gray-200">{act.title}</h4>
                  <span className="badge badge-outline badge-sm">{act.duration}</span>
                </div>
                <p className="text-gray-400 mb-3">{act.description}</p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  {act.events.map((event, eventIndex) => (
                    <div key={eventIndex} className="text-sm text-gray-300 pl-4 border-l-2 border-secondary">
                      {eventIndex + 1}. {event}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* 角色剧本预览 */}
        {selectedCharacter && scriptData.character_scripts[selectedCharacter] && (
          <div className="bg-base-200 rounded-lg p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-medium text-gray-200">
                {selectedCharacter}的剧本
              </h3>
              <select
                className="select select-bordered select-sm bg-base-100 text-gray-100"
                value={selectedCharacter}
                onChange={(e) => setSelectedCharacter(e.target.value)}
              >
                <option value="">选择角色</option>
                {project?.graph_state?.characters?.final?.map((character, index) => (
                  <option key={index} value={character.name}>
                    {character.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-4">
              {/* 角色背景 */}
              <div className="bg-base-100 p-4 rounded">
                <h4 className="font-medium text-primary mb-2">角色背景</h4>
                <div className="whitespace-pre-line text-gray-300 text-sm">
                  {scriptData.character_scripts[selectedCharacter].background}
                </div>
              </div>

              {/* 各幕任务 */}
              {scriptData.character_scripts[selectedCharacter].acts.map((act, index) => (
                <div key={index} className="bg-base-100 p-4 rounded">
                  <h5 className="font-medium text-gray-200 mb-2">第{act.act}幕任务</h5>
                  <ul className="list-disc list-inside text-gray-400 text-sm space-y-1 mb-3">
                    {act.objectives.map((objective, objIndex) => (
                      <li key={objIndex}>{objective}</li>
                    ))}
                  </ul>
                  <div className="text-gray-300">
                    <span className="text-sm font-medium">建议台词：</span>
                    <div className="mt-2 space-y-1">
                      {act.dialogues.map((dialogue, dialogIndex) => (
                        <div key={dialogIndex} className="text-sm italic text-gray-400 pl-4">
                          "{dialogue}"
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ))}

              {/* 私有线索 */}
              {scriptData.character_scripts[selectedCharacter].private_clues.length > 0 && (
                <div className="bg-base-100 p-4 rounded">
                  <h5 className="font-medium text-warning mb-2">私有线索</h5>
                  <ul className="list-disc list-inside text-gray-400 text-sm space-y-1">
                    {scriptData.character_scripts[selectedCharacter].private_clues.map((clue, clueIndex) => (
                      <li key={clueIndex}>{clue}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}

        {/* 线索清单 */}
        <div className="bg-base-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-200 mb-4">线索清单</h3>
          <div className="grid gap-2">
            {scriptData.evidence_list.map((evidence, index) => (
              <div key={index} className="bg-base-100 p-3 rounded flex items-center gap-3">
                <span className="badge badge-outline badge-sm">{index + 1}</span>
                <span className="text-gray-300">{evidence}</span>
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
      {/* 生成选项 */}
      <div className="bg-base-200 rounded-lg p-6">
        <h3 className="font-medium text-gray-300 mb-4 flex items-center gap-2">
          <Settings className="w-4 h-4" />
          剧本生成选项
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="form-control">
            <label className="label">
              <span className="label-text text-gray-400 text-sm">剧本风格</span>
            </label>
            <select
              className="select select-bordered bg-base-100 text-gray-100"
              value={generationOptions.style}
              onChange={(e) => setGenerationOptions(prev => ({ ...prev, style: e.target.value }))}
            >
              <option value="drama">戏剧风格</option>
              <option value="realistic">写实风格</option>
              <option value="comedy">喜剧风格</option>
              <option value="suspense">悬疑风格</option>
            </select>
          </div>

          <div className="form-control">
            <label className="label">
              <span className="label-text text-gray-400 text-sm">剧本长度</span>
            </label>
            <select
              className="select select-bordered bg-base-100 text-gray-100"
              value={generationOptions.length}
              onChange={(e) => setGenerationOptions(prev => ({ ...prev, length: e.target.value }))}
            >
              <option value="short">简短（2-3小时）</option>
              <option value="medium">中等（3-4小时）</option>
              <option value="long">较长（4-5小时）</option>
            </select>
          </div>

          <div className="form-control">
            <label className="label">
              <span className="label-text text-gray-400 text-sm">详细程度</span>
            </label>
            <select
              className="select select-bordered bg-base-100 text-gray-100"
              value={generationOptions.detail_level}
              onChange={(e) => setGenerationOptions(prev => ({ ...prev, detail_level: e.target.value }))}
            >
              <option value="simple">简洁</option>
              <option value="balanced">平衡</option>
              <option value="detailed">详细</option>
            </select>
          </div>
        </div>
      </div>

      {/* 生成按钮 */}
      <div className="bg-gradient-to-r from-success to-info rounded-lg p-6 text-center">
        <BookOpen className="w-12 h-12 text-white mx-auto mb-4" />
        <h3 className="text-xl font-semibold text-white mb-2">AI智能剧本生成</h3>
        <p className="text-white/80 mb-4">
          基于您的世界观、角色、诡计和线索设定，AI将生成完整的剧本杀剧本
        </p>
        <button
          className="btn btn-lg btn-outline border-white text-white hover:bg-white hover:text-success gap-2"
          onClick={generateScript}
          disabled={isGenerating}
        >
          {isGenerating ? (
            <>
              <RefreshCw className="w-5 h-5 animate-spin" />
              生成中（预计1-2分钟）...
            </>
          ) : (
            <>
              <Play className="w-5 h-5" />
              开始生成剧本
            </>
          )}
        </button>
      </div>

      {/* 如果已有剧本，显示操作按钮 */}
      {scriptData.introduction && (
        <>
          <div className="flex gap-2 justify-end">
            <button
              className="btn btn-sm btn-outline gap-2"
              onClick={() => downloadScript('pdf')}
            >
              <Download className="w-4 h-4" />
              下载PDF
            </button>
            <button
              className="btn btn-sm btn-outline gap-2"
              onClick={() => downloadScript('docx')}
            >
              <FileText className="w-4 h-4" />
              下载Word
            </button>
            <button
              className="btn btn-sm btn-primary gap-2"
              onClick={() => setPreviewMode(true)}
            >
              <Eye className="w-4 h-4" />
              预览剧本
            </button>
          </div>

          {/* 剧本概览 */}
          <div className="bg-base-200 rounded-lg p-6">
            <h3 className="font-medium text-gray-300 mb-4">剧本概览</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="stat bg-base-100 rounded">
                <div className="stat-title">幕次</div>
                <div className="stat-value text-primary">{scriptData.acts.length}</div>
              </div>
              <div className="stat bg-base-100 rounded">
                <div className="stat-title">角色</div>
                <div className="stat-value text-secondary">{Object.keys(scriptData.character_scripts).length}</div>
              </div>
              <div className="stat bg-base-100 rounded">
                <div className="stat-title">线索</div>
                <div className="stat-value text-accent">{scriptData.evidence_list.length}</div>
              </div>
              <div className="stat bg-base-100 rounded">
                <div className="stat-title">预计时长</div>
                <div className="stat-value text-info">
                  {scriptData.acts.reduce((total, act) => {
                    const duration = parseInt(act.duration) || 0;
                    return total + duration;
                  }, 0)}分钟
                </div>
              </div>
            </div>
          </div>
        </>
      )}

      {/* 提交按钮 */}
      {scriptData.introduction && (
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
      )}

      {/* 提示信息 */}
      <div className="alert alert-info">
        <AlertCircle className="w-4 h-4" />
        <span>
          剧本生成会综合考虑之前的所有设定，包括世界观、角色、诡计和线索分发。
          生成后的剧本可以进一步编辑和调整，确保适合您的游戏需求。
        </span>
      </div>
    </div>
  );
};

export default ScriptStage;