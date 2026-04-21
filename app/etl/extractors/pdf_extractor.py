"""
PDF文档提取器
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

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False


class PDFExtractor(BaseExtractor):
    """PDF文档提取器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.min_page_content = self.config.get("min_page_content", 100)
        self.merge_pages = self.config.get("merge_pages", True)
        self.chunk_size = self.config.get("chunk_size", 5000)

    def _get_supported_extensions(self) -> List[str]:
        return [".pdf"]

    def _extract_content(self, file_path: str) -> ExtractionResult:
        """提取PDF内容"""
        if not PDFPLUMBER_AVAILABLE and not PYPDF2_AVAILABLE:
            return ExtractionResult(
                success=False,
                records=[],
                source_file=file_path,
                error_message="PDF解析库未安装，请安装 pdfplumber 或 PyPDF2",
                extraction_time=0.0,
            )

        try:
            if PDFPLUMBER_AVAILABLE:
                return self._extract_with_pdfplumber(file_path)
            else:
                return self._extract_with_pypdf2(file_path)

        except Exception as e:
            return ExtractionResult(
                success=False,
                records=[],
                source_file=file_path,
                error_message=f"PDF提取失败: {str(e)}",
                extraction_time=0.0,
            )

    def _extract_with_pdfplumber(self, file_path: str) -> ExtractionResult:
        """使用pdfplumber提取"""
        records = []
        all_text = []

        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text:
                    text = self._clean_pdf_text(text)
                    if len(text) >= self.min_page_content:
                        all_text.append(text)

        if self.merge_pages:
            merged_text = "\n\n".join(all_text)
            if merged_text:
                record = self._create_record_from_pdf(merged_text, file_path)
                if record:
                    records.append(record)
        else:
            for i, text in enumerate(all_text):
                record = self._create_record_from_pdf(text, file_path, page_num=i+1)
                if record:
                    records.append(record)

        return ExtractionResult(
            success=True,
            records=records,
            source_file=file_path,
            metadata={
                "extractor": "PDFExtractor",
                "library": "pdfplumber",
                "pages_processed": len(all_text),
                "sections_count": len(records),
            },
        )

    def _extract_with_pypdf2(self, file_path: str) -> ExtractionResult:
        """使用PyPDF2提取"""
        records = []
        all_text = []

        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page_num, page in enumerate(reader.pages, 1):
                text = page.extract_text()
                if text:
                    text = self._clean_pdf_text(text)
                    if len(text) >= self.min_page_content:
                        all_text.append(text)

        if self.merge_pages:
            merged_text = "\n\n".join(all_text)
            if merged_text:
                record = self._create_record_from_pdf(merged_text, file_path)
                if record:
                    records.append(record)
        else:
            for i, text in enumerate(all_text):
                record = self._create_record_from_pdf(text, file_path, page_num=i+1)
                if record:
                    records.append(record)

        return ExtractionResult(
            success=True,
            records=records,
            source_file=file_path,
            metadata={
                "extractor": "PDFExtractor",
                "library": "PyPDF2",
                "pages_processed": len(all_text),
                "sections_count": len(records),
            },
        )

    def _clean_pdf_text(self, text: str) -> str:
        """清理PDF提取的文本"""
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text)
        text = text.strip()
        return text

    def _create_record_from_pdf(
        self,
        text: str,
        source_file: str,
        page_num: Optional[int] = None
    ) -> Optional[MysteryDataRecord]:
        """从PDF文本创建数据记录"""
        lines = text.split('\n')
        first_line = lines[0].strip()

        if len(first_line) < 100 and len(first_line) > 2:
            title = first_line
            content = '\n'.join(lines[1:]).strip()
        else:
            title = text[:50] + "..."
            content = text

        if not content or len(content) < 50:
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
                file_type=FileType.PDF,
                page_num=page_num,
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
