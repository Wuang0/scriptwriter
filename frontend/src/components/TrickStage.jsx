import React, { useState, useEffect } from 'react';
import { Sparkles, RefreshCw, Save, Eye, Lightbulb, AlertTriangle, Target, Shield, Clock } from 'lucide-react';
import toast from 'react-hot-toast';
import MarkdownEditor, { MarkdownDisplay } from './MarkdownEditor';

const TrickStage = ({ project, onSubmitFeedback, isLoading }) => {
  const [trickData, setTrickData] = useState({
    murder_method: '',
    mystery_core: '',
    key_clues: [''],
    red_herrings: [''],
    timeline: [{ time: '', event: '' }],
    motivation: '',
    opportunity: '',
    cover_story: ''
  });
  const [isGenerating, setIsGenerating] = useState(false);
  const [previewMode, setPreviewMode] = useState(false);

  useEffect(() => {
    // 如果项目已有诡计数据，加载它
    const trickState = project?.graph_state?.trick || {};
    if (trickState.draft && typeof trickState.draft === 'object' && trickState.draft !== null) {
      // 只接受结构化对象格式
      setTrickData(trickState.draft);
    }
  }, [project]);

  const generateAITrick = async () => {
    const hasWorldview = project?.graph_state?.worldview?.final;
    const hasCharacters = project?.graph_state?.characters?.final;

    if (!hasWorldview || !hasCharacters) {
      toast.error('请先完成世界观和角色创建');
      return;
    }

    setIsGenerating(true);
    try {
      // 模拟AI生成核心诡计
      await new Promise(resolve => setTimeout(resolve, 3000));

      const generatedTrick = {
        murder_method: "毒杀 - 通过日常茶具下毒，毒药需要24小时后才会发作",
        mystery_core: "死者看似自然死亡，实为精心策划的毒杀。关键在于毒药的延迟性和下毒手法的隐蔽性",
        key_clues: [
          "死者私人茶杯中的微量毒药残留",
          "凶手购买特殊毒药的记录",
          "24小时时间差的完美不在场证明",
          "受害者死前的异常行为记录"
        ],
        red_herrings: [
          "死者与他人的金钱纠纷",
          "最近的威胁信件",
          "看似可能的意外事故",
          "其他嫌疑人的动机和机会"
        ],
        timeline: [
          { time: "案发前48小时", event: "凶手购买毒药" },
          { time: "案发前24小时", event: "凶手下毒" },
          { time: "案发时间", event: "受害者毒发身亡" },
          { time: "案发后", event: "凶手处理证据，建立不在场证明" }
        ],
        motivation: "复仇 - 多年前的商业背叛导致家破人亡",
        opportunity: "作为受害者的私人助理，能够接触到其日常用品",
        cover_story: "利用出差和视频通话制造完美不在场证明"
      };

      setTrickData(generatedTrick);
      toast.success('AI核心诡计生成成功！');
    } catch {
      toast.error('生成失败，请重试');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSubmit = () => {
    if (!trickData.murder_method.trim() || !trickData.mystery_core.trim()) {
      toast.error('请填写作案手法和核心谜题');
      return;
    }

    // 过滤空的关键线索和误导线索
    const filteredData = {
      ...trickData,
      key_clues: (trickData.key_clues || []).filter(clue => clue && clue.trim()),
      red_herrings: (trickData.red_herrings || []).filter(herring => herring && herring.trim()),
      timeline: (trickData.timeline || []).filter(event => event && event.time && event.time.trim() && event.event && event.event.trim())
    };

    // 使用与现有组件一致的数据结构
    onSubmitFeedback({
      trick: {
        feedback: 'ACCEPT',
        final: filteredData
      }
    });
  };

  const addKeyClue = () => {
    setTrickData(prev => ({
      ...prev,
      key_clues: [...(prev.key_clues || []), '']
    }));
  };

  const updateKeyClue = (index, value) => {
    setTrickData(prev => ({
      ...prev,
      key_clues: (prev.key_clues || []).map((clue, i) => i === index ? value : clue)
    }));
  };

  const removeKeyClue = (index) => {
    setTrickData(prev => ({
      ...prev,
      key_clues: (prev.key_clues || []).filter((_, i) => i !== index)
    }));
  };

  const addRedHerring = () => {
    setTrickData(prev => ({
      ...prev,
      red_herrings: [...(prev.red_herrings || []), '']
    }));
  };

  const updateRedHerring = (index, value) => {
    setTrickData(prev => ({
      ...prev,
      red_herrings: (prev.red_herrings || []).map((herring, i) => i === index ? value : herring)
    }));
  };

  const removeRedHerring = (index) => {
    setTrickData(prev => ({
      ...prev,
      red_herrings: (prev.red_herrings || []).filter((_, i) => i !== index)
    }));
  };

  const addTimelineEvent = () => {
    setTrickData(prev => ({
      ...prev,
      timeline: [...(prev.timeline || []), { time: '', event: '' }]
    }));
  };

  const updateTimelineEvent = (index, field, value) => {
    setTrickData(prev => ({
      ...prev,
      timeline: (prev.timeline || []).map((event, i) =>
        i === index ? { ...event, [field]: value } : event
      )
    }));
  };

  const removeTimelineEvent = (index) => {
    setTrickData(prev => ({
      ...prev,
      timeline: (prev.timeline || []).filter((_, i) => i !== index)
    }));
  };

  if (previewMode) {
    // 预览模式
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-black-100 flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-warning" />
            核心诡计预览
          </h2>
          <button
            className="btn btn-sm btn-primary gap-2"
            onClick={() => setPreviewMode(false)}
          >
            <Eye className="w-4 h-4" />
            返回编辑
          </button>
        </div>

        <div className="bg-base-200 rounded-lg p-6">
          <div className="prose prose-invert max-w-none">
            <h3 className="text-lg font-medium text-gray-200 mb-3">作案手法</h3>
            <p className="text-base-content/80 mb-6">{trickData.murder_method || '未填写'}</p>

            <h3 className="text-lg font-medium text-gray-200 mb-3">核心谜题</h3>
            <p className="text-base-content/80 mb-6">{trickData.mystery_core || '未填写'}</p>

            <h3 className="text-lg font-medium text-gray-200 mb-3">关键线索</h3>
            <ul className="list-disc list-inside text-base-content/80 space-y-2 mb-6">
              {(trickData.key_clues || []).filter(clue => clue && clue.trim()).map((clue, index) => (
                <li key={index}>{clue}</li>
              ))}
            </ul>

            <h3 className="text-lg font-medium text-gray-200 mb-3">误导线索</h3>
            <ul className="list-disc list-inside text-base-content/80 space-y-2 mb-6">
              {(trickData.red_herrings || []).filter(herring => herring && herring.trim()).map((herring, index) => (
                <li key={index}>{herring}</li>
              ))}
            </ul>

            <h3 className="text-lg font-medium text-gray-200 mb-3">作案时间线</h3>
            <div className="space-y-3 mb-6">
              {(trickData.timeline || []).filter(event => event && event.time && event.time.trim() && event.event && event.event.trim()).map((event, index) => (
                <div key={index} className="flex gap-4">
                  <span className="text-primary font-medium whitespace-nowrap">{event.time}</span>
                  <span className="text-base-content/80">{event.event}</span>
                </div>
              ))}
            </div>

            <h3 className="text-lg font-medium text-gray-200 mb-3">动机分析</h3>
            <p className="text-base-content/80 mb-6">{trickData.motivation || '未填写'}</p>

            <h3 className="text-lg font-medium text-gray-200 mb-3">作案机会</h3>
            <p className="text-base-content/80 mb-6">{trickData.opportunity || '未填写'}</p>

            <h3 className="text-lg font-medium text-gray-200 mb-3">掩盖手法</h3>
            <p className="text-base-content/80">{trickData.cover_story || '未填写'}</p>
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

  // 编辑模式
  return (
    <div className="space-y-6">
      {/* AI生成按钮 */}
      <div className="bg-gradient-to-r from-primary to-secondary rounded-lg p-6 text-center">
        <Sparkles className="w-12 h-12 text-white mx-auto mb-4" />
        <h3 className="text-xl font-semibold text-white mb-2">AI智能生成核心诡计</h3>
        <p className="text-white/80 mb-4">
          基于您的世界观和角色设定，AI将为您生成一个完整的推理核心
        </p>
        <button
          className="btn btn-lg btn-outline border-white text-white hover:bg-white hover:text-primary gap-2"
          onClick={generateAITrick}
          disabled={isGenerating}
        >
          {isGenerating ? (
            <>
              <RefreshCw className="w-5 h-5 animate-spin" />
              生成中...
            </>
          ) : (
            <>
              <Lightbulb className="w-5 h-5" />
              生成核心诡计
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
          预览
        </button>
      </div>

      {/* 作案手法 */}
      <div className="bg-base-200 rounded-lg p-6">
        <label className="form-control">
          <MarkdownEditor
            value={trickData.murder_method}
            onChange={(value) => setTrickData(prev => ({ ...prev, murder_method: value }))}
            placeholder="描述具体的作案手法，要具有独创性和合理性..."
            height={100}
            label={
              <span className="label-text font-medium text-black-100 flex items-center gap-2">
                <Target className="w-4 h-4" />
                作案手法
              </span>
            }
            hideToolbar={true}
            viewMode="edit"
          />
        </label>
      </div>

      {/* 核心谜题 */}
      <div className="bg-base-200 rounded-lg p-6">
        <MarkdownEditor
            value={trickData.mystery_core}
            onChange={(value) => setTrickData(prev => ({ ...prev, mystery_core: value }))}
            placeholder="描述整个案件的核心矛盾和推理关键..."
            height={100}
            label={
              <span className="label-text font-medium text-black-100 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4" />
                核心谜题
              </span>
            }
            hideToolbar={true}
            viewMode="edit"
          />
      </div>

      {/* 关键线索 */}
      <div className="bg-base-200 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-medium text-black-100 flex items-center gap-2">
            <Shield className="w-4 h-4" />
            关键线索
          </h3>
          <button className="btn btn-sm btn-primary" onClick={addKeyClue}>
            添加线索
          </button>
        </div>
        <div className="space-y-3">
          {(trickData.key_clues || []).map((clue, index) => (
            <div key={index} className="flex gap-2">
              <input
                type="text"
                className="input input-bordered flex-1 bg-base-100 text-black-100"
                placeholder={`关键线索 ${index + 1}`}
                value={clue || ''}
                onChange={(e) => updateKeyClue(index, e.target.value)}
              />
              {(trickData.key_clues || []).length > 1 && (
                <button
                  className="btn btn-error btn-sm"
                  onClick={() => removeKeyClue(index)}
                >
                  删除
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 误导线索 */}
      <div className="bg-base-200 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-medium text-black-100">误导线索</h3>
          <button className="btn btn-sm btn-secondary" onClick={addRedHerring}>
            添加误导
          </button>
        </div>
        <div className="space-y-3">
          {(trickData.red_herrings || []).map((herring, index) => (
            <div key={index} className="flex gap-2">
              <input
                type="text"
                className="input input-bordered flex-1 bg-base-100 text-black-100"
                placeholder={`误导线索 ${index + 1}`}
                value={herring || ''}
                onChange={(e) => updateRedHerring(index, e.target.value)}
              />
              {(trickData.red_herrings || []).length > 1 && (
                <button
                  className="btn btn-error btn-sm"
                  onClick={() => removeRedHerring(index)}
                >
                  删除
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 时间线 */}
      <div className="bg-base-200 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-medium text-black-100 flex items-center gap-2">
            <Clock className="w-4 h-4" />
            作案时间线
          </h3>
          <button className="btn btn-sm btn-accent" onClick={addTimelineEvent}>
            添加时间点
          </button>
        </div>
        <div className="space-y-3">
          {(trickData.timeline || []).map((event, index) => (
            <div key={index} className="flex gap-2">
              <input
                type="text"
                className="input input-bordered w-1/3 bg-base-100 text-black-100"
                placeholder="时间点"
                value={event?.time || ''}
                onChange={(e) => updateTimelineEvent(index, 'time', e.target.value)}
              />
              <input
                type="text"
                className="input input-bordered flex-1 bg-base-100 text-black-100"
                placeholder="事件描述"
                value={event?.event || ''}
                onChange={(e) => updateTimelineEvent(index, 'event', e.target.value)}
              />
              {(trickData.timeline || []).length > 1 && (
                <button
                  className="btn btn-error btn-sm"
                  onClick={() => removeTimelineEvent(index)}
                >
                  删除
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 动机、机会和掩盖 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="bg-base-200 rounded-lg p-6">
          <label className="form-control">
            <div className="label">
              <span className="label-text font-medium text-black-100">作案动机</span>
            </div>
            <textarea
              className="textarea textarea-bordered h-20 bg-base-100 text-black-100"
              placeholder="描述凶手的作案动机..."
              value={trickData.motivation}
              onChange={(e) => setTrickData(prev => ({ ...prev, motivation: e.target.value }))}
            />
          </label>
        </div>

        <div className="bg-base-200 rounded-lg p-6">
          <label className="form-control">
            <div className="label">
              <span className="label-text font-medium text-black-100">作案机会</span>
            </div>
            <textarea
              className="textarea textarea-bordered h-20 bg-base-100 text-black-100"
              placeholder="描述凶手如何获得作案机会..."
              value={trickData.opportunity}
              onChange={(e) => setTrickData(prev => ({ ...prev, opportunity: e.target.value }))}
            />
          </label>
        </div>

        <div className="bg-base-200 rounded-lg p-6">
          <label className="form-control">
            <div className="label">
              <span className="label-text font-medium text-black-100">掩盖手法</span>
            </div>
            <textarea
              className="textarea textarea-bordered h-20 bg-base-100 text-black-100"
              placeholder="描述如何掩盖犯罪行为..."
              value={trickData.cover_story}
              onChange={(e) => setTrickData(prev => ({ ...prev, cover_story: e.target.value }))}
            />
          </label>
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
    </div>
  );
};

export default TrickStage;