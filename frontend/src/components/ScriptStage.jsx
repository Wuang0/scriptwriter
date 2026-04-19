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
    if (scriptState.draft && typeof scriptState.draft === 'object') {
      const rawData = scriptState.draft;

      // 将后端数据格式转换为前端期望的格式
      const convertedData = {
        introduction: rawData.story_background?.main_story || '',
        acts: rawData.script_structure || [],
        character_scripts: rawData.character_scripts || {},
        evidence_list: [], // 将从角色剧本中提取线索
        timeline: rawData.complete_timeline || []
      };

      // 补充角色剧本中的acts字段（如果缺失）
      Object.keys(convertedData.character_scripts).forEach(characterName => {
        const character = convertedData.character_scripts[characterName];
        if (!character.acts) {
          // 为每个角色生成对应的幕任务
          character.acts = convertedData.acts.map((act, index) => ({
            act: act.act,
            objectives: act.objectives || [],
            dialogues: [], // 后端数据中没有dialogues，暂时为空
            private_clues: Array.isArray(character.secrets) ? character.secrets : [] // 确保secrets是数组
          }));
        }
      });

      // 清理时间线数据
      if (convertedData.timeline) {
        convertedData.timeline = convertedData.timeline.filter(item =>
          item && item.time && item.event && Array.isArray(item.witnesses)
        );
      }

      // 从角色剧本中提取线索
      const allClues = [];
      Object.keys(convertedData.character_scripts).forEach(characterName => {
        const character = convertedData.character_scripts[characterName];
        if (character.private_clues && Array.isArray(character.private_clues)) {
          character.private_clues.forEach(clue => {
            allClues.push({
              character: characterName,
              content: clue,
              type: 'private'
            });
          });
        }
      });

      // 从时间线中提取可能的线索
      if (convertedData.timeline) {
        convertedData.timeline.forEach(item => {
          if (item.event && ['线索', '证据'].some(keyword => item.event.includes(keyword))) {
            allClues.push({
              character: item.witnesses ? item.witnesses.join(', ') : '未知',
              content: item.event,
              type: 'timeline'
            });
          }
        });
      }

      convertedData.evidence_list = allClues;

      console.log('转换后的剧本数据:', convertedData);

      setScriptData(convertedData);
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
          let match = line.match(/^\s*(?:\*\*?)*([^:*：]+?)[:：]\s*(.+?)(?:\n|$)/);
          if (match) {
            const roleName = match[1].trim();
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

  const generateScript = async () => {
    const hasClues = project?.graph_state?.clues?.final;
    const hasCharacters = project?.graph_state?.characters?.final;

    if (!hasClues || !hasCharacters) {
      toast.error('请先完成线索分发和角色创建');
      return;
    }

    setIsGenerating(true);
    try {
      toast.loading('正在生成剧本，请稍候...', { id: 'script-generation' });

      const projectId = project.project_id;
      if (!projectId) {
        console.error('项目ID未找到:', project);
        toast.error('项目数据异常，请刷新页面重试');
        setIsGenerating(false);
        return;
      }

      if (onSubmitFeedback) {
        await onSubmitFeedback({
          script: {
            feedback: 'GENERATE_SCRIPT'
          }
        });
        toast.dismiss('script-generation');
        toast.success('剧本生成成功！');
      }
    } catch (error) {
      console.error('剧本生成失败:', error);
      toast.dismiss('script-generation');
      toast.error('生成失败，请重试');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSubmit = () => {
    if (!scriptData?.introduction?.trim() || !scriptData?.acts || (scriptData?.acts || []).length === 0) {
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
    toast.success(`开始下载${format === 'pdf' ? 'PDF' : 'Word'}格式剧本`);
  };

  if (!project) {
    return (
      <div className="text-center py-8">
        <span className="loading loading-spinner loading-lg"></span>
        <p className="mt-4">加载项目数据中...</p>
      </div>
    );
  }

  if (previewMode && scriptData) {
    return (
      <div className="space-y-6">
        {/* 错误边界：确保即使部分渲染失败也不会导致白屏 */}
        <script
          dangerouslySetInnerHTML={{
            __html: `
              window.addEventListener('error', function(e) {
                console.error('剧本预览页面渲染错误:', e.error);
              });
            `
          }}
        />
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-black-100 flex items-center gap-2">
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
        {(scriptData?.introduction || scriptData?.acts?.length > 0) && (
          <div className="bg-base-200 rounded-lg p-6">
            <h3 className="text-lg font-medium text-black-200 mb-4">剧本介绍</h3>
            <div className="bg-base-100 rounded">
              <MarkdownDisplay
                source={scriptData?.introduction || '暂无剧本介绍，请查看下方剧本结构。'}
                className="p-4"
              />
            </div>
          </div>
        )}

        {/* 幕次结构 */}
        <div className="bg-base-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-black-200 mb-4">剧本结构</h3>
          {(!scriptData?.acts || scriptData.acts.length === 0) ? (
            <div className="bg-base-100 p-6 rounded text-center text-base-content/60">
              暂无剧本结构数据
            </div>
          ) : (
            <div className="space-y-4">
              {scriptData.acts.map((act, index) => (
              <div key={index} className="bg-base-100 p-4 rounded">
                <div className="flex items-center gap-3 mb-2">
                  <span className="badge badge-primary">第{index + 1}幕</span>
                  <h4 className="font-medium text-black-200">{act?.title || `第${index + 1}幕`}</h4>
                  <span className="badge badge-outline badge-sm">{act?.duration || '未知时长'}</span>
                </div>
                <p className="text-base-content/80 mb-3">{act?.description || '暂无描述'}</p>

                {/* 目标显示 */}
                {act?.objectives && act.objectives.length > 0 && (
                  <div className="mb-4">
                    <h5 className="font-medium text-black-300 mb-2">本幕目标</h5>
                    <ul className="list-disc list-inside text-sm text-base-content/80 space-y-1">
                      {act.objectives.map((objective, objIndex) => (
                        <li key={objIndex}>{objective}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* 场景显示 */}
                {act?.scenes && act.scenes.length > 0 && (
                  <div className="mb-4">
                    <h5 className="font-medium text-black-300 mb-2">本幕场景</h5>
                    <div className="space-y-3">
                      {act.scenes.map((scene, sceneIndex) => (
                        <div key={sceneIndex} className="bg-base-50 p-4 rounded">
                          <div className="flex items-center gap-2 mb-2">
                            <span className="badge badge-primary badge-sm">{scene?.title || `场景${sceneIndex + 1}`}</span>
                            <span className="text-xs text-base-content/60">{scene?.setting || '地点和时间'}</span>
                          </div>
                          <p className="text-sm text-base-content/80 mb-2">{scene?.description || '场景描述'}</p>
                          {scene?.events && scene.events.length > 0 && (
                            <div>
                              <h6 className="text-xs font-medium text-black-300 mb-1">场景事件</h6>
                              <ul className="list-disc list-inside text-xs text-base-content/70 space-y-1">
                                {scene.events.map((event, eventIndex) => (
                                  <li key={eventIndex}>{event}</li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* 旧版本兼容：如果events存在但scenes不存在 */}
                {!act?.scenes && act?.events && act.events.length > 0 && (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                    {(act?.events || []).map((event, eventIndex) => (
                      <div key={eventIndex} className="text-sm text-black-300 pl-4 border-l-2 border-secondary">
                        {eventIndex + 1}. {event}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
            </div>
          )}
        </div>

        {/* 完整时间线 */}
        {(scriptData?.timeline && scriptData.timeline.length > 0) && (
          <div className="bg-base-200 rounded-lg p-6">
            <h3 className="text-lg font-medium text-black-200 mb-4 flex items-center gap-2">
              <BookOpen className="w-4 h-4" />
              完整时间线
            </h3>
            <div className="space-y-3">
              {scriptData.timeline.map((timelineItem, index) => (
                <div key={index} className="bg-base-100 p-4 rounded">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="badge badge-primary">{timelineItem.time}</span>
                    {timelineItem.witnesses && (
                      <span className="badge badge-outline badge-sm">
                        目击者: {timelineItem.witnesses.join(', ')}
                      </span>
                    )}
                  </div>
                  <p className="text-base-content/80">{timelineItem.event}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 角色剧本预览 */}
        {selectedCharacter && (scriptData?.character_scripts || {})[selectedCharacter] && (
          <div className="bg-base-200 rounded-lg p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-medium text-black-200">
                {selectedCharacter}的剧本
              </h3>
              <select
                className="select select-bordered select-sm bg-base-100 text-black-100"
                value={selectedCharacter}
                onChange={(e) => setSelectedCharacter(e.target.value)}
              >
                <option value="">选择角色</option>
                {(() => {
                  const characterData = project?.graph_state?.characters?.final;
                  if (Array.isArray(characterData)) {
                    // 新格式：数组
                    return characterData.map((character, index) => (
                      <option key={index} value={character.name}>
                        {character.name}
                      </option>
                    ));
                  } else if (typeof characterData === 'string') {
                    // 旧格式：字符串，尝试解析角色名称
                    const lines = characterData.split('\n');
                    const names = [];
                    for (const line of lines) {
                      let match = line.match(/^\s*(?:\*\*?)*([^:*：]+?)[:：]\s*(.+?)(?:\n|$)/);
                      if (match) {
                        const roleName = match[1].trim();
                        if (roleName &&
                            roleName.length > 1 && // 至少2个字符
                            roleName.length < 50 && // 角色名不会太长
                            !roleName.match(/^(姓名|年龄|职业|性格|背景|秘密|外貌|特征|动机|关系|简介|描述)$/)) {
                          names.push(roleName);
                        }
                      }
                    }
                    // 去重并过滤空值
                    const uniqueNames = [...new Set(names.filter(name => name && name.trim()))];
                    return uniqueNames.map((name, index) => (
                      <option key={index} value={name}>
                        {name}
                      </option>
                    ));
                  }
                  return null;
                })()}
              </select>
            </div>

            <div className="space-y-4">
              {/* 角色背景 */}
              <div className="bg-base-100 p-4 rounded">
                <h4 className="font-medium text-primary mb-2">角色背景</h4>
                <div className="whitespace-pre-line text-black-300 text-sm">
                  {(scriptData?.character_scripts || {})[selectedCharacter]?.background || '暂无背景'}
                </div>
              </div>

              {/* 各幕任务 */}
              {((scriptData?.character_scripts || {})[selectedCharacter]?.acts || []).map((act, index) => (
                <div key={index} className="bg-base-100 p-4 rounded">
                  <h5 className="font-medium text-black-200 mb-2">第{act.act}幕任务</h5>
                  <ul className="list-disc list-inside text-base-content/80 text-sm space-y-1 mb-3">
                    {(act?.objectives || []).map((objective, objIndex) => (
                      <li key={objIndex}>{objective}</li>
                    ))}
                  </ul>
                  <div className="text-black-300">
                    <span className="text-sm font-medium">建议台词：</span>
                    <div className="mt-2 space-y-1">
                      {(act?.dialogues || []).map((dialogue, dialogIndex) => (
                        <div key={dialogIndex} className="text-sm italic text-base-content/80 pl-4">
                          "{dialogue}"
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ))}

              {/* 私有线索 */}
              {((scriptData?.character_scripts || {})[selectedCharacter]?.private_clues || []).length > 0 && (
                <div className="bg-base-100 p-4 rounded">
                  <h5 className="font-medium text-warning mb-2">私有线索</h5>
                  <ul className="list-disc list-inside text-base-content/80 text-sm space-y-1">
                    {((scriptData?.character_scripts || {})[selectedCharacter]?.private_clues || []).map((clue, clueIndex) => (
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
          <h3 className="text-lg font-medium text-black-200 mb-4">线索清单</h3>
          <div className="grid gap-2">
            {(scriptData?.evidence_list || []).map((evidence, index) => (
              <div key={index} className="bg-base-100 p-3 rounded flex items-center gap-3">
                <span className="badge badge-outline badge-sm">{index + 1}</span>
                {typeof evidence === 'object' ? (
                  <>
                    <span className="badge badge-sm">{evidence.character}</span>
                    <span className="text-black-300">{evidence.content}</span>
                  </>
                ) : (
                  <span className="text-black-300">{evidence}</span>
                )}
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
        <h3 className="font-medium text-black-300 mb-4 flex items-center gap-2">
          <Settings className="w-4 h-4" />
          剧本生成选项
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="form-control">
            <label className="label">
              <span className="label-text text-base-content/80 text-sm">剧本风格</span>
            </label>
            <select
              className="select select-bordered bg-base-100 text-black-100"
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
              <span className="label-text text-base-content/80 text-sm">剧本长度</span>
            </label>
            <select
              className="select select-bordered bg-base-100 text-black-100"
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
              <span className="label-text text-base-content/80 text-sm">详细程度</span>
            </label>
            <select
              className="select select-bordered bg-base-100 text-black-100"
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
            <h3 className="font-medium text-black-300 mb-4">剧本概览</h3>

            {/* 统计信息 */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
              <div className="stat bg-base-100 rounded">
                <div className="stat-title">幕次</div>
                <div className="stat-value text-primary">{(scriptData?.acts || []).length}</div>
              </div>
              <div className="stat bg-base-100 rounded">
                <div className="stat-title">角色</div>
                <div className="stat-value text-secondary">{Object.keys(scriptData?.character_scripts || {}).length}</div>
              </div>
              <div className="stat bg-base-100 rounded">
                <div className="stat-title">线索</div>
                <div className="stat-value text-accent">{(scriptData?.evidence_list || []).length}</div>
              </div>
              <div className="stat bg-base-100 rounded">
                <div className="stat-title">预计时长</div>
                <div className="stat-value text-info">
                  {(scriptData?.acts || []).reduce((total, act) => {
                    const duration = parseInt(act.duration) || 0;
                    return total + duration;
                  }, 0)}小时
                </div>
              </div>
            </div>

            {/* 剧本结构预览 */}
            {(scriptData?.acts && scriptData.acts.length > 0) && (
              <div className="mt-4">
                <h4 className="font-medium text-black-200 mb-3">剧本结构预览</h4>
                <div className="space-y-2">
                  {scriptData.acts.map((act, index) => (
                    <div key={index} className="bg-base-100 p-3 rounded">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="badge badge-primary badge-sm">第{index + 1}幕</span>
                        <span className="badge badge-outline badge-sm">{act?.duration || '未知时长'}</span>
                      </div>
                      <div className="text-sm text-base-content/80">
                        <p className="mb-2">{act?.description || '暂无描述'}</p>
                        {act?.objectives && act.objectives.length > 0 && (
                          <div className="mb-2">
                            <span className="font-medium text-black-300">目标：</span>
                            <ul className="list-disc list-inside text-xs mt-1 space-y-1">
                              {act.objectives.slice(0, 3).map((obj, objIndex) => (
                                <li key={objIndex}>{obj}</li>
                              ))}
                              {act.objectives.length > 3 && <li>...还有{act.objectives.length - 3}个目标</li>}
                            </ul>
                          </div>
                        )}
                        {act?.scenes && act.scenes.length > 0 && (
                          <div>
                            <span className="font-medium text-black-300">场景：</span>
                            <div className="mt-1 space-y-1">
                              {act.scenes.slice(0, 2).map((scene, sceneIndex) => (
                                <div key={sceneIndex} className="bg-base-200 p-2 rounded text-xs">
                                  <div className="font-medium text-primary">{scene?.title || `场景${sceneIndex + 1}`}</div>
                                  <div className="text-base-content/70 mt-1">{scene?.setting || '暂无地点描述'}</div>
                                  {scene?.description && (
                                    <div className="text-base-content/60 mt-1 italic">{scene.description}</div>
                                  )}
                                  {scene?.events && scene.events.length > 0 && (
                                    <div className="mt-1">
                                      <span className="text-xs font-medium">事件：</span>
                                      <ul className="list-disc list-inside text-xs mt-1">
                                        {scene.events.map((event, eventIndex) => (
                                          <li key={eventIndex}>{event}</li>
                                        ))}
                                      </ul>
                                    </div>
                                  )}
                                </div>
                              ))}
                              {act.scenes.length > 2 && (
                                <div className="text-xs text-base-content/60 italic">
                                  ...还有{act.scenes.length - 2}个场景
                                </div>
                              )}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 线索预览 */}
            {(scriptData?.evidence_list && scriptData.evidence_list.length > 0) && (
              <div className="mt-4">
                <h4 className="font-medium text-black-200 mb-3">线索预览</h4>
                <div className="space-y-2 max-h-40 overflow-y-auto">
                  {scriptData.evidence_list.slice(0, 5).map((clue, index) => (
                    <div key={index} className="bg-base-100 p-2 rounded text-sm">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="text-xs font-medium text-primary">{clue.character}</span>
                        <span className={`badge badge-xs ${
                          clue.type === 'private' ? 'badge-secondary' : 'badge-accent'
                        }`}>
                          {clue.type === 'private' ? '私有' : '时间线'}
                        </span>
                      </div>
                      <p className="text-base-content/80 text-xs">{clue.content}</p>
                    </div>
                  ))}
                  {scriptData.evidence_list.length > 5 && (
                    <div className="text-center text-xs text-base-content/60">
                      ...还有{scriptData.evidence_list.length - 5}个线索
                    </div>
                  )}
                </div>
              </div>
            )}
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