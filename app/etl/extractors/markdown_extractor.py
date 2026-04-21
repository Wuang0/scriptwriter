"""
Markdown文档提取器
"""
import re
from typing import Dict, Any, List, Optional
from pathlib import Path

try:
    import frontmatter
    FRONTMATTER_AVAILABLE = True
except ImportError:
    FRONTMATTER_AVAILABLE = False

from .base_extractor import BaseExtractor
from ..models import (
    MysteryDataRecord,
    ExtractionResult,
    FileType,
    DataType,
    SourceMetadata,
    ProcessingStatus,
)


class MarkdownExtractor(BaseExtractor):
    """Markdown文档提取器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.parse_frontmatter = self.config.get("parse_frontmatter", True)
        self.split_by_heading = self.config.get("split_by_heading", True)
        self.min_content_length = self.config.get("min_content_length", 30)

    def _get_supported_extensions(self) -> List[str]:
        return [".md", ".markdown"]

    def _extract_content(self, file_path: str) -> ExtractionResult:
        """提取Markdown内容"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            metadata = {}
            md_content = content

            if FRONTMATTER_AVAILABLE and self.parse_frontmatter:
                post = frontmatter.loads(content)
                metadata = post.metadata
                md_content = post.content

            records = []

            if self.split_by_heading and self._has_multiple_headings(md_content):
                sections = self._split_by_headings(md_content)
                for section in sections:
                    record = self._create_record_from_section(
                        section, file_path, metadata
                    )
                    if record:
                        records.append(record)
            else:
                record = self._create_single_record(
                    md_content, file_path, metadata
                )
                if record:
                    records.append(record)

            return ExtractionResult(
                success=True,
                records=records,
                source_file=file_path,
                metadata={
                    "frontmatter_keys": list(metadata.keys()) if metadata else [],
                    "extractor": "MarkdownExtractor",
                    "sections_count": len(records),
                },
            )

        except Exception as e:
            return ExtractionResult(
                success=False,
                records=[],
                source_file=file_path,
                error_message=f"Markdown提取失败: {str(e)}",
                extraction_time=0.0,
            )

    def _has_multiple_headings(self, content: str) -> bool:
        """检查是否有多个标题"""
        headings = re.findall(r'^#{1,6}\s+.+$', content, re.MULTILINE)
        return len(headings) > 1

    def _split_by_headings(self, text: str) -> List[str]:
        """按标题分割文本"""
        pattern = r'^(#{1,6}\s+.+)$'
        lines = text.split('\n')

        sections = []
        current_section = []

        for line in lines:
            if re.match(pattern, line):
                if current_section:
                    sections.append('\n'.join(current_section))
                    current_section = []
                current_section.append(line)
            else:
                current_section.append(line)

        if current_section:
            sections.append('\n'.join(current_section))

        return sections

    def _create_record_from_section(
        self,
        section: str,
        source_file: str,
        frontmatter_metadata: Dict[str, Any],
    ) -> Optional[MysteryDataRecord]:
        """从章节创建数据记录"""
        lines = section.strip().split('\n')
        if not lines:
            return None

        title_line = lines[0]
        title = self._clean_heading(title_line)

        content = '\n'.join(lines[1:]).strip()
        if not content or len(content) < self.min_content_length:
            return None

        return self._build_record(
            title, content, source_file, frontmatter_metadata
        )

    def _create_single_record(
        self,
        content: str,
        source_file: str,
        frontmatter_metadata: Dict[str, Any],
    ) -> Optional[MysteryDataRecord]:
        """创建单个记录"""
        title = frontmatter_metadata.get("title", "")
        if not title:
            match = re.search(r'^#{1,6}\s+(.+)$', content, re.MULTILINE)
            title = match.group(1) if match else Path(source_file).stem

        return self._build_record(
            title, content, source_file, frontmatter_metadata
        )

    def _build_record(
        self,
        title: str,
        content: str,
        source_file: str,
        frontmatter_metadata: Dict[str, Any],
    ) -> MysteryDataRecord:
        """构建数据记录"""
        data_type_str = frontmatter_metadata.get("type", None)
        if data_type_str:
            try:
                data_type = DataType(data_type_str)
            except ValueError:
                data_type = self._infer_data_type_from_path(source_file, title, content)
        else:
            data_type = self._infer_data_type_from_path(source_file, title, content)

        keywords = frontmatter_metadata.get("keywords", [])
        if not isinstance(keywords, list):
            keywords = [keywords]
        if not keywords:
            keywords = self._extract_keywords(title, content)

        tags = frontmatter_metadata.get("tags", [])
        if not isinstance(tags, list):
            tags = [tags]

        summary = frontmatter_metadata.get("summary") or self._generate_summary(content)

        return MysteryDataRecord(
            title=title,
            content=content,
            summary=summary,
            data_type=data_type,
            keywords=keywords,
            tags=tags,
            metadata=SourceMetadata(
                source_file=source_file,
                file_type=FileType.MARKDOWN,
            ),
            extra_fields=frontmatter_metadata,
            status=ProcessingStatus.EXTRACTED,
        )

    def _infer_data_type_from_path(self, source_file: str, title: str, content: str) -> DataType:
        """从文件路径推断数据类型"""
        path = Path(source_file)
        path_str = str(path).lower()
        
        dir_type_map = {
            "毒物百科": DataType.POISON,
            "法医鉴定": DataType.FORENSIC,
            "经典诡计": DataType.TRICK,
        }
        
        for dir_name, data_type in dir_type_map.items():
            if dir_name in path_str:
                return data_type
        
        return self._infer_data_type(title, content)

    def _clean_heading(self, heading: str) -> str:
        """清理标题"""
        heading = re.sub(r'^#+\s*', '', heading)
        heading = re.sub(r'\s*\{#[a-z0-9-]+\}\s*$', '', heading)
        return heading.strip()

    def _infer_data_type(self, title: str, content: str) -> DataType:
        """推断数据类型"""
        text = (title + " " + content).lower()

        type_keywords = {
            DataType.POISON: [
                "毒", "毒物", "中毒", "毒性", "砷", "氰化物",
                "农药", "毒素", "麻醉", "药物", "症状"
            ],
            DataType.FORENSIC: [
                "法医", "尸检", "死因", "死亡时间", "伤痕",
                "血迹", "指纹", "DNA", "鉴定", "痕迹"
            ],
            DataType.TRICK: [
                "诡计", "手法", "密室", "不在场证明", "圈套",
                "陷阱", "伪装", "欺骗", "推理"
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
            "诡计", "尸体", "凶器", "动机", "嫌疑人"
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
