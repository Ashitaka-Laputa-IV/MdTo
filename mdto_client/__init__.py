"""
MdTo - mdto.page API 客户端

一个简洁易用的 Python 客户端，用于与 mdto.page API 交互，
支持从文件和字符串创建、管理 Markdown 页面。
"""

from .exceptions import (
    MdToError,
    AuthenticationError,
    PageNotFoundError,
    SlugConflictError,
    InvalidSlugError,
    FileNotFoundError,
    APIError
)

from .client import MdTo

__version__ = "0.1.0"
__all__ = [
    "MdTo",
    "MdToError", 
    "AuthenticationError",
    "PageNotFoundError",
    "SlugConflictError",
    "InvalidSlugError",
    "FileNotFoundError",
    "APIError"
]