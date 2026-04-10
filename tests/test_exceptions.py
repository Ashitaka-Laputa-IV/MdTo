"""
异常类测试
"""

import pytest
from mdto_client.exceptions import (
    MdToError,
    AuthenticationError,
    PageNotFoundError,
    SlugConflictError,
    InvalidSlugError,
    FileNotFoundError,
    APIError,
    create_exception_from_response
)


class TestMdToExceptions:
    """MdTo 异常类测试"""
    
    def test_base_exception(self):
        """测试基础异常类"""
        error = MdToError("测试错误")
        assert str(error) == "测试错误"
        assert error.status_code is None
        assert error.response is None
    
    def test_exception_with_status_code(self):
        """测试带状态码的异常"""
        error = MdToError("测试错误", status_code=404)
        assert str(error) == "[404] 测试错误"
        assert error.status_code == 404
    
    def test_authentication_error(self):
        """测试认证错误"""
        error = AuthenticationError()
        assert error.status_code == 401
        assert "认证失败" in str(error)
    
    def test_page_not_found_error(self):
        """测试页面未找到错误"""
        error = PageNotFoundError("test-page")
        assert error.status_code == 404
        assert "test-page" in str(error)
    
    def test_slug_conflict_error(self):
        """测试 Slug 冲突错误"""
        error = SlugConflictError("existing-slug")
        assert error.status_code == 409
        assert "existing-slug" in str(error)
    
    def test_invalid_slug_error(self):
        """测试无效 Slug 错误"""
        error = InvalidSlugError("invalid@slug")
        assert error.status_code == 400
        assert "invalid@slug" in str(error)
    
    def test_file_not_found_error(self):
        """测试文件未找到错误"""
        error = FileNotFoundError("/path/to/nonexistent.md")
        assert "/path/to/nonexistent.md" in str(error)
        assert error.status_code is None
    
    def test_api_error(self):
        """测试 API 错误"""
        error = APIError("API 请求失败", status_code=500)
        assert error.status_code == 500
        assert "API 请求失败" in str(error)


class TestExceptionFactory:
    """异常工厂函数测试"""
    
    def test_create_exception_from_401(self, mocker):
        """测试从 401 响应创建异常"""
        mock_response = mocker.Mock()
        mock_response.status_code = 401
        mock_response.json.return_value = {"message": "认证失败"}
        
        exception = create_exception_from_response(mock_response)
        assert isinstance(exception, AuthenticationError)
        assert exception.status_code == 401
        assert "认证失败" in str(exception)
    
    def test_create_exception_from_404(self, mocker):
        """测试从 404 响应创建异常"""
        mock_response = mocker.Mock()
        mock_response.status_code = 404
        mock_response.json.return_value = {"message": "页面未找到"}
        
        exception = create_exception_from_response(mock_response)
        assert isinstance(exception, PageNotFoundError)
        assert exception.status_code == 404
    
    def test_create_exception_from_409(self, mocker):
        """测试从 409 响应创建异常"""
        mock_response = mocker.Mock()
        mock_response.status_code = 409
        mock_response.json.return_value = {"message": "Slug 已存在"}
        
        exception = create_exception_from_response(mock_response)
        assert isinstance(exception, SlugConflictError)
        assert exception.status_code == 409
    
    def test_create_exception_from_400(self, mocker):
        """测试从 400 响应创建异常"""
        mock_response = mocker.Mock()
        mock_response.status_code = 400
        mock_response.json.return_value = {"message": "无效的 Slug"}
        
        exception = create_exception_from_response(mock_response)
        assert isinstance(exception, InvalidSlugError)
        assert exception.status_code == 400
    
    def test_create_exception_from_unknown_status(self, mocker):
        """测试从未知状态码创建异常"""
        mock_response = mocker.Mock()
        mock_response.status_code = 418  # I'm a teapot
        mock_response.json.return_value = {"message": "未知错误"}
        
        exception = create_exception_from_response(mock_response)
        assert isinstance(exception, APIError)
        assert exception.status_code == 418
    
    def test_create_exception_with_text_response(self, mocker):
        """测试从文本响应创建异常"""
        mock_response = mocker.Mock()
        mock_response.status_code = 500
        mock_response.json.side_effect = ValueError("不是 JSON")
        mock_response.text = "服务器错误"
        
        exception = create_exception_from_response(mock_response)
        assert isinstance(exception, APIError)
        assert "服务器错误" in str(exception)