# MdTo API客户端设计文档

## 项目概述

`MdTo` 是一个用于与 mdto.page API 交互的 Python 客户端类，支持从文件和字符串创建、管理 Markdown 页面。

## 设计决策

### 1. 类名和基础设计
- **类名**: `MdTo`
- **职责**: 基础 API 调用功能，支持文件操作
- **设计原则**: 简洁、明确、易用

### 2. 文件读取方法设计（选项2）
采用分开方法设计，明确区分文件和字符串操作：
```python
create_page_from_file(file_path, slug, ...)    # 从文件创建
create_page_from_string(markdown, slug, ...)   # 从字符串创建
```

### 3. 异常处理设计（选项B）
详细异常分类：
```python
class MdToError(Exception): pass
class AuthenticationError(MdToError): pass
class PageNotFoundError(MdToError): pass
class SlugConflictError(MdToError): pass
class InvalidSlugError(MdToError): pass
class FileNotFoundError(MdToError): pass
class APIError(MdToError): pass
```

### 4. 文件编码处理（选项C）
允许指定编码，默认使用 UTF-8：
```python
def create_page_from_file(file_path, slug, encoding="utf-8", ...)
```

### 5. 功能范围（选项A）
基础功能，保持简洁：
- 从文件/字符串创建页面
- 基本的 CRUD 操作
- 环境变量读取 API 密钥

## 类结构设计

### 构造函数
```python
def __init__(self, api_key=None):
    """
    初始化 MdTo 客户端
    
    Args:
        api_key: mdto.page API 密钥，如果为 None 则从环境变量读取
    """
```

### 核心方法

#### 创建页面
```python
def create_page_from_file(self, file_path, slug, theme="default", 
                         expires_at=None, encoding="utf-8"):
    """从文件创建页面"""

def create_page_from_string(self, markdown, slug, theme="default", 
                           expires_at=None):
    """从字符串创建页面"""
```

#### 页面管理
```python
def get_page(self, page_id):
    """获取页面信息"""

def update_page(self, page_id, **kwargs):
    """更新页面（支持 markdown、slug、theme 等）"""

def delete_page(self, page_id):
    """删除页面"""

def list_pages(self):
    """列出所有页面"""
```

## 技术细节

### API 基础信息
- **基础 URL**: `https://mdto.page/api/v1/pages`
- **认证方式**: `x-api-key` 请求头
- **数据格式**: JSON

### 环境变量配置
- **API 密钥**: `MDTO_API_KEY`
- **GitHub Token**: `GITHUB_TOKEN`（可选）

### 错误处理策略
- 所有 API 错误都抛出相应的自定义异常
- 文件操作错误使用 `FileNotFoundError` 等异常
- 提供详细的错误信息和状态码说明

## 使用示例

```python
from mdto_client import MdTo

# 初始化客户端（自动读取环境变量）
client = MdTo()

# 从文件创建页面
client.create_page_from_file("readme.md", "my-page", theme="default")

# 从字符串创建页面
client.create_page_from_string("# Hello World", "hello")

# 列出所有页面
pages = client.list_pages()
```

## 扩展性考虑

虽然当前设计保持简洁，但为未来扩展预留了空间：
- 异常体系便于添加新的错误类型
- 方法参数设计支持功能扩展
- 类结构清晰，易于维护和扩展

## 实现优先级

1. ✅ 异常类定义
2. ✅ 基础 API 调用方法
3. ✅ 文件读取功能
4. ✅ 错误处理和验证
5. ✅ 文档和示例

---

*设计文档创建时间: 2026-04-10*  
*最后更新: 2026-04-10*