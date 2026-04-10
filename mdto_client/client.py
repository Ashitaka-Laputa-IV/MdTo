"""
MdTo 客户端主类

提供与 mdto.page API 交互的核心功能，
包括页面创建、获取、更新、删除等操作。
"""

import os
import requests
from typing import Optional, Dict, Any, List

from .exceptions import (
    MdToError,
    AuthenticationError,
    PageNotFoundError,
    SlugConflictError,
    InvalidSlugError,
    FileNotFoundError,
    APIError,
    create_exception_from_response
)


class MdTo:
    """mdto.page API 客户端"""
    
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        初始化 MdTo 客户端
        
        Args:
            api_key: mdto.page API 密钥，如果为 None 则从环境变量读取
            base_url: API 基础 URL，默认为官方地址
        """
        self.api_key = api_key or os.getenv('MDTO_API_KEY')
        self.base_url = base_url or "https://mdto.page/api/v1/pages"
        
        if not self.api_key:
            raise AuthenticationError(
                "未提供 API 密钥。请设置 MDTO_API_KEY 环境变量或在构造函数中传入。"
            )
        
        # 配置请求会话
        self.session = requests.Session()
        self.session.headers.update({
            'x-api-key': self.api_key,
            'Content-Type': 'application/json',
            'User-Agent': f'mdto-python-client/0.1.0'
        })
    
    def _make_request(self, method: str, endpoint: str = "", data: Optional[Dict] = None) -> Dict[str, Any]:
        """
        统一的 API 请求方法
        
        Args:
            method: HTTP 方法（GET, POST, PUT, DELETE）
            endpoint: API 端点路径
            data: 请求数据
            
        Returns:
            Dict: API 响应数据
            
        Raises:
            MdToError: 各种 API 错误
        """
        # 构建完整的 URL
        if endpoint:
            url = f"{self.base_url}/{endpoint}".rstrip('/')
        else:
            url = self.base_url
        
        try:
            # 使用 data 参数而不是 json 参数，与原始 API 保持一致
            import json as json_module
            request_data = json_module.dumps(data) if data else None
            
            response = self.session.request(
                method=method.upper(),
                url=url,
                data=request_data,
                timeout=30
            )
            
            # 检查响应状态
            if response.status_code >= 400:
                raise create_exception_from_response(response)
            
            # 处理成功响应
            if response.status_code == 204:  # No Content
                return {}
                
            return response.json()
            
        except requests.exceptions.RequestException as e:
            raise APIError(f"网络请求失败: {str(e)}")
        except MdToError:
            raise  # 重新抛出已知的 MdTo 异常
        except Exception as e:
            raise APIError(f"未知错误: {str(e)}")
    
    def list_pages(self) -> List[Dict[str, Any]]:
        """
        列出所有页面
        
        Returns:
            List[Dict]: 页面列表
            
        Raises:
            AuthenticationError: 认证失败
            APIError: API 请求失败
        """
        return self._make_request('GET')
    
    # 注意：mdto.page API 没有获取单个页面的端点
    # 只能通过列出所有页面来获取页面信息
    # def get_page(self, page_id: str) -> Dict[str, Any]:
    #     """
    #     获取页面详情
    #     
    #     Args:
    #         page_id: 页面 ID
    #         
    #     Returns:
    #         Dict: 页面详情
    #         
    #     Raises:
    #         PageNotFoundError: 页面未找到
    #         AuthenticationError: 认证失败
    #         APIError: API 请求失败
    #     """
    #     return self._make_request('GET', page_id)
    
    def delete_page(self, page_id: str) -> bool:
        """
        删除页面
        
        Args:
            page_id: 页面 ID
            
        Returns:
            bool: 删除成功返回 True
            
        Raises:
            PageNotFoundError: 页面未找到
            AuthenticationError: 认证失败
            APIError: API 请求失败
        """
        self._make_request('DELETE', page_id)
        return True
    
    def create_page_from_string(self, markdown: str, slug: str, 
                               theme: str = "default", 
                               expires_at_ms: Optional[int] = None) -> Dict[str, Any]:
        """
        从字符串创建页面
        
        Args:
            markdown: Markdown 内容
            slug: 页面唯一标识
            theme: 页面主题，默认为 "default"
            expires_at_ms: 过期时间（毫秒时间戳）
            
        Returns:
            Dict: 创建的页面信息
            
        Raises:
            InvalidSlugError: 无效的 Slug 格式
            SlugConflictError: Slug 已存在
            AuthenticationError: 认证失败
            APIError: API 请求失败
        """
        data = {
            'markdown': markdown,
            'slug': slug,
            'theme': theme
        }
        
        if expires_at_ms is not None:
            data['expiresAtMs'] = expires_at_ms
        
        return self._make_request('POST', data=data)
    
    def create_page_from_file(self, file_path: str, slug: str, 
                             theme: str = "default", 
                             expires_at_ms: Optional[int] = None,
                             encoding: str = "utf-8") -> Dict[str, Any]:
        """
        从文件创建页面
        
        Args:
            file_path: Markdown 文件路径
            slug: 页面唯一标识
            theme: 页面主题，默认为 "default"
            expires_at_ms: 过期时间（毫秒时间戳）
            encoding: 文件编码，默认为 "utf-8"
            
        Returns:
            Dict: 创建的页面信息
            
        Raises:
            FileNotFoundError: 文件未找到
            InvalidSlugError: 无效的 Slug 格式
            SlugConflictError: Slug 已存在
            AuthenticationError: 认证失败
            APIError: API 请求失败
        """
        from .utils import read_file_content, validate_slug
        
        # 验证 Slug 格式
        validate_slug(slug)
        
        # 读取文件内容
        markdown_content = read_file_content(file_path, encoding)
        
        # 调用字符串创建方法
        return self.create_page_from_string(
            markdown=markdown_content,
            slug=slug,
            theme=theme,
            expires_at_ms=expires_at_ms
        )
    
    def update_page(self, page_id: str, markdown: Optional[str] = None, 
                   new_slug: Optional[str] = None, theme: Optional[str] = None,
                   expires_at_ms: Optional[int] = None) -> Dict[str, Any]:
        """
        更新页面
        
        Args:
            page_id: 页面 ID
            markdown: 新的 Markdown 内容
            new_slug: 新的 Slug
            theme: 新的主题
            expires_at_ms: 新的过期时间（毫秒时间戳）
            
        Returns:
            Dict: 更新后的页面信息
            
        Raises:
            PageNotFoundError: 页面未找到
            InvalidSlugError: 无效的 Slug 格式
            SlugConflictError: Slug 已存在
            AuthenticationError: 认证失败
            APIError: API 请求失败
        """
        data = {}
        
        if markdown is not None:
            data['markdown'] = markdown
        if new_slug is not None:
            data['slug'] = new_slug
        if theme is not None:
            data['theme'] = theme
        if expires_at_ms is not None:
            data['expiresAtMs'] = expires_at_ms
        
        return self._make_request('PUT', page_id, data=data)
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.session.close()