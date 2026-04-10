"""
MdTo 客户端工具函数

提供文件读取、验证等辅助功能，
保持客户端类的简洁性。
"""

import os
import re
from typing import Optional

from .exceptions import FileNotFoundError, InvalidSlugError


# Slug 验证正则表达式（允许字母、数字、连字符、下划线）
SLUG_PATTERN = re.compile(r'^[a-zA-Z0-9_-]+$')


def validate_slug(slug: str) -> None:
    """
    验证 Slug 格式
    
    Args:
        slug: 要验证的 Slug
        
    Raises:
        InvalidSlugError: Slug 格式无效
    """
    if not slug:
        raise InvalidSlugError("Slug 不能为空")
    
    if len(slug) > 100:
        raise InvalidSlugError("Slug 长度不能超过 100 个字符")
    
    if not SLUG_PATTERN.match(slug):
        raise InvalidSlugError(
            "Slug 只能包含字母、数字、连字符(-)和下划线(_)"
        )


def read_file_content(file_path: str, encoding: str = "utf-8") -> str:
    """
    读取文件内容
    
    Args:
        file_path: 文件路径
        encoding: 文件编码
        
    Returns:
        str: 文件内容
        
    Raises:
        FileNotFoundError: 文件未找到
        UnicodeDecodeError: 编码错误
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)
    
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"路径不是文件: {file_path}")
    
    try:
        with open(file_path, 'r', encoding=encoding) as file:
            content = file.read()
        return content
    except UnicodeDecodeError as e:
        # 尝试使用错误处理模式
        try:
            with open(file_path, 'r', encoding=encoding, errors='ignore') as file:
                content = file.read()
            return content
        except Exception:
            raise FileNotFoundError(f"无法读取文件 {file_path}: {str(e)}")
    except Exception as e:
        raise FileNotFoundError(f"无法读取文件 {file_path}: {str(e)}")


def is_valid_markdown_file(file_path: str) -> bool:
    """
    检查文件是否为有效的 Markdown 文件
    
    Args:
        file_path: 文件路径
        
    Returns:
        bool: 是否为 Markdown 文件
    """
    if not file_path.lower().endswith(('.md', '.markdown')):
        return False
    
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        return False
    
    # 检查文件大小（不超过 10MB）
    file_size = os.path.getsize(file_path)
    if file_size > 10 * 1024 * 1024:  # 10MB
        return False
    
    return True


def sanitize_filename(filename: str) -> str:
    """
    清理文件名，移除可能的问题字符
    
    Args:
        filename: 原始文件名
        
    Returns:
        str: 清理后的文件名
    """
    # 移除路径分隔符和特殊字符
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # 移除首尾的点和空格
    sanitized = sanitized.strip('. ')
    
    return sanitized


def generate_slug_from_filename(filename: str) -> str:
    """
    从文件名生成 Slug
    
    Args:
        filename: 文件名（可以包含路径）
        
    Returns:
        str: 生成的 Slug
    """
    # 获取文件名（不含路径和扩展名）
    basename = os.path.basename(filename)
    name_without_ext = os.path.splitext(basename)[0]
    
    # 转换为小写，替换空格和特殊字符
    slug = name_without_ext.lower()
    slug = re.sub(r'[^a-zA-Z0-9_-]', '-', slug)
    slug = re.sub(r'-+', '-', slug)  # 合并多个连字符
    slug = slug.strip('-')  # 移除首尾的连字符
    
    # 如果为空，使用默认值
    if not slug:
        slug = "untitled"
    
    return slug


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 文件大小（字节）
        
    Returns:
        str: 格式化后的文件大小
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"