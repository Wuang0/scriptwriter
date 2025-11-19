import React, { useState, useRef, useEffect } from 'react';
import MarkdownRenderer from './MarkdownRenderer';
import { Edit, MessageSquare } from 'lucide-react';

const MarkdownEditor = ({
  value,
  onChange,
  placeholder = '输入Markdown内容...',
  maxLength = null,
  label = '',
  required = false,
  error = '',
  disabled = false
}) => {
  const [isEditing, setIsEditing] = useState(false);
  const textareaRef = useRef(null);

  // 进入编辑模式
  const handleEdit = () => {
    if (!disabled) {
      setIsEditing(true);
      // 聚焦textarea
      setTimeout(() => {
        if (textareaRef.current) {
          textareaRef.current.value = value || '';
          textareaRef.current.focus();
          // 将光标移到末尾
          const len = textareaRef.current.value.length;
          textareaRef.current.setSelectionRange(len, len);
        }
      }, 0);
    }
  };

  // 失去焦点时保存
  const handleBlur = () => {
    if (onChange && textareaRef.current) {
      onChange(textareaRef.current.value);
    }
    setIsEditing(false);
  };

  // 处理键盘事件
  const handleKeyDown = (e) => {
    if (e.key === 'Escape') {
      // 取消编辑，恢复原值
      if (textareaRef.current) {
        textareaRef.current.value = value || '';
      }
      setIsEditing(false);
    } else if (e.key === 'Enter' && e.ctrlKey) {
      // Ctrl+Enter 保存
      if (onChange && textareaRef.current) {
        onChange(textareaRef.current.value);
      }
      setIsEditing(false);
    }
  };

  // 自动调整textarea高度
  const adjustHeight = () => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 600)}px`;
    }
  };

  useEffect(() => {
    if (isEditing) {
      adjustHeight();
    }
  }, [isEditing]);

  // 字符计数
  const charCount = value?.length || 0;
  const isOverLimit = maxLength && charCount > maxLength;

  
  return (
    <div className="w-full">
      {label && (
        <div className="label">
          <span className="label-text font-medium text-gray-300">
            {label}
            {required && <span className="text-error ml-1">*</span>}
          </span>
        </div>
      )}

      <div
        className={`border border-base-300 rounded-lg overflow-hidden bg-base-100 min-h-[200px] relative ${
          !disabled ? 'cursor-text' : ''
        }`}
        onClick={!isEditing && !disabled ? handleEdit : undefined}
      >
        {isEditing ? (
          // 编辑模式 - 直接在预览区域编辑
          <div className="p-4">
            <textarea
              ref={textareaRef}
              defaultValue={value}
              onBlur={handleBlur}
              onKeyDown={handleKeyDown}
              placeholder={placeholder}
              disabled={disabled}
              className="w-full resize-none bg-transparent text-base-content leading-relaxed focus:outline-none font-mono text-sm min-h-[150px]"
              style={{
                border: 'none',
                outline: 'none',
                lineHeight: '1.6'
              }}
            />
            <div className="mt-2 text-xs text-base-content/70">
              按 <kbd className="px-1 py-0.5 bg-base-300 rounded text-xs text-base-content">Esc</kbd> 取消，按 <kbd className="px-1 py-0.5 bg-base-300 rounded text-xs text-base-content">Ctrl+Enter</kbd> 保存
            </div>
          </div>
        ) : (
          // 预览模式
          <div className="group relative min-h-[200px] p-4">
            {/* 空状态提示 */}
            {!value && !disabled && (
              <div className="absolute inset-0 flex items-center justify-center text-base-content/50 pointer-events-none">
                <div className="text-center">
                  <Edit className="w-8 h-8 mx-auto mb-2 opacity-50" />
                  <span className="text-sm">{placeholder}</span>
                  <div className="text-xs mt-1 text-base-content/40">点击开始编辑</div>
                </div>
              </div>
            )}

            {/* 预览内容 */}
            {value && (
              <MarkdownRenderer source={value} />
            )}

            {/* 悬停编辑按钮 */}
            {!disabled && (
              <button
                className="absolute top-2 right-2 btn btn-xs btn-ghost opacity-0 group-hover:opacity-100 transition-opacity bg-base-100 border border-base-300"
                onClick={(e) => {
                  e.stopPropagation();
                  handleEdit();
                }}
                title="编辑"
              >
                <Edit className="w-3 h-3" />
              </button>
            )}
          </div>
        )}
      </div>

      {/* 字符计数和错误信息 */}
      <div className="flex justify-between items-center mt-2">
        {maxLength && (
          <div className={`text-sm ${isOverLimit ? 'text-error' : 'text-base-content/70'}`}>
            {charCount} / {maxLength} 字符
          </div>
        )}
        {error && (
          <div className="text-sm text-error flex items-center gap-1">
            <MessageSquare className="w-4 h-4" />
            {error}
          </div>
        )}
      </div>
    </div>
  );
};


// 导出显示组件供其他地方使用
export const MarkdownDisplay = ({ source, className = '' }) => {
  // 添加错误处理和数据安全性检查
  try {
    // 确保source是字符串类型
    const safeSource = source ? String(source) : '';

    // 如果内容为空或无效，显示占位符
    if (!safeSource.trim()) {
      return <div className={`text-base-content/60 italic ${className}`}>暂无内容</div>;
    }

    return <MarkdownRenderer source={safeSource} className={className} />;
  } catch (error) {
    console.error('MarkdownDisplay渲染错误:', error);
    return (
      <div className={`text-error p-4 border border-error/20 rounded-lg bg-error/5 ${className}`}>
        <div className="text-sm">内容渲染出错</div>
        <div className="text-xs mt-1 opacity-70">请检查内容格式是否正确</div>
      </div>
    );
  }
};

export default MarkdownEditor;