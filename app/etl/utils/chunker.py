"""
文本分块策略模块
支持语义分段、固定长度分块、递归分块等方法
"""
import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum


class ChunkStrategy(str, Enum):
    """分块策略枚举"""
    SEMANTIC = "semantic"
    FIXED_LENGTH = "fixed_length"
    RECURSIVE = "recursive"
    SENTENCE = "sentence"
    PARAGRAPH = "paragraph"


@dataclass
class TextChunk:
    """文本块"""
    content: str
    start_idx: int
    end_idx: int
    chunk_id: int
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def length(self) -> int:
        return len(self.content)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "start_idx": self.start_idx,
            "end_idx": self.end_idx,
            "chunk_id": self.chunk_id,
            "length": self.length,
            "metadata": self.metadata,
        }


class BaseChunker(ABC):
    """分块器基类"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
    
    @abstractmethod
    def chunk(self, text: str) -> List[TextChunk]:
        """分块方法"""
        pass
    
    def get_strategy_name(self) -> str:
        """获取策略名称"""
        return self.__class__.__name__.replace("Chunker", "").lower()


class FixedLengthChunker(BaseChunker):
    """固定长度分块器"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.chunk_size = self.config.get("chunk_size", 500)
        self.overlap = self.config.get("overlap", 50)
        self.min_chunk_size = self.config.get("min_chunk_size", 100)
    
    def chunk(self, text: str) -> List[TextChunk]:
        """固定长度分块"""
        if not text:
            return []
        
        chunks = []
        text_len = len(text)
        start = 0
        chunk_id = 0
        
        while start < text_len:
            end = min(start + self.chunk_size, text_len)
            
            if end - start < self.min_chunk_size and chunk_id > 0:
                break
            
            chunk_content = text[start:end]
            
            chunk = TextChunk(
                content=chunk_content,
                start_idx=start,
                end_idx=end,
                chunk_id=chunk_id,
                metadata={
                    "strategy": "fixed_length",
                    "chunk_size": self.chunk_size,
                    "overlap": self.overlap,
                }
            )
            chunks.append(chunk)
            
            chunk_id += 1
            start = end - self.overlap if end < text_len else text_len
        
        return chunks


class SemanticChunker(BaseChunker):
    """语义分段分块器 - 基于标题和段落结构"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.min_chunk_size = self.config.get("min_chunk_size", 100)
        self.max_chunk_size = self.config.get("max_chunk_size", 2000)
        self.merge_small_chunks = self.config.get("merge_small_chunks", True)
    
    def chunk(self, text: str) -> List[TextChunk]:
        """语义分段分块"""
        if not text:
            return []
        
        sections = self._split_by_semantic_boundaries(text)
        chunks = []
        chunk_id = 0
        current_pos = 0
        
        for section in sections:
            section_text = section["content"]
            section_start = text.find(section_text, current_pos)
            section_end = section_start + len(section_text)
            
            if len(section_text) < self.min_chunk_size and self.merge_small_chunks:
                if chunks:
                    last_chunk = chunks[-1]
                    last_chunk.content += "\n\n" + section_text
                    last_chunk.end_idx = section_end
                    continue
            
            chunk = TextChunk(
                content=section_text,
                start_idx=section_start,
                end_idx=section_end,
                chunk_id=chunk_id,
                metadata={
                    "strategy": "semantic",
                    "section_type": section.get("type", "unknown"),
                    "heading": section.get("heading"),
                }
            )
            chunks.append(chunk)
            chunk_id += 1
            current_pos = section_end
        
        return chunks
    
    def _split_by_semantic_boundaries(self, text: str) -> List[Dict[str, Any]]:
        """按语义边界分割"""
        sections = []
        lines = text.split('\n')
        
        current_section = {"content": "", "type": "text", "heading": None}
        
        heading_pattern = re.compile(r'^(#{1,6})\s+(.+)$')
        
        for line in lines:
            heading_match = heading_pattern.match(line)
            
            if heading_match:
                if current_section["content"].strip():
                    sections.append(current_section)
                
                level = len(heading_match.group(1))
                heading_text = heading_match.group(2)
                
                current_section = {
                    "content": line + "\n",
                    "type": f"heading_{level}",
                    "heading": heading_text,
                }
            else:
                current_section["content"] += line + "\n"
        
        if current_section["content"].strip():
            sections.append(current_section)
        
        return sections


class RecursiveChunker(BaseChunker):
    """递归分块器 - 多层次分割"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.chunk_size = self.config.get("chunk_size", 500)
        self.overlap = self.config.get("overlap", 50)
        self.min_chunk_size = self.config.get("min_chunk_size", 100)
        
        self.separators = self.config.get("separators", [
            "\n\n\n",
            "\n\n",
            "\n",
            "。",
            "！",
            "？",
            "；",
            "，",
            " ",
            "",
        ])
    
    def chunk(self, text: str) -> List[TextChunk]:
        """递归分块"""
        if not text:
            return []
        
        raw_chunks = self._recursive_split(text, self.separators)
        
        chunks = []
        chunk_id = 0
        current_pos = 0
        
        for content in raw_chunks:
            if len(content) < self.min_chunk_size:
                continue
            
            start_idx = text.find(content, current_pos)
            if start_idx == -1:
                start_idx = current_pos
            
            end_idx = start_idx + len(content)
            
            chunk = TextChunk(
                content=content,
                start_idx=start_idx,
                end_idx=end_idx,
                chunk_id=chunk_id,
                metadata={
                    "strategy": "recursive",
                    "chunk_size": self.chunk_size,
                }
            )
            chunks.append(chunk)
            chunk_id += 1
            current_pos = end_idx
        
        return self._add_overlap(chunks, text)
    
    def _recursive_split(self, text: str, separators: List[str]) -> List[str]:
        """递归分割"""
        if len(text) <= self.chunk_size:
            return [text] if text.strip() else []
        
        if not separators:
            return self._split_by_size(text)
        
        separator = separators[0]
        remaining_separators = separators[1:]
        
        if separator:
            splits = text.split(separator)
        else:
            splits = list(text)
        
        chunks = []
        current_chunk = ""
        
        for split in splits:
            if len(current_chunk) + len(split) + len(separator) <= self.chunk_size:
                current_chunk += split + separator if separator else split
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                
                if len(split) > self.chunk_size:
                    sub_chunks = self._recursive_split(split, remaining_separators)
                    chunks.extend(sub_chunks)
                    current_chunk = ""
                else:
                    current_chunk = split + separator if separator else split
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _split_by_size(self, text: str) -> List[str]:
        """按大小分割"""
        chunks = []
        for i in range(0, len(text), self.chunk_size):
            chunks.append(text[i:i + self.chunk_size])
        return chunks
    
    def _add_overlap(self, chunks: List[TextChunk], original_text: str) -> List[TextChunk]:
        """添加重叠"""
        if not chunks or self.overlap <= 0:
            return chunks
        
        result = []
        for i, chunk in enumerate(chunks):
            if i > 0:
                overlap_start = max(0, chunk.start_idx - self.overlap)
                overlap_text = original_text[overlap_start:chunk.start_idx]
                chunk.content = overlap_text + chunk.content
                chunk.start_idx = overlap_start
            
            result.append(chunk)
        
        return result


class SentenceChunker(BaseChunker):
    """句子级分块器"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.max_sentences = self.config.get("max_sentences", 5)
        self.min_chunk_size = self.config.get("min_chunk_size", 50)
    
    def chunk(self, text: str) -> List[TextChunk]:
        """句子级分块"""
        if not text:
            return []
        
        sentences = self._split_sentences(text)
        
        chunks = []
        chunk_id = 0
        current_sentences = []
        current_start = 0
        current_pos = 0
        
        for sentence in sentences:
            sentence_start = text.find(sentence, current_pos)
            sentence_end = sentence_start + len(sentence)
            
            current_sentences.append(sentence)
            
            if len(current_sentences) >= self.max_sentences:
                chunk_content = "".join(current_sentences)
                
                if len(chunk_content) >= self.min_chunk_size:
                    chunk = TextChunk(
                        content=chunk_content,
                        start_idx=current_start,
                        end_idx=sentence_end,
                        chunk_id=chunk_id,
                        metadata={
                            "strategy": "sentence",
                            "sentence_count": len(current_sentences),
                        }
                    )
                    chunks.append(chunk)
                    chunk_id += 1
                    current_start = sentence_end
                    current_sentences = []
            
            current_pos = sentence_end
        
        if current_sentences:
            chunk_content = "".join(current_sentences)
            if len(chunk_content) >= self.min_chunk_size:
                chunk = TextChunk(
                    content=chunk_content,
                    start_idx=current_start,
                    end_idx=current_pos,
                    chunk_id=chunk_id,
                    metadata={
                        "strategy": "sentence",
                        "sentence_count": len(current_sentences),
                    }
                )
                chunks.append(chunk)
        
        return chunks
    
    def _split_sentences(self, text: str) -> List[str]:
        """分割句子"""
        pattern = r'(?<=[。！？.!?])\s*'
        sentences = re.split(pattern, text)
        return [s.strip() for s in sentences if s.strip()]


class ParagraphChunker(BaseChunker):
    """段落级分块器"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.max_paragraphs = self.config.get("max_paragraphs", 3)
        self.min_chunk_size = self.config.get("min_chunk_size", 100)
    
    def chunk(self, text: str) -> List[TextChunk]:
        """段落级分块"""
        if not text:
            return []
        
        paragraphs = self._split_paragraphs(text)
        
        chunks = []
        chunk_id = 0
        current_paragraphs = []
        current_start = 0
        current_pos = 0
        
        for para in paragraphs:
            para_start = text.find(para, current_pos)
            para_end = para_start + len(para)
            
            current_paragraphs.append(para)
            
            if len(current_paragraphs) >= self.max_paragraphs:
                chunk_content = "\n\n".join(current_paragraphs)
                
                if len(chunk_content) >= self.min_chunk_size:
                    chunk = TextChunk(
                        content=chunk_content,
                        start_idx=current_start,
                        end_idx=para_end,
                        chunk_id=chunk_id,
                        metadata={
                            "strategy": "paragraph",
                            "paragraph_count": len(current_paragraphs),
                        }
                    )
                    chunks.append(chunk)
                    chunk_id += 1
                    current_start = para_end
                    current_paragraphs = []
            
            current_pos = para_end
        
        if current_paragraphs:
            chunk_content = "\n\n".join(current_paragraphs)
            if len(chunk_content) >= self.min_chunk_size:
                chunk = TextChunk(
                    content=chunk_content,
                    start_idx=current_start,
                    end_idx=current_pos,
                    chunk_id=chunk_id,
                    metadata={
                        "strategy": "paragraph",
                        "paragraph_count": len(current_paragraphs),
                    }
                )
                chunks.append(chunk)
        
        return chunks
    
    def _split_paragraphs(self, text: str) -> List[str]:
        """分割段落"""
        paragraphs = re.split(r'\n\s*\n', text)
        return [p.strip() for p in paragraphs if p.strip()]


class ChunkerFactory:
    """分块器工厂"""
    
    _chunkers = {
        ChunkStrategy.FIXED_LENGTH: FixedLengthChunker,
        ChunkStrategy.SEMANTIC: SemanticChunker,
        ChunkStrategy.RECURSIVE: RecursiveChunker,
        ChunkStrategy.SENTENCE: SentenceChunker,
        ChunkStrategy.PARAGRAPH: ParagraphChunker,
    }
    
    @classmethod
    def create(cls, strategy: ChunkStrategy, config: Optional[Dict[str, Any]] = None) -> BaseChunker:
        """创建分块器"""
        chunker_class = cls._chunkers.get(strategy)
        if not chunker_class:
            raise ValueError(f"Unknown chunking strategy: {strategy}")
        return chunker_class(config)
    
    @classmethod
    def get_available_strategies(cls) -> List[str]:
        """获取可用策略"""
        return [s.value for s in ChunkStrategy]


def compare_strategies(text: str, config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """比较不同分块策略"""
    config = config or {}
    results = {}
    
    for strategy in ChunkStrategy:
        chunker = ChunkerFactory.create(strategy, config)
        chunks = chunker.chunk(text)
        
        chunk_sizes = [c.length for c in chunks]
        
        results[strategy.value] = {
            "chunk_count": len(chunks),
            "avg_chunk_size": sum(chunk_sizes) / len(chunk_sizes) if chunk_sizes else 0,
            "min_chunk_size": min(chunk_sizes) if chunk_sizes else 0,
            "max_chunk_size": max(chunk_sizes) if chunk_sizes else 0,
            "chunks": [c.to_dict() for c in chunks[:5]],
        }
    
    return results


def get_recommended_strategy(text: str, data_type: str = "trick") -> Tuple[ChunkStrategy, Dict[str, Any]]:
    """获取推荐策略
    
    基于本系统数据特点分析：
    - 数据平均长度 76-86 字
    - 最大长度 243 字
    - 数据已为碎片化段落，无需分块
    
    推荐策略：
    - 短文本 (< 300字): 不分块，保持原样
    - 中等文本 (300-1000字): 语义分块
    - 长文本 (> 1000字): 递归分块
    """
    text_len = len(text)
    
    if text_len < 300:
        return ChunkStrategy.SEMANTIC, {"min_chunk_size": 50, "max_chunk_size": 2000}
    
    if data_type == "trick":
        if text_len < 1000:
            return ChunkStrategy.SEMANTIC, {"min_chunk_size": 200, "max_chunk_size": 800}
        else:
            return ChunkStrategy.RECURSIVE, {"chunk_size": 400, "overlap": 50}
    
    elif data_type == "poison":
        if text_len < 1000:
            return ChunkStrategy.SEMANTIC, {"min_chunk_size": 150, "max_chunk_size": 800}
        else:
            return ChunkStrategy.RECURSIVE, {"chunk_size": 500, "overlap": 80}
    
    elif data_type == "forensic":
        if text_len < 1000:
            return ChunkStrategy.PARAGRAPH, {"max_paragraphs": 3, "min_chunk_size": 100}
        else:
            return ChunkStrategy.RECURSIVE, {"chunk_size": 500, "overlap": 100}
    
    return ChunkStrategy.RECURSIVE, {"chunk_size": 500, "overlap": 50}
