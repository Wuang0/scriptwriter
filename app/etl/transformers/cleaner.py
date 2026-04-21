"""
数据清洗器
"""
import re
import html
from typing import List, Dict, Any, Optional

from .base_transformer import BaseTransformer
from ..models import (
    MysteryDataRecord,
    TransformationResult,
    ProcessingStatus,
)


class DataCleaner(BaseTransformer):
    """数据清洗器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.remove_html = self.config.get("remove_html", True)
        self.remove_special_chars = self.config.get("remove_special_chars", False)
        self.normalize_whitespace = self.config.get("normalize_whitespace", True)
        self.remove_urls = self.config.get("remove_urls", True)
        self.remove_emails = self.config.get("remove_emails", True)

        self.noise_patterns = self.config.get("noise_patterns", [
            r'第\s*\d+\s*页',
            r'Page\s*\d+',
            r'www\.\w+',
            r'http\S+',
        ])

    def _transform(
        self, records: List[MysteryDataRecord]
    ) -> TransformationResult:
        """清洗数据"""
        cleaned_records = []

        for record in records:
            cleaned_record = self._clean_record(record)
            cleaned_records.append(cleaned_record)

        self.update_status(cleaned_records, ProcessingStatus.CLEANED)

        return TransformationResult(
            success=True,
            input_records=len(records),
            output_records=len(cleaned_records),
            output_record_list=cleaned_records,
            transformations=["cleaning"],
            quality_report={
                "cleaned_count": len(cleaned_records),
                "cleaning_rules": self._get_active_rules(),
            },
        )

    def _clean_record(self, record: MysteryDataRecord) -> MysteryDataRecord:
        """清洗单条记录"""
        record.title = self._clean_text(record.title)
        record.content = self._clean_text(record.content)

        record.keywords = [self._clean_text(kw) for kw in record.keywords]
        record.keywords = [kw for kw in record.keywords if kw]

        if record.summary:
            record.summary = self._clean_text(record.summary)

        return record

    def _clean_text(self, text: str) -> str:
        """清洗文本"""
        if not text:
            return text

        if self.remove_html:
            text = self._remove_html(text)

        text = html.unescape(text)

        if self.remove_urls:
            text = self._remove_urls(text)

        if self.remove_emails:
            text = self._remove_emails(text)

        if self.remove_special_chars:
            text = self._remove_special_chars(text)

        for pattern in self.noise_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)

        if self.normalize_whitespace:
            text = self._normalize_whitespace(text)

        return text.strip()

    def _remove_html(self, text: str) -> str:
        """移除HTML标签"""
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)
        return text

    def _remove_urls(self, text: str) -> str:
        """移除URL"""
        text = re.sub(r'https?://\S+', '', text)
        text = re.sub(r'www\.\S+', '', text)
        return text

    def _remove_emails(self, text: str) -> str:
        """移除邮箱地址"""
        text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', text)
        return text

    def _remove_special_chars(self, text: str) -> str:
        """移除特殊字符"""
        keep_chars = r'\u4e00-\u9fff\w\s,，.。!！?？:：;；""''()（）【】<>《》'
        pattern = f'[^{keep_chars}]'
        text = re.sub(pattern, '', text)
        return text

    def _normalize_whitespace(self, text: str) -> str:
        """标准化空白字符"""
        text = re.sub(r'\s+', ' ', text)
        text = '\n'.join(line.strip() for line in text.split('\n'))
        return text

    def _get_active_rules(self) -> List[str]:
        """获取激活的清洗规则"""
        rules = []
        if self.remove_html:
            rules.append("remove_html")
        if self.remove_special_chars:
            rules.append("remove_special_chars")
        if self.normalize_whitespace:
            rules.append("normalize_whitespace")
        if self.remove_urls:
            rules.append("remove_urls")
        if self.remove_emails:
            rules.append("remove_emails")
        if self.noise_patterns:
            rules.append("noise_patterns")
        return rules
