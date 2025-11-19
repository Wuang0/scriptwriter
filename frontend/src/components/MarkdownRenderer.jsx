import React from 'react';
import ReactMarkdown from 'react-markdown';

const MarkdownRenderer = ({
  source,
  className = '',
  isScript = false
}) => {
  const baseClass = `prose max-w-none ${isScript ? 'text-base-content' : 'text-base-content'} ${className}`;

  const components = {
    h1: ({ children, ...props }) => (
      <h1 className={`text-2xl font-bold mb-4 ${isScript ? 'text-base-content border-b border-base-300 pb-3' : 'text-base-content'}`} {...props}>
        {children}
      </h1>
    ),

    h2: ({ children, ...props }) => (
      <h2 className={`text-xl font-semibold mb-3 ${isScript ? 'text-base-content/95' : 'text-base-content'}`} {...props}>
        {children}
      </h2>
    ),

    h3: ({ children, ...props }) => (
      <h3 className={`text-lg font-medium mb-2 ${isScript ? 'text-base-content/90' : 'text-base-content'}`} {...props}>
        {children}
      </h3>
    ),

    p: ({ children, ...props }) => (
      <p className={`mb-4 leading-relaxed ${isScript ? 'text-base-content/80' : 'text-base-content'}`} {...props}>
        {children}
      </p>
    ),

    ul: ({ children, ...props }) => (
      <ul className={`list-disc list-inside mb-4 space-y-1 ${isScript ? 'text-base-content/80' : 'text-base-content'}`} {...props}>
        {children}
      </ul>
    ),

    ol: ({ children, ...props }) => (
      <ol className={`list-decimal list-inside mb-4 space-y-1 ${isScript ? 'text-base-content/80' : 'text-base-content'}`} {...props}>
        {children}
      </ol>
    ),

    li: ({ children, ...props }) => (
      <li className={isScript ? 'text-base-content/80' : 'text-base-content'} {...props}>
        {children}
      </li>
    ),

    blockquote: ({ children, ...props }) => (
      <blockquote className={`border-l-4 border-primary pl-4 py-2 my-4 bg-base-200 italic ${isScript ? 'text-base-content/90' : 'text-base-content/80'}`} {...props}>
        {children}
      </blockquote>
    ),

    code: ({ inline, children, ...props }) => {
      if (inline) {
        return (
          <code className={`bg-base-300 px-2 py-1 rounded text-sm ${isScript ? 'text-primary' : 'text-base-content'}`} {...props}>
            {children}
          </code>
        );
      }
      return (
        <pre className="bg-base-300 rounded-lg p-4 overflow-x-auto my-4" {...props}>
          <code>{children}</code>
        </pre>
      );
    },

    strong: ({ children, ...props }) => (
      <strong className={`font-semibold ${isScript ? 'text-base-content' : 'text-base-content'}`} {...props}>
        {children}
      </strong>
    ),

    em: ({ children, ...props }) => (
      <em className={`italic ${isScript ? 'text-base-content/85' : 'text-base-content/80'}`} {...props}>
        {children}
      </em>
    ),

    hr: ({ ...props }) => (
      <hr className={`border-base-300 my-6 ${isScript ? 'border-gray-600' : ''}`} {...props} />
    ),

    a: ({ children, ...props }) => (
      <a className="text-primary hover:text-primary-focus underline" {...props}>
        {children}
      </a>
    ),
  };

  return (
    <div className={baseClass}>
      {source ? (
        <ReactMarkdown components={components}>
          {source}
        </ReactMarkdown>
      ) : (
        <div className="text-base-content/60 italic">暂无内容</div>
      )}
    </div>
  );
};

export default MarkdownRenderer;