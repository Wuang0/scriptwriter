import React, { useState } from 'react';
import toast from 'react-hot-toast';
import MarkdownEditor, { MarkdownDisplay } from './MarkdownEditor';

const WorldviewStage = ({ project, onSubmitFeedback, onRegenerate, isLoading }) => {
  const [feedback, setFeedback] = useState('');
  const [isEditing, setIsEditing] = useState(false);
  const [editedContent, setEditedContent] = useState('');

  // 获取世界观数据
  const worldviewData = project.graph_state?.worldview || {};
  const draftContent = worldviewData.draft || '';
  const finalContent = worldviewData.final || '';

  const handleAccept = async () => {
    if (!draftContent && !editedContent) {
      toast.error('没有可接受的内容');
      return;
    }

    try {
      await onSubmitFeedback({
        worldview: {
          feedback: 'ACCEPT',
          final: editedContent || draftContent
        }
      });
      setIsEditing(false);
    } catch {
      toast.error('操作失败，请重试');
    }
  };

  const handleReject = async () => {
    if (!feedback.trim()) {
      toast.error('请提供修改意见');
      return;
    }

    try {
      await onSubmitFeedback({
        worldview: {
          feedback: `REJECT: ${feedback}`
        }
      });
      setFeedback('');
    } catch {
      toast.error('操作失败，请重试');
    }
  };

  const handleRegenerate = async () => {
    if (!onRegenerate) return;
    
    try {
      await onRegenerate();
      toast.success('正在重新生成世界观...');
    } catch {
      toast.error('重新生成失败，请重试');
    }
  };

  const handleEdit = () => {
    setEditedContent(finalContent || draftContent);
    setIsEditing(true);
  };

  const handleSaveEdit = async () => {
    if (!editedContent.trim()) {
      toast.error('内容不能为空');
      return;
    }

    try {
      await onSubmitFeedback({
        worldview: {
          feedback: 'ACCEPT',
          final: editedContent
        }
      });
      setIsEditing(false);
      setEditedContent('');
    } catch {
      toast.error('操作失败，请重试');
    }
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
    setEditedContent('');
  };

  if (!draftContent && !finalContent) {
    return (
      <div className="text-center py-8">
        <span className="loading loading-spinner loading-lg"></span>
        <p className="mt-4">AI正在为您生成世界观，请稍候...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-xl font-semibold mb-4">世界观设定</h3>

        {isEditing ? (
          /* 编辑模式 */
          <div className="space-y-4">
            <MarkdownEditor
              value={editedContent}
              onChange={setEditedContent}
              placeholder="编辑世界观内容..."
              height={256}
              disabled={isLoading}
              showPreview={true}
              viewMode="both"
            />
            <div className="flex gap-2">
              <button
                className="btn btn-primary"
                onClick={handleSaveEdit}
                disabled={isLoading}
              >
                {isLoading ? <span className="loading loading-spinner"></span> : null}
                保存修改
              </button>
              <button
                className="btn btn-ghost"
                onClick={handleCancelEdit}
                disabled={isLoading}
              >
                取消
              </button>
            </div>
          </div>
        ) : (
          /* 展示模式 */
          <div className="space-y-4">
            <div className="bg-base-200 rounded-lg p-6">
              <MarkdownDisplay source={finalContent || draftContent} />
            </div>

            {!finalContent ? (
              /* 草稿状态操作 */
              <div className="space-y-4">
                <div className="alert alert-info">
                  <span>这是AI生成的草稿，请您审阅并提供反馈</span>
                </div>

                <div className="flex flex-wrap gap-2">
                  <button
                    className="btn btn-success"
                    onClick={handleAccept}
                    disabled={isLoading}
                  >
                    {isLoading ? <span className="loading loading-spinner"></span> : null}
                    接受并继续
                  </button>
                  <button
                    className="btn btn-outline"
                    onClick={handleEdit}
                    disabled={isLoading}
                  >
                    编辑修改
                  </button>
                  {onRegenerate && (
                    <button
                      className="btn btn-warning btn-outline"
                      onClick={handleRegenerate}
                      disabled={isLoading}
                    >
                      重新生成
                    </button>
                  )}
                </div>

                <div className="space-y-2">
                  <label className="label">
                    <span className="label-text">或者提供修改意见：</span>
                  </label>
                  <textarea
                    className="textarea textarea-bordered w-full h-24 resize-none"
                    value={feedback}
                    onChange={(e) => setFeedback(e.target.value)}
                    placeholder="请描述您希望修改的地方..."
                    disabled={isLoading}
                  />
                  <button
                    className="btn btn-warning"
                    onClick={handleReject}
                    disabled={isLoading || !feedback.trim()}
                  >
                    {isLoading ? <span className="loading loading-spinner"></span> : null}
                    重新生成
                  </button>
                </div>
              </div>
            ) : (
              /* 已确认状态操作 */
              <div className="space-y-4">
                <div className="alert alert-success">
                  <span>✓ 世界观设定已确认</span>
                </div>
                <button
                  className="btn btn-outline"
                  onClick={handleEdit}
                  disabled={isLoading}
                >
                  再次编辑
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default WorldviewStage;