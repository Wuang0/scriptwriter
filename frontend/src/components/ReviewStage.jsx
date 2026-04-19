import React, { useState, useEffect } from 'react';
import { CheckCircle, AlertTriangle, FileCheck, Edit, Save, Download, Eye, Star, MessageSquare, Send, Users, BookOpen, Target, Map, Clock } from 'lucide-react';
import toast from 'react-hot-toast';
import MarkdownEditor, { MarkdownDisplay } from './MarkdownEditor';

const ReviewStage = ({ project, onSubmitFeedback, isLoading }) => {
  const defaultReviewData = {
    overall_score: 0,
    reviews: {
      worldview: { score: 0, comments: '', issues: [] },
      characters: { score: 0, comments: '', issues: [] },
      trick: { score: 0, comments: '', issues: [] },
      clues: { score: 0, comments: '', issues: [] },
      script: { score: 0, comments: '', issues: [] }
    },
    final_notes: '',
    approved: false,
    suggestions: []
  };

  const [reviewData, setReviewData] = useState(defaultReviewData);
  const [isGeneratingReview, setIsGeneratingReview] = useState(false);
  const [previewMode, setPreviewMode] = useState(false);
  const [activeReviewTab, setActiveReviewTab] = useState('worldview');

  useEffect(() => {
    const reviewState = project?.graph_state?.review || {};
    if (reviewState.draft && typeof reviewState.draft === 'object') {
      const draftData = reviewState.draft;
      setReviewData({
        overall_score: draftData.overall_score ?? defaultReviewData.overall_score,
        reviews: {
          ...defaultReviewData.reviews,
          ...(draftData.reviews || {})
        },
        final_notes: draftData.final_notes ?? defaultReviewData.final_notes,
        approved: draftData.approved ?? defaultReviewData.approved,
        suggestions: draftData.suggestions ?? defaultReviewData.suggestions
      });
    }
  }, [project]);

  const generateAIReview = async () => {
    const hasScript = project?.graph_state?.script?.final;

    if (!hasScript) {
      toast.error('请先完成剧本生成');
      return;
    }

    setIsGeneratingReview(true);
    try {
      // 模拟AI生成审查报告
      await new Promise(resolve => setTimeout(resolve, 4000));

      const generatedReview = {
        overall_score: 85,
        reviews: {
          worldview: {
            score: 88,
            comments: '世界观设定完整，背景丰富，为故事提供了良好的基础设定。时代背景和地域特色具有独特性。',
            issues: [
              '建议增加更多社会文化背景描述',
              '某些设定可以更加详细，增加玩家的代入感'
            ]
          },
          characters: {
            score: 82,
            comments: '角色设定基本完整，各有特色。主角与配角之间的关系网络较为清晰，人物动机合理。',
            issues: [
              '部分角色的背景故事可以更加深入',
              '角色之间的互动关系可以更加复杂化'
            ]
          },
          trick: {
            score: 90,
            comments: '核心诡计设计巧妙，推理逻辑严密。红鲱鱼设置合理，既有误导性又不会让玩家感到欺骗。',
            issues: [
              '某些关键线索的隐蔽性可能过高',
              '建议增加一些中等难度的推理环节'
            ]
          },
          clues: {
            score: 85,
            comments: '线索分发基本均衡，公共线索与私有线索的比例合理。时间线索安排得当。',
            issues: [
              '部分角色的私有线索数量不均',
              '场景线索的重要性分级可以更加明确'
            ]
          },
          script: {
            score: 80,
            comments: '剧本结构完整，幕次安排合理。角色任务分配清晰，时间控制较好。',
            issues: [
              '某些幕次的时长可能需要调整',
              '角色台词建议可以更加多样化'
            ]
          }
        },
        final_notes: '整体来看，这是一个质量较高的剧本杀作品。世界观设定独特，诡计设计精巧，角色塑造立体。经过一些细节调整后，完全可以投入实际游戏使用。建议在发布前进行一次小范围测试，以确保游戏体验的流畅性。',
        approved: true,
        suggestions: [
          '进行一次小规模试玩测试',
          '根据测试反馈调整部分线索的隐蔽性',
          '增加角色背景故事的细节描述',
          '优化某些幕次的时间安排'
        ]
      };

      setReviewData(generatedReview);
      toast.success('AI审查报告生成成功！');
    } catch {
      toast.error('生成失败，请重试');
    } finally {
      setIsGeneratingReview(false);
    }
  };

  const downloadReport = (format) => {
    // TODO: 实现报告下载功能
    toast(`下载${format}格式报告功能开发中...`);
  };

  const handleSubmit = () => {
    if (reviewData.overall_score === 0) {
      toast.error('请完成审查评估');
      return;
    }

    // 使用与现有组件一致的数据结构
    onSubmitFeedback({
      review: {
        feedback: 'ACCEPT',
        final: reviewData
      }
    });
  };

  const updateReviewScore = (category, score) => {
    setReviewData(prev => ({
      ...prev,
      reviews: {
        ...prev.reviews,
        [category]: {
          ...prev.reviews[category],
          score: score
        }
      }
    }));

    // 更新总分
    const newReviews = { ...reviewData.reviews, [category]: { ...reviewData.reviews[category], score } };
    const scores = Object.values(newReviews).map(r => r.score);
    const average = scores.reduce((sum, score) => sum + score, 0) / scores.length;
    setReviewData(prev => ({ ...prev, overall_score: Math.round(average) }));
  };

  const updateReviewComments = (category, comments) => {
    setReviewData(prev => ({
      ...prev,
      reviews: {
        ...prev.reviews,
        [category]: {
          ...prev.reviews[category],
          comments
        }
      }
    }));
  };

  const addIssue = (category) => {
    setReviewData(prev => ({
      ...prev,
      reviews: {
        ...prev.reviews,
        [category]: {
          ...prev.reviews[category],
          issues: [...prev.reviews[category].issues, '']
        }
      }
    }));
  };

  const updateIssue = (category, index, value) => {
    setReviewData(prev => ({
      ...prev,
      reviews: {
        ...prev.reviews,
        [category]: {
          ...prev.reviews[category],
          issues: prev.reviews[category].issues.map((issue, i) => i === index ? value : issue)
        }
      }
    }));
  };

  const removeIssue = (category, index) => {
    setReviewData(prev => ({
      ...prev,
      reviews: {
        ...prev.reviews,
        [category]: {
          ...prev.reviews[category],
          issues: prev.reviews[category].issues.filter((_, i) => i !== index)
        }
      }
    }));
  };

  const getScoreColor = (score) => {
    if (score >= 90) return 'text-success';
    if (score >= 80) return 'text-warning';
    if (score >= 70) return 'text-info';
    return 'text-error';
  };

  const getScoreBadge = (score) => {
    if (score >= 90) return 'badge-success';
    if (score >= 80) return 'badge-warning';
    if (score >= 70) return 'badge-info';
    return 'badge-error';
  };

  if (!project) {
    return (
      <div className="text-center py-8">
        <span className="loading loading-spinner loading-lg"></span>
        <p className="mt-4">加载项目数据中...</p>
      </div>
    );
  }

  if (previewMode) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-black-100 flex items-center gap-2">
            <FileCheck className="w-5 h-5 text-primary" />
            最终审查报告
          </h2>
          <div className="flex gap-2">
            <button
              className="btn btn-sm btn-outline gap-2"
              onClick={() => downloadReport('pdf')}
            >
              <Download className="w-4 h-4" />
              下载报告
            </button>
            <button
              className="btn btn-sm btn-primary gap-2"
              onClick={() => setPreviewMode(false)}
            >
              <Edit className="w-4 h-4" />
              返回编辑
            </button>
          </div>
        </div>

        {/* 总体评分 */}
        <div className="bg-gradient-to-r from-primary to-secondary rounded-lg p-8 text-center">
          <h3 className="text-2xl font-bold text-white mb-4">综合评分</h3>
          <div className={`text-6xl font-bold ${getScoreColor(reviewData.overall_score)}`}>
            {reviewData.overall_score}
          </div>
          <div className="flex justify-center gap-1 mt-4">
            {[1, 2, 3, 4, 5].map((star) => (
              <Star
                key={star}
                className={`w-8 h-8 ${
                  star <= Math.round(reviewData.overall_score / 20)
                    ? 'fill-yellow-400 text-yellow-400'
                    : 'text-black-600'
                }`}
              />
            ))}
          </div>
          <div className="mt-4">
            <span className={`badge badge-lg ${getScoreBadge(reviewData.overall_score)}`}>
              {reviewData.overall_score >= 90 ? '优秀' :
               reviewData.overall_score >= 80 ? '良好' :
               reviewData.overall_score >= 70 ? '及格' : '需要改进'}
            </span>
          </div>
        </div>

        {/* 各项评分 */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-base-200 rounded-lg p-6">
            <h4 className="font-medium text-black-200 mb-4 flex items-center gap-2">
              <BookOpen className="w-4 h-4" />
              世界观设定
            </h4>
            <div className={`text-3xl font-bold ${getScoreColor(reviewData.reviews.worldview.score)}`}>
              {reviewData.reviews.worldview.score}分
            </div>
            <p className="text-base-content/80 mt-2 text-sm">{reviewData.reviews.worldview.comments}</p>
          </div>

          <div className="bg-base-200 rounded-lg p-6">
            <h4 className="font-medium text-black-200 mb-4 flex items-center gap-2">
              <Users className="w-4 h-4" />
              角色塑造
            </h4>
            <div className={`text-3xl font-bold ${getScoreColor(reviewData.reviews.characters.score)}`}>
              {reviewData.reviews.characters.score}分
            </div>
            <p className="text-base-content/80 mt-2 text-sm">{reviewData.reviews.characters.comments}</p>
          </div>

          <div className="bg-base-200 rounded-lg p-6">
            <h4 className="font-medium text-black-200 mb-4 flex items-center gap-2">
              <Target className="w-4 h-4" />
              核心诡计
            </h4>
            <div className={`text-3xl font-bold ${getScoreColor(reviewData.reviews.trick.score)}`}>
              {reviewData.reviews.trick.score}分
            </div>
            <p className="text-base-content/80 mt-2 text-sm">{reviewData.reviews.trick.comments}</p>
          </div>

          <div className="bg-base-200 rounded-lg p-6">
            <h4 className="font-medium text-black-200 mb-4 flex items-center gap-2">
              <Map className="w-4 h-4" />
              线索分发
            </h4>
            <div className={`text-3xl font-bold ${getScoreColor(reviewData.reviews.clues.score)}`}>
              {reviewData.reviews.clues.score}分
            </div>
            <p className="text-base-content/80 mt-2 text-sm">{reviewData.reviews.clues.comments}</p>
          </div>

          <div className="bg-base-200 rounded-lg p-6 md:col-span-2">
            <h4 className="font-medium text-black-200 mb-4 flex items-center gap-2">
              <Clock className="w-4 h-4" />
              剧本质量
            </h4>
            <div className={`text-3xl font-bold ${getScoreColor(reviewData.reviews.script.score)}`}>
              {reviewData.reviews.script.score}分
            </div>
            <p className="text-base-content/80 mt-2 text-sm">{reviewData.reviews.script.comments}</p>
          </div>
        </div>

        {/* 主要问题 */}
        <div className="bg-base-200 rounded-lg p-6">
          <h4 className="font-medium text-black-200 mb-4 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-warning" />
            主要问题与改进建议
          </h4>
          <div className="space-y-4">
            {Object.entries(reviewData.reviews).map(([category, review]) => (
              review.issues.length > 0 && (
                <div key={category} className="bg-base-100 rounded p-4">
                  <h5 className="font-medium text-primary mb-2 capitalize">{category}</h5>
                  <ul className="list-disc list-inside text-base-content/80 space-y-1">
                    {review.issues.filter(issue => issue.trim()).map((issue, index) => (
                      <li key={index}>{issue}</li>
                    ))}
                  </ul>
                </div>
              )
            ))}
          </div>
        </div>

        {/* 最终意见 */}
        {reviewData.final_notes && (
          <div className="bg-base-200 rounded-lg p-6">
            <h4 className="font-medium text-black-200 mb-4 flex items-center gap-2">
              <MessageSquare className="w-4 h-4" />
              最终意见
            </h4>
            <div className="bg-base-100 rounded">
              <MarkdownDisplay source={reviewData.final_notes} className="p-4" />
            </div>
          </div>
        )}

        {/* 改进建议 */}
        {reviewData.suggestions.length > 0 && (
          <div className="bg-base-200 rounded-lg p-6">
            <h4 className="font-medium text-black-200 mb-4">改进建议</h4>
            <div className="grid gap-2">
              {reviewData.suggestions.map((suggestion, index) => (
                <div key={index} className="bg-base-100 p-3 rounded flex items-center gap-3">
                  <span className="badge badge-outline badge-sm">{index + 1}</span>
                  <span className="text-black-300">{suggestion}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 审批状态 */}
        <div className="bg-base-200 rounded-lg p-6 text-center">
          <div className="flex items-center justify-center gap-3">
            <CheckCircle className={`w-8 h-8 ${reviewData.approved ? 'text-success' : 'text-error'}`} />
            <span className={`text-xl font-bold ${reviewData.approved ? 'text-success' : 'text-error'}`}>
              {reviewData.approved ? '审查通过 - 项目可以发布' : '需要修改 - 请根据反馈进行调整'}
            </span>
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
                保存审查结果
              </>
            )}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* AI审查按钮 */}
      <div className="bg-gradient-to-r from-warning to-error rounded-lg p-6 text-center">
        <FileCheck className="w-12 h-12 text-white mx-auto mb-4" />
        <h3 className="text-xl font-semibold text-white mb-2">AI智能审查</h3>
        <p className="text-white/80 mb-4">
          AI将全面审查您的剧本杀项目，从逻辑性、可玩性、平衡性等多个维度进行评估
        </p>
        <button
          className="btn btn-lg btn-outline border-white text-white hover:bg-white hover:text-warning gap-2"
          onClick={generateAIReview}
          disabled={isGeneratingReview}
        >
          {isGeneratingReview ? (
            <>
              <div className="loading loading-spinner"></div>
              审查中...
            </>
          ) : (
            <>
              <Eye className="w-5 h-5" />
              开始智能审查
            </>
          )}
        </button>
      </div>

      {/* 操作按钮 */}
      <div className="flex gap-2 justify-end">
        {reviewData.overall_score > 0 && (
          <button
            className="btn btn-sm btn-primary gap-2"
            onClick={() => setPreviewMode(true)}
          >
            <Eye className="w-4 h-4" />
            预览报告
          </button>
        )}
      </div>

      {/* 审查标签页 */}
      <div className="bg-base-200 rounded-lg p-6">
        <div className="tabs tabs-boxed mb-6">
          {['worldview', 'characters', 'trick', 'clues', 'script'].map((tab) => (
            <button
              key={tab}
              className={`tab ${activeReviewTab === tab ? 'tab-active' : ''}`}
              onClick={() => setActiveReviewTab(tab)}
            >
              {tab === 'worldview' && '世界观'}
              {tab === 'characters' && '角色'}
              {tab === 'trick' && '诡计'}
              {tab === 'clues' && '线索'}
              {tab === 'script' && '剧本'}
            </button>
          ))}
        </div>

        {/* 当前标签页内容 */}
        {activeReviewTab && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-medium text-black-300">
                {activeReviewTab === 'worldview' && '世界观设定审查'}
                {activeReviewTab === 'characters' && '角色塑造审查'}
                {activeReviewTab === 'trick' && '核心诡计审查'}
                {activeReviewTab === 'clues' && '线索分发审查'}
                {activeReviewTab === 'script' && '剧本质量审查'}
              </h3>
              <div className="flex items-center gap-3">
                <span className="text-base-content/80">评分：</span>
                <input
                  type="number"
                  className="input input-bordered w-20 bg-base-100 text-black-100"
                  min="0"
                  max="100"
                  value={reviewData.reviews[activeReviewTab].score}
                  onChange={(e) => updateReviewScore(activeReviewTab, parseInt(e.target.value) || 0)}
                />
                <span className="text-base-content/80">/100</span>
              </div>
            </div>

            <MarkdownEditor
              value={reviewData.reviews[activeReviewTab].comments}
              onChange={(value) => updateReviewComments(activeReviewTab, value)}
              placeholder="请输入对此项的详细评价..."
              height={120}
              label="评论意见"
              hideToolbar={true}
              viewMode="edit"
            />

            <div>
              <div className="flex items-center justify-between mb-3">
                <span className="text-base-content/80">问题与改进建议</span>
                <button className="btn btn-sm btn-outline" onClick={() => addIssue(activeReviewTab)}>
                  添加问题
                </button>
              </div>
              <div className="space-y-2">
                {reviewData.reviews[activeReviewTab].issues.map((issue, index) => (
                  <div key={index} className="flex gap-2">
                    <input
                      type="text"
                      className="input input-bordered flex-1 bg-base-100 text-black-100"
                      placeholder={`问题 ${index + 1}`}
                      value={issue}
                      onChange={(e) => updateIssue(activeReviewTab, index, e.target.value)}
                    />
                    {reviewData.reviews[activeReviewTab].issues.length > 1 && (
                      <button
                        className="btn btn-error btn-sm"
                        onClick={() => removeIssue(activeReviewTab, index)}
                      >
                        删除
                      </button>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* 最终意见 */}
      <div className="bg-base-200 rounded-lg p-6">
        <MarkdownEditor
          value={reviewData.final_notes}
          onChange={(value) => setReviewData(prev => ({ ...prev, final_notes: value }))}
          placeholder="请输入最终的总体评价和建议..."
          height={150}
          label="最终审查意见"
          hideToolbar={true}
          viewMode="edit"
        />
      </div>

      {/* 审批决定 */}
      <div className="bg-base-200 rounded-lg p-6">
        <div className="flex items-center gap-4">
          <span className="font-medium text-black-300">审批决定：</span>
          <label className="cursor-pointer flex items-center gap-2">
            <input
              type="radio"
              name="approval"
              className="radio radio-success"
              checked={reviewData.approved}
              onChange={() => setReviewData(prev => ({ ...prev, approved: true }))}
            />
            <span className="text-success">通过</span>
          </label>
          <label className="cursor-pointer flex items-center gap-2">
            <input
              type="radio"
              name="approval"
              className="radio radio-error"
              checked={!reviewData.approved}
              onChange={() => setReviewData(prev => ({ ...prev, approved: false }))}
            />
            <span className="text-error">需要修改</span>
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
              保存审查结果
            </>
          )}
        </button>
      </div>
    </div>
  );
};

export default ReviewStage;