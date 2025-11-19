import React from 'react';
import MarkdownRenderer from './MarkdownRenderer';

const ScriptMarkdownRenderer = ({ source, className = '' }) => {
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
      <MarkdownRenderer
        source={processedContent}
        isScript={true}
      />
    </div>
  );
};

export default ScriptMarkdownRenderer;