"""
文件处理工具模块
"""
import shutil
from pathlib import Path
from typing import List, Optional, Iterator
import hashlib


def ensure_dir(path: str) -> Path:
    """确保目录存在"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def get_files(
    directory: str,
    extensions: Optional[List[str]] = None,
    recursive: bool = True,
) -> List[Path]:
    """获取目录下的文件"""
    dir_path = Path(directory)

    if not dir_path.exists():
        return []

    if extensions:
        files = []
        for ext in extensions:
            pattern = f"**/*{ext}" if recursive else f"*{ext}"
            files.extend(dir_path.glob(pattern))
        return files
    else:
        if recursive:
            return list(dir_path.rglob("*"))
        else:
            return list(dir_path.glob("*"))


def calculate_checksum(file_path: str, algorithm: str = "md5") -> str:
    """计算文件校验和"""
    hash_func = getattr(hashlib, algorithm)()

    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_func.update(chunk)

    return hash_func.hexdigest()


def get_file_size(file_path: str) -> int:
    """获取文件大小"""
    return Path(file_path).stat().st_size


def format_file_size(size: int) -> str:
    """格式化文件大小"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} TB"


def move_file(source: str, destination: str) -> None:
    """移动文件"""
    dest_path = Path(destination)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(source, destination)


def copy_file(source: str, destination: str) -> None:
    """复制文件"""
    dest_path = Path(destination)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def delete_file(file_path: str) -> None:
    """删除文件"""
    Path(file_path).unlink(missing_ok=True)


def read_file_chunked(
    file_path: str, chunk_size: int = 4096
) -> Iterator[bytes]:
    """分块读取文件"""
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            yield chunk


def is_binary_file(file_path: str) -> bool:
    """判断是否为二进制文件"""
    with open(file_path, "rb") as f:
        chunk = f.read(1024)
        return b"\x00" in chunk


def get_file_extension(file_path: str) -> str:
    """获取文件扩展名"""
    return Path(file_path).suffix.lower()


def get_filename_without_ext(file_path: str) -> str:
    """获取不带扩展名的文件名"""
    return Path(file_path).stem
