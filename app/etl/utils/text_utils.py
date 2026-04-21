"""
文本处理工具模块
"""
import re
from typing import List, Optional, Set
from collections import Counter


def clean_whitespace(text: str) -> str:
    """清理空白字符"""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def remove_special_chars(text: str, keep_chars: Optional[str] = None) -> str:
    """移除特殊字符"""
    if keep_chars is None:
        keep_chars = r"\u4e00-\u9fff\w\s,，.。!！?？:：;；"

    pattern = f"[^{re.escape(keep_chars)}]"
    return re.sub(pattern, "", text)


def extract_chinese_words(text: str, min_length: int = 2) -> List[str]:
    """提取中文词语"""
    pattern = f"[\\u4e00-\\u9fff]{{{min_length},}}"
    return re.findall(pattern, text)


def extract_keywords(
    text: str, top_n: int = 10, min_length: int = 2
) -> List[str]:
    """提取关键词"""
    words = extract_chinese_words(text, min_length)

    if not words:
        return []

    word_counts = Counter(words)

    stopwords = get_stopwords()
    filtered = {
        word: count
        for word, count in word_counts.items()
        if word not in stopwords
    }

    top_words = sorted(filtered.items(), key=lambda x: x[1], reverse=True)
    return [word for word, _ in top_words[:top_n]]


def get_stopwords() -> Set[str]:
    """获取停用词集合"""
    return {
        "的", "了", "是", "在", "我", "有", "和", "就", "不", "人",
        "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去",
        "你", "会", "着", "没有", "看", "好", "自己", "这", "那", "里",
        "为", "与",
    }


def split_sentences(text: str) -> List[str]:
    """分割句子"""
    sentences = re.split(r"[。！？.!?]", text)
    return [s.strip() for s in sentences if s.strip()]


def truncate_text(
    text: str, max_length: int = 200, suffix: str = "..."
) -> str:
    """截断文本"""
    if len(text) <= max_length:
        return text

    sentences = split_sentences(text)
    result = ""

    for sentence in sentences:
        if len(result) + len(sentence) <= max_length:
            result += sentence + "。"
        else:
            break

    if not result or len(result) > max_length:
        result = text[:max_length]

    return result + suffix


def normalize_quotes(text: str) -> str:
    """标准化引号"""
    text = text.replace(""", '"').replace(""", '"')
    text = text.replace("'", "'").replace("'", "'")
    return text


def count_words(text: str) -> int:
    """统计字数"""
    chinese = len(re.findall(r"[\u4e00-\u9fff]", text))
    english = len(re.findall(r"[a-zA-Z]+", text))

    return chinese + english


def detect_language(text: str) -> str:
    """检测文本语言"""
    chinese = len(re.findall(r"[\u4e00-\u9fff]", text))
    total = len(text)

    if chinese / total > 0.3:
        return "zh"
    elif chinese == 0:
        return "en"
    else:
        return "mixed"


def remove_html_tags(text: str) -> str:
    """移除HTML标签"""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    return text


def extract_urls(text: str) -> List[str]:
    """提取URL"""
    pattern = r"https?://[^\s]+|www\.[^\s]+"
    return re.findall(pattern, text)


def calculate_similarity(text1: str, text2: str) -> float:
    """计算文本相似度（简单版）"""
    if not text1 or not text2:
        return 0.0

    words1 = set(extract_chinese_words(text1))
    words2 = set(extract_chinese_words(text2))

    if not words1 or not words2:
        return 0.0

    intersection = words1 & words2
    union = words1 | words2

    return len(intersection) / len(union)
