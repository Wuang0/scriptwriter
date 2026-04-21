"""
向量数据库模块
支持 ChromaDB 进行向量存储和语义检索
"""

CHROMADB_AVAILABLE = False
try:
    from .chroma_store import ChromaVectorStore
    from .semantic_search import SemanticSearcher, SearchResult
    from .hybrid_search import HybridSearcher, HybridResult, BM25, RetrievalEvaluator
    CHROMADB_AVAILABLE = True
except ImportError:
    ChromaVectorStore = None
    SemanticSearcher = None
    SearchResult = None
    HybridSearcher = None
    HybridResult = None
    BM25 = None
    RetrievalEvaluator = None

__all__ = [
    "ChromaVectorStore",
    "SemanticSearcher",
    "SearchResult",
    "HybridSearcher",
    "HybridResult",
    "BM25",
    "RetrievalEvaluator",
    "CHROMADB_AVAILABLE",
]


def check_chromadb():
    """检查ChromaDB是否可用"""
    if not CHROMADB_AVAILABLE:
        raise ImportError(
            "ChromaDB未安装。请运行以下命令安装:\n"
            "  conda activate scriptwriter\n"
            "  pip install chromadb\n"
            "或:\n"
            "  python -m pip install chromadb"
        )
    return True
