import React from 'react';
import ReactMarkdown from 'react-markdown';
import rehypeHighlight from 'rehype-highlight';
import { AlertTriangle, Users, BookOpen, Target, Map, Clock, FileText, Sparkles } from 'lucide-react';

const ScriptMarkdownRenderer = ({ source, className = '' }) => {
  // 获取图标组件
  const getIcon = (type) => {
    const icons = {
      'worldview': <BookOpen className="w-4 h-4" />,
      'character': <Users className="w-4 h-4" />,
      'trick': <Target className="w-4 h-4" />,
      'clue': <Map className="w-4 h-4" />,
      'script': <FileText className="w-4 h-4" />,
      'review': <AlertTriangle className="w-4 h-4" />,
      'info': <Sparkles className="w-4 h-4" />
    };
    return icons[type] || null;
  };

  // 处理特殊的剧本元素
  const preprocessContent = (content) => {
    if (!content) return '';

    // 将特殊标记转换为标准Markdown
    return content
      // 角色对话格式: 角色名: 对话内容
      .replace(/^(\S+[：:])\s*(.+)$/gm, (match, name, dialogue) => {
        if (name.includes('：') || name.includes(':')) {
          return `**${name}** ${dialogue}`;
        }
        return match;
      })
      // 场景描述格式: 【场景】描述内容
      .replace(/^【([^】]+)】(.+)$/gm, (match, scene, desc) => {
        return `### 📍 ${scene}\n${desc}`;
      })
      // 时间线格式: 🕐 时间点: 事件
      .replace(/^🕐\s*(.+?):\s*(.+)$/gm, (match, time, event) => {
        return `**${time}:** ${event}`;
      })
      // 线索格式: 🔍 线索描述
      .replace(/^🔍\s*(.+)$/gm, (match, clue) => {
        return `- 🔍 ${clue}`;
      })
      // 角色格式: 👤 角色名
      .replace(/^👤\s*(.+)$/gm, (match, character) => {
        return `### 👤 ${character}`;
      });
  };

  const processedContent = preprocessContent(source);

  return (
    <div className={`script-markdown ${className}`}>
      <ReactMarkdown
        rehypePlugins={[rehypeHighlight]}
        components={{
          // 标题样式
          h1: ({node, ...props}) => (
            <h1 className="text-3xl font-bold text-gray-100 mb-6 pb-3 border-b border-gray-700" {...props} />
          ),
          h2: ({node, children, ...props}) => {
            // 检查是否有特殊图标标记
            const text = children?.toString() || '';
            let icon = null;
            let className = "text-xl font-semibold text-gray-200 mb-4 flex items-center gap-2";

            if (text.includes('世界观')) icon = getIcon('worldview');
            else if (text.includes('角色')) icon = getIcon('character');
            else if (text.includes('诡计')) icon = getIcon('trick');
            else if (text.includes('线索')) icon = getIcon('clue');
            else if (text.includes('剧本')) icon = getIcon('script');
            else if (text.includes('审查')) icon = getIcon('review');

            return (
              <h2 className={className} {...props}>
                {icon}
                {children}
              </h2>
            );
          },
          h3: ({node, children, ...props}) => {
            const text = children?.toString() || '';
            let className = "text-lg font-medium text-gray-300 mb-3";

            // 特殊场景格式
            if (text.includes('📍') || text.includes('👤')) {
              className = "text-lg font-medium text-primary mb-3 flex items-center gap-2";
            }

            return <h3 className={className} {...props} />;
          },

          // 段落样式
          p: ({node, children, ...props}) => {
            // 检查是否是角色对话
            const text = children?.toString() || '';
            if (text.includes('：') || text.includes(':')) {
              return (
                <div className="flex items-start gap-3 mb-4 bg-base-200 p-3 rounded-lg border-l-4 border-secondary">
                  <div className="flex-1 text-gray-300" {...props}>{children}</div>
                </div>
              );
            }
            return <p className="text-gray-400 mb-4 leading-relaxed" {...props} />;
          },

          // 列表样式
          ul: ({node, children, ...props}) => (
            <ul className="space-y-2 mb-4" {...props} />
          ),
          ol: ({node, children, ...props}) => (
            <ol className="space-y-2 mb-4 list-decimal list-inside" {...props} />
          ),
          li: ({node, children, ...props}) => {
            const text = children?.toString() || '';
            let className = "text-gray-400 flex items-start gap-2";

            // 特殊标记处理
            if (text.includes('🔍')) {
              className += " bg-base-200 p-2 rounded border-l-2 border-warning";
            } else if (text.includes('🕐')) {
              className += " bg-base-200 p-2 rounded border-l-2 border-info";
            }

            return <li className={className} {...props} />;
          },

          // 引用样式
          blockquote: ({node, children, ...props}) => (
            <blockquote className="border-l-4 border-primary pl-4 py-3 my-4 bg-base-200 italic text-gray-300 rounded" {...props} />
          ),

          // 代码样式
          code: ({node, inline, className, children, ...props}) => {
            const match = /language-(\w+)/.exec(className || '');
            return !inline && match ? (
              <pre className="bg-base-300 rounded-lg p-4 overflow-x-auto my-4 border border-gray-600">
                <code className={className} {...props}>{children}</code>
              </pre>
            ) : (
              <code className="bg-base-300 px-2 py-1 rounded text-sm text-primary border border-gray-600" {...props}>
                {children}
              </code>
            );
          },

          // 表格样式
          table: ({node, ...props}) => (
            <div className="overflow-x-auto my-4">
              <table className="table table-zebra w-full bg-base-200 rounded-lg" {...props} />
            </div>
          ),
          th: ({node, ...props}) => (
            <th className="bg-base-300 font-semibold text-gray-200 border border-gray-600" {...props} />
          ),
          td: ({node, ...props}) => (
            <td className="text-gray-400 border border-gray-600" {...props} />
          ),

          // 分割线
          hr: ({node, ...props}) => (
            <hr className="border-gray-600 my-8" {...props} />
          ),

          // 链接
          a: ({node, ...props}) => (
            <a className="text-primary hover:text-primary-focus underline inline-flex items-center gap-1" {...props} />
          ),

          // 强调
          strong: ({node, ...props}) => (
            <strong className="font-semibold text-gray-200" {...props} />
          ),

          // 斜体
          em: ({node, ...props}) => (
            <em className="italic text-gray-300" {...props} />
          ),
        }}
      >
        {processedContent}
      </ReactMarkdown>

      <style jsx>{`
        .script-markdown {
          /* 剧本特有的样式 */
        }
        .script-markdown code {
          font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
        }
        .script-markdown pre {
          background: linear-gradient(135deg, #2A2A2A 0%, #1A1A1A 100%);
        }
      `}</style>
    </div>
  );
};

export default ScriptMarkdownRenderer;