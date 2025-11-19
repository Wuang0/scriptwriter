import React, { useState } from 'react';
import toast from 'react-hot-toast';
import MarkdownRenderer from './MarkdownRenderer';

const BaseStage = ({
  title,
  project,
  stageKey,
  onSubmitFeedback,
  isLoading,
  children,
  acceptButtonText = '接受并继续',
  rejectButtonText = '要求修改'
}) => {
  const [feedback, setFeedback] = useState('');
  const [isEditing, setIsEditing] = useState(false);
  const [editedContent, setEditedContent] = useState('');

  // 获取当前阶段数据
  const stageData = project?.graph_state?.[stageKey] || {};
  const draftContent = stageData.draft || '';
  const finalContent = stageData.final || '';
  const contentToEdit = editedContent || draftContent;

  const handleAccept = async () => {
    if (!contentToEdit) {
      toast.error('没有可接受的内容');
      return;
    }

    try {
      await onSubmitFeedback({
        [stageKey]: {
          feedback: 'ACCEPT',
          final: contentToEdit
        }
      });
      setIsEditing(false);
      setEditedContent('');
      toast.success('已接受内容');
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
        [stageKey]: {
          feedback: `REJECT: ${feedback}`
        }
      });
      setFeedback('');
      toast.success('已提交修改意见');
    } catch {
      toast.error('操作失败，请重试');
    }
  };

  const handleEdit = () => {
    setEditedContent(draftContent);
    setIsEditing(true);
  };

  const handleSaveEdit = () => {
    setIsEditing(false);
    toast.success('已保存编辑');
  };

  const handleCancelEdit = () => {
    setEditedContent('');
    setIsEditing(false);
  };

  return (
    <div className="space-y-6">
      {/* 标题 */}
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">{title}</h2>
        {finalContent && (
          <span className="badge badge-success">已完成</span>
        )}
      </div>

      {/* 内容区域 */}
      <div className="bg-base-100 rounded-lg p-6 border border-base-300">
        {isEditing ? (
          // 编辑模式
          <div className="space-y-4">
            <textarea
              value={editedContent}
              onChange={(e) => setEditedContent(e.target.value)}
              className="textarea textarea-bordered w-full min-h-[300px] font-mono text-sm"
              placeholder="编辑内容..."
            />
            <div className="flex gap-2">
              <button
                className="btn btn-primary"
                onClick={handleSaveEdit}
                disabled={isLoading}
              >
                保存编辑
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
          // 显示模式
          <div className="space-y-4">
            <div className="flex justify-between items-start">
              <div className="flex-1">
                {contentToEdit ? (
                  <MarkdownRenderer source={contentToEdit} />
                ) : (
                  <div className="text-center py-12 text-base-content/60">
                    <p>暂无内容</p>
                  </div>
                )}
              </div>
              {draftContent && !finalContent && (
                <button
                  className="btn btn-ghost btn-sm ml-4"
                  onClick={handleEdit}
                  disabled={isLoading}
                >
                  编辑
                </button>
              )}
            </div>
          </div>
        )}
      </div>

      {/* 自定义内容区域 */}
      {children && (
        <div className="bg-base-100 rounded-lg p-6 border border-base-300">
          {children}
        </div>
      )}

      {/* 操作区域 */}
      {!finalContent && draftContent && (
        <div className="space-y-4">
          {/* 反馈输入 */}
          <div className="bg-base-100 rounded-lg p-6 border border-base-300">
            <h3 className="text-lg font-semibold mb-4">修改意见</h3>
            <textarea
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
              className="textarea textarea-bordered w-full"
              placeholder="请说明需要修改的地方..."
              rows={3}
            />
          </div>

          {/* 操作按钮 */}
          <div className="flex gap-4">
            <button
              className="btn btn-primary"
              onClick={handleAccept}
              disabled={isLoading}
            >
              {isLoading ? <span className="loading loading-spinner"></span> : ''}
              {acceptButtonText}
            </button>
            <button
              className="btn btn-outline"
              onClick={handleReject}
              disabled={isLoading}
            >
              {rejectButtonText}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default BaseStage;