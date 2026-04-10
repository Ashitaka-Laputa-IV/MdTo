# MdTo Python Client

一个简洁易用的 Python 客户端，用于与 [mdto.page](https://mdto.page) API 交互，支持从文件和字符串创建、管理 Markdown 页面。

## 特性

- 🚀 简洁易用的 API 接口
- 📁 支持从文件和字符串创建页面
- 🎨 支持自定义主题
- ⏰ 支持设置页面过期时间
- 🔐 自动从环境变量读取 API 密钥
- 🛠️ 完善的异常处理
- 📝 完整的类型提示

## 安装

```bash
pip install mdto-client
```

## 快速开始

### 配置 API 密钥

首先，你需要获取 mdto.page 的 API 密钥，然后设置环境变量：

```bash
export MDTO_API_KEY="your-api-key-here"
```

或者在代码中直接传入：

```python
from mdto_client import MdTo

client = MdTo(api_key="your-api-key-here")
```

### 基本使用

```python
from mdto_client import MdTo

# 初始化客户端（自动从环境变量读取 API 密钥）
client = MdTo()

# 从字符串创建页面
page = client.create_page_from_string(
    markdown="# Hello World\n\nThis is my first page!",
    slug="my-first-page",
    theme="default"
)
print(f"页面已创建: {page['url']}")

# 从文件创建页面
page = client.create_page_from_file(
    file_path="README.md",
    slug="my-readme",
    theme="default"
)

# 列出所有页面
pages = client.list_pages()
for page in pages:
    print(f"- {page['slug']}: {page['url']}")

# 更新页面
client.update_page(
    page_id=page['id'],
    markdown="# Updated Content\n\nNew content here.",
    theme="dark"
)

# 删除页面
client.delete_page(page_id=page['id'])
```

### 使用上下文管理器

```python
from mdto_client import MdTo

with MdTo() as client:
    pages = client.list_pages()
    # 自动关闭会话
```

## API 文档

### `MdTo(api_key=None, base_url=None)`

初始化客户端。

**参数：**
- `api_key` (str, optional): API 密钥，如未提供则从 `MDTO_API_KEY` 环境变量读取
- `base_url` (str, optional): API 基础 URL，默认为官方地址

### `create_page_from_string(markdown, slug, theme="default", expires_at_ms=None)`

从字符串创建页面。

**参数：**
- `markdown` (str): Markdown 内容
- `slug` (str): 页面唯一标识
- `theme` (str): 页面主题，默认为 "default"
- `expires_at_ms` (int, optional): 过期时间（毫秒时间戳）

**返回：**
- Dict: 创建的页面信息

### `create_page_from_file(file_path, slug, theme="default", expires_at_ms=None, encoding="utf-8")`

从文件创建页面。

**参数：**
- `file_path` (str): Markdown 文件路径
- `slug` (str): 页面唯一标识
- `theme` (str): 页面主题，默认为 "default"
- `expires_at_ms` (int, optional): 过期时间（毫秒时间戳）
- `encoding` (str): 文件编码，默认为 "utf-8"

**返回：**
- Dict: 创建的页面信息

### `list_pages()`

列出所有页面。

**返回：**
- List[Dict]: 页面列表

### `update_page(page_id, markdown=None, new_slug=None, theme=None, expires_at_ms=None)`

更新页面。

**参数：**
- `page_id` (str): 页面 ID
- `markdown` (str, optional): 新的 Markdown 内容
- `new_slug` (str, optional): 新的 Slug
- `theme` (str, optional): 新的主题
- `expires_at_ms` (int, optional): 新的过期时间（毫秒时间戳）

**返回：**
- Dict: 更新后的页面信息

### `delete_page(page_id)`

删除页面。

**参数：**
- `page_id` (str): 页面 ID

**返回：**
- bool: 删除成功返回 True

## 异常处理

客户端提供详细的异常分类：

```python
from mdto_client import (
    MdToError,
    AuthenticationError,
    PageNotFoundError,
    SlugConflictError,
    InvalidSlugError,
    FileNotFoundError,
    APIError
)

try:
    client.create_page_from_string("# Test", "test-slug")
except AuthenticationError:
    print("认证失败，请检查 API 密钥")
except SlugConflictError:
    print("Slug 已存在")
except InvalidSlugError:
    print("Slug 格式无效")
except MdToError as e:
    print(f"MdTo 错误: {e}")
```

## 开发

### 安装开发依赖

```bash
git clone https://github.com/yourusername/mdto-client.git
cd mdto-client
pip install -e ".[dev]"
```

### 运行测试

```bash
pytest
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 相关链接

- [mdto.page 官网](https://mdto.page)
- [API 文档](https://mdto.page/docs)
