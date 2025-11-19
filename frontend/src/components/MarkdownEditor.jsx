import React, { useState } from 'react';
import MDEditor from '@uiw/react-md-editor';
import ReactMarkdown from 'react-markdown';
import { Eye, Edit, FileText, MessageSquare } from 'lucide-react';

const MarkdownEditor = ({
  value,
  onChange,
  placeholder = '输入Markdown内容...',
  height = 400,
  showPreview = true,
  viewMode = 'edit', // 'edit', 'preview', 'both'
  hideToolbar = false,
  maxLength = null,
  label = '',
  required = false,
  error = '',
  disabled = false
}) => {
  const [mode, setMode] = useState(viewMode);

  const handleModeChange = (newMode) => {
    if (mode !== newMode) {
      setMode(newMode);
    }
  };

  const getEditorHeight = () => {
    if (height < 200) return 200;
    if (height > 800) return 800;
    return height;
  };

  const editorHeight = getEditorHeight();

  // 自定义预览组件
  const MarkdownPreview = ({ source }) => (
    <div className="prose prose-sm max-w-none p-4 bg-white rounded-b-lg min-h-[200px] text-black">
      {source ? (
        <ReactMarkdown
          components={{
            h1: ({node, ...props}) => <h1 className="text-2xl font-bold text-black mb-4" {...props} />,
            h2: ({node, ...props}) => <h2 className="text-xl font-semibold text-black mb-3" {...props} />,
            h3: ({node, ...props}) => <h3 className="text-lg font-medium text-black mb-2" {...props} />,
            p: ({node, ...props}) => <p className="text-black mb-4 leading-relaxed" {...props} />,
            ul: ({node, ...props}) => <ul className="list-disc list-inside text-black mb-4 space-y-2" {...props} />,
            ol: ({node, ...props}) => <ol className="list-decimal list-inside text-black mb-4 space-y-2" {...props} />,
            li: ({node, ...props}) => <li className="text-black" {...props} />,
            blockquote: ({node, ...props}) => <blockquote className="border-l-4 border-blue-500 pl-4 py-2 my-4 bg-gray-50 italic text-gray-700" {...props} />,
            code: ({node, inline, ...props}) => (
              <code className="bg-gray-100 px-2 py-1 rounded text-sm text-gray-800 border" {...props} />
            ),
            strong: ({node, ...props}) => <strong className="font-semibold text-black" {...props} />,
            em: ({node, ...props}) => <em className="italic text-gray-700" {...props} />,
            a: ({node, ...props}) => <a className="text-blue-600 hover:text-blue-800 underline" {...props} />,
            hr: ({node, ...props}) => <hr className="border-gray-300 my-6" {...props} />
          }}
        >
          {source}
        </ReactMarkdown>
      ) : (
        <div className="text-gray-400 italic">暂无内容</div>
      )}
    </div>
  );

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

      {/* 模式切换按钮 */}
      {showPreview && (
        <div className="flex gap-1 mb-2">
          <button
            className={`btn btn-sm ${mode === 'edit' ? 'btn-primary' : 'btn-ghost'}`}
            onClick={() => handleModeChange('edit')}
            disabled={disabled}
          >
            <Edit className="w-4 h-4" />
            编辑
          </button>
          <button
            className={`btn btn-sm ${mode === 'preview' ? 'btn-primary' : 'btn-ghost'}`}
            onClick={() => handleModeChange('preview')}
            disabled={disabled}
          >
            <Eye className="w-4 h-4" />
            预览
          </button>
          <button
            className={`btn btn-sm ${mode === 'both' ? 'btn-primary' : 'btn-ghost'}`}
            onClick={() => handleModeChange('both')}
            disabled={disabled}
          >
            <FileText className="w-4 h-4" />
            分屏
          </button>
        </div>
      )}

      {/* 编辑器区域 */}
      {mode === 'edit' && (
        <div className="border border-base-300 rounded-lg overflow-hidden">
          <MDEditor
            value={value || ''}
            onChange={(val) => {
              if (onChange) {
                onChange(val || '');
              }
            }}
            height={editorHeight}
            preview={hideToolbar ? 'edit' : 'preview'}
            hideToolbar={hideToolbar}
            textareaProps={{
              placeholder,
              disabled,
              className: 'bg-base-100 text-gray-100'
            }}
            data-color-mode="dark"
            className="bg-base-100"
          />
        </div>
      )}

      {/* 预览区域 */}
      {mode === 'preview' && (
        <div className="border border-base-300 rounded-lg overflow-hidden">
          <MarkdownPreview source={value} />
        </div>
      )}

      {/* 分屏编辑器 */}
      {mode === 'both' && (
        <div className="border border-base-300 rounded-lg overflow-hidden">
          <MDEditor
            value={value || ''}
            onChange={(val) => {
              if (onChange) {
                onChange(val || '');
              }
            }}
            height={editorHeight}
            preview="live"
            hideToolbar={hideToolbar}
            textareaProps={{
              placeholder,
              disabled,
              className: 'bg-base-100 text-gray-100'
            }}
            data-color-mode="dark"
            className="bg-base-100"
          />
        </div>
      )}

      {/* 字符计数和错误信息 */}
      <div className="flex justify-between items-center mt-2">
        {maxLength && (
          <div className={`text-sm ${isOverLimit ? 'text-error' : 'text-gray-500'}`}>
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

// 简单的Markdown显示组件（只读）
export const MarkdownDisplay = ({ source, className = '' }) => {
  return (
    <div className={`prose prose-sm max-w-none p-4 bg-white rounded-lg min-h-[100px] text-black ${className}`}>
      {source ? (
        <ReactMarkdown
          components={{
            h1: ({node, ...props}) => <h1 className="text-2xl font-bold text-black mb-4" {...props} />,
            h2: ({node, ...props}) => <h2 className="text-xl font-semibold text-black mb-3" {...props} />,
            h3: ({node, ...props}) => <h3 className="text-lg font-medium text-black mb-2" {...props} />,
            p: ({node, ...props}) => <p className="text-black mb-4 leading-relaxed" {...props} />,
            ul: ({node, ...props}) => <ul className="list-disc list-inside text-black mb-4 space-y-2" {...props} />,
            ol: ({node, ...props}) => <ol className="list-decimal list-inside text-black mb-4 space-y-2" {...props} />,
            li: ({node, ...props}) => <li className="text-black" {...props} />,
            blockquote: ({node, ...props}) => <blockquote className="border-l-4 border-blue-500 pl-4 py-2 my-4 bg-gray-50 italic text-gray-700" {...props} />,
            code: ({node, inline, ...props}) => (
              <code className="bg-gray-100 px-2 py-1 rounded text-sm text-gray-800 border" {...props} />
            ),
            strong: ({node, ...props}) => <strong className="font-semibold text-black" {...props} />,
            em: ({node, ...props}) => <em className="italic text-gray-700" {...props} />,
            a: ({node, ...props}) => <a className="text-blue-600 hover:text-blue-800 underline" {...props} />,
            hr: ({node, ...props}) => <hr className="border-gray-300 my-6" {...props} />
          }}
        >
          {source}
        </ReactMarkdown>
      ) : (
        <div className="text-gray-400 italic">暂无内容</div>
      )}
    </div>
  );
};

export default MarkdownEditor;