"""
纯文本提取器
"""
import re
from typing import Dict, Any, List, Optional
from pathlib import Path

from .base_extractor import BaseExtractor
from ..models import (
    MysteryDataRecord,
    ExtractionResult,
    FileType,
    DataType,
    SourceMetadata,
    ProcessingStatus,
)


class TextExtractor(BaseExtractor):
    """纯文本文件提取器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.encoding = self.config.get("encoding", "utf-8")
        self.split_by_pattern = self.config.get("split_by_pattern", None)
        self.chunk_size = self.config.get("chunk_size", 5000)

    def _get_supported_extensions(self) -> List[str]:
        return [".txt", ".text"]

    def _extract_content(self, file_path: str) -> ExtractionResult:
        """提取文本内容"""
        try:
            with open(file_path, "r", encoding=self.encoding, errors="ignore") as f:
                content = f.read()

            records = []

            if self.split_by_pattern:
                sections = re.split(self.split_by_pattern, content)
            else:
                sections = self._split_by_paragraph(content)

            for section in sections:
                section = section.strip()
                if len(section) >= 50:
                    record = self._create_record_from_text(section, file_path)
                    if record:
                        records.append(record)

            return ExtractionResult(
                success=True,
                records=records,
                source_file=file_path,
                metadata={
                    "extractor": "TextExtractor",
                    "encoding": self.encoding,
                    "sections_count": len(records),
                },
            )

        except Exception as e:
            return ExtractionResult(
                success=False,
                records=[],
                source_file=file_path,
                error_message=f"文本提取失败: {str(e)}",
                extraction_time=0.0,
            )

    def _split_by_paragraph(self, text: str) -> List[str]:
        """按段落分割文本"""
        paragraphs = re.split(r'\n\s*\n', text)

        result = []
        current = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            if len(current) + len(para) < self.chunk_size:
                current += ("\n\n" + para) if current else para
            else:
                if current:
                    result.append(current)
                current = para

        if current:
            result.append(current)

        return result

    def _create_record_from_text(
        self, text: str, source_file: str
    ) -> Optional[MysteryDataRecord]:
        """从文本创建数据记录"""
        lines = text.split('\n')
        first_line = lines[0].strip()

        if len(first_line) < 50 and len(first_line) > 2:
            title = first_line
            content = '\n'.join(lines[1:]).strip()
        else:
            title = text[:50] + "..."
            content = text

        if not content:
            return None

        data_type = self._infer_data_type(title, content)
        keywords = self._extract_keywords(title, content)
        summary = self._generate_summary(content)

        return MysteryDataRecord(
            title=title,
            content=content,
            summary=summary,
            data_type=data_type,
            keywords=keywords,
            metadata=SourceMetadata(
                source_file=source_file,
                file_type=FileType.TEXT,
            ),
            status=ProcessingStatus.EXTRACTED,
        )

    def _infer_data_type(self, title: str, content: str) -> DataType:
        """推断数据类型"""
        text = (title + " " + content).lower()

        type_keywords = {
            DataType.POISON: [
                "毒", "毒物", "中毒", "毒性", "砷", "氰化物",
                "农药", "毒素", "麻醉", "药物"
            ],
            DataType.FORENSIC: [
                "法医", "尸检", "死因", "死亡时间", "伤痕",
                "血迹", "指纹", "DNA", "鉴定"
            ],
            DataType.TRICK: [
                "诡计", "手法", "密室", "不在场证明", "圈套",
                "陷阱", "推理", "解答"
            ],
        }

        scores = {}
        for data_type, keywords in type_keywords.items():
            score = sum(1 for kw in keywords if kw in text)
            scores[data_type] = score

        max_type = DataType.TRICK
        max_score = 0
        for data_type, score in scores.items():
            if score > max_score:
                max_score = score
                max_type = data_type

        return max_type

    def _extract_keywords(self, title: str, content: str) -> List[str]:
        """提取关键词"""
        keywords = set()

        title_words = re.findall(r'[\u4e00-\u9fff]{2,}', title)
        keywords.update(title_words[:3])

        common_keywords = [
            "密室", "不在场证明", "毒物", "法医", "推理",
            "诡计", "尸体", "凶器", "动机"
        ]

        text = title + " " + content
        for kw in common_keywords:
            if kw in text:
                keywords.add(kw)

        return list(keywords)[:10]

    def _generate_summary(self, content: str, max_length: int = 200) -> str:
        """生成摘要"""
        content = re.sub(r'\s+', ' ', content).strip()

        if len(content) <= max_length:
            return content

        sentences = re.split(r'[。！？.!?]', content)
        summary = sentences[0]
        if len(summary) > max_length:
            summary = content[:max_length] + "..."

        return summary
