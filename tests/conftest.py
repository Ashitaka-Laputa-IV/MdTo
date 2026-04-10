"""
测试配置和 fixture

提供测试所需的共享配置和工具函数，
特别注意处理 API 的 10 页面限制。
"""

import pytest
import os
from typing import Generator, Dict, Any

from mdto_client import MdTo


# 测试配置
MAX_PAGES = 10  # API 最大页面数
TEST_API_KEY = os.getenv('MDTO_API_KEY')


@pytest.fixture(scope="session")
def client() -> Generator[MdTo, None, None]:
    """
    创建测试客户端
    
    注意：由于 API 限制最多 10 个页面，
    测试需要管理页面数量。
    """
    if not TEST_API_KEY:
        pytest.skip("未设置 MDTO_API_KEY 环境变量")
    
    client = MdTo(api_key=TEST_API_KEY)
    yield client
    
    # 测试结束后清理测试页面
    cleanup_test_pages(client)


def cleanup_test_pages(client: MdTo) -> None:
    """
    清理测试页面，确保不超过 API 限制
    
    Args:
        client: MdTo 客户端实例
    """
    try:
        pages = client.list_pages()
        
        # 删除标记为测试的页面
        for page in pages:
            if page.get('slug', '').startswith('test_'):
                try:
                    client.delete_page(page['id'])
                except Exception:
                    pass  # 忽略删除错误
    except Exception:
        pass  # 忽略清理错误


def ensure_page_capacity(client: MdTo) -> None:
    """
    确保有足够的页面容量进行测试
    
    Args:
        client: MdTo 客户端实例
        
    Raises:
        RuntimeError: 无法释放足够的页面容量
    """
    try:
        pages = client.list_pages()
        
        # 如果页面数量接近限制，删除一些测试页面
        if len(pages) >= MAX_PAGES - 2:  # 保留 2 个空位
            deleted_count = 0
            for page in pages:
                if page.get('slug', '').startswith('test_'):
                    try:
                        client.delete_page(page['id'])
                        deleted_count += 1
                        if len(pages) - deleted_count <= MAX_PAGES - 3:
                            break  # 释放足够空间后停止
                    except Exception:
                        pass  # 忽略删除错误
    except Exception as e:
        pytest.skip(f"无法确保页面容量: {str(e)}")


@pytest.fixture
def test_slug() -> str:
    """生成唯一的测试 Slug"""
    import time
    return f"test_page_{int(time.time() * 1000)}"


@pytest.fixture
def test_markdown_content() -> str:
    """测试用的 Markdown 内容"""
    return """
# 测试页面

这是一个用于测试的 Markdown 页面。

- 列表项 1
- 列表项 2
- 列表项 3

**粗体文本** *斜体文本*

```python
print("Hello, World!")
```
"""


@pytest.fixture
def test_file_path(tmp_path) -> str:
    """创建测试 Markdown 文件"""
    file_path = tmp_path / "test.md"
    file_path.write_text("""
# 测试文件

这是从文件创建的测试内容。
""", encoding='utf-8')
    return str(file_path)


# 测试装饰器
def skip_if_no_api_key(func):
    """如果没有 API 密钥则跳过测试"""
    return pytest.mark.skipif(
        not TEST_API_KEY, 
        reason="需要设置 MDTO_API_KEY 环境变量"
    )(func)


def handle_api_limit(func):
    """处理 API 限制的装饰器"""
    def wrapper(*args, **kwargs):
        # 检查是否有 client 参数
        client = None
        for arg in args:
            if isinstance(arg, MdTo):
                client = arg
                break
        
        if client:
            ensure_page_capacity(client)
        
        return func(*args, **kwargs)
    
    return wrapper