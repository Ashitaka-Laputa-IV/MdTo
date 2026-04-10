"""
MdTo 客户端异常类定义

定义所有与 MdTo 客户端相关的自定义异常，
提供详细的错误分类和错误信息。
"""


class MdToError(Exception):
    """所有 MdTo 异常的基类"""
    
    def __init__(self, message, status_code=None, response=None):
        """
        初始化异常
        
        Args:
            message: 错误消息
            status_code: HTTP 状态码（可选）
            response: 原始响应对象（可选）
        """
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)
    
    def __str__(self):
        """返回格式化的错误信息"""
        if self.status_code:
            return f"[{self.status_code}] {self.message}"
        return self.message


class AuthenticationError(MdToError):
    """认证错误（401 Unauthorized）"""
    
    def __init__(self, message="认证失败，请检查 API 密钥", status_code=401, response=None):
        super().__init__(message, status_code, response)


class PageNotFoundError(MdToError):
    """页面未找到错误（404 Not Found）"""
    
    def __init__(self, page_id=None, message="页面未找到", status_code=404, response=None):
        if page_id:
            message = f"页面未找到: {page_id}"
        super().__init__(message, status_code, response)


class SlugConflictError(MdToError):
    """Slug 冲突错误（409 Conflict）"""
    
    def __init__(self, slug=None, message="Slug 已存在", status_code=409, response=None):
        if slug:
            message = f"Slug 已存在: {slug}"
        super().__init__(message, status_code, response)


class InvalidSlugError(MdToError):
    """无效 Slug 错误（400 Bad Request）"""
    
    def __init__(self, slug=None, message="无效的 Slug 格式", status_code=400, response=None):
        if slug:
            message = f"无效的 Slug 格式: {slug}"
        super().__init__(message, status_code, response)


class FileNotFoundError(MdToError):
    """文件未找到错误"""
    
    def __init__(self, file_path=None, message="文件未找到"):
        if file_path:
            message = f"文件未找到: {file_path}"
        super().__init__(message)


class APIError(MdToError):
    """通用 API 错误"""
    
    def __init__(self, message="API 请求失败", status_code=None, response=None):
        super().__init__(message, status_code, response)


# HTTP 状态码到异常类的映射
STATUS_CODE_TO_EXCEPTION = {
    400: InvalidSlugError,
    401: AuthenticationError,
    404: PageNotFoundError,
    409: SlugConflictError,
}


def create_exception_from_response(response):
    """
    根据 HTTP 响应创建相应的异常
    
    Args:
        response: requests.Response 对象
        
    Returns:
        MdToError: 相应的异常实例
    """
    status_code = response.status_code
    
    try:
        error_data = response.json()
        message = error_data.get('message', '未知错误')
    except:
        message = response.text or '未知错误'
    
    # 查找对应的异常类
    exception_class = STATUS_CODE_TO_EXCEPTION.get(status_code, APIError)
    
    return exception_class(
        message=message,
        status_code=status_code,
        response=response
    )