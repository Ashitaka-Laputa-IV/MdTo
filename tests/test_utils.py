"""
工具函数测试
"""

import pytest
import tempfile
import os
from mdto_client.utils import (
    validate_slug,
    read_file_content,
    is_valid_markdown_file,
    sanitize_filename,
    generate_slug_from_filename
)
from mdto_client.exceptions import InvalidSlugError, FileNotFoundError


class TestSlugValidation:
    """Slug 验证测试"""
    
    def test_valid_slug(self):
        """测试有效的 Slug"""
        valid_slugs = [
            "hello",
            "hello-world",
            "hello_world",
            "hello123",
            "test-page-2024",
            "a" * 100  # 最大长度
        ]
        
        for slug in valid_slugs:
            validate_slug(slug)  # 不应该抛出异常
    
    def test_invalid_slug_empty(self):
        """测试空 Slug"""
        with pytest.raises(InvalidSlugError) as exc_info:
            validate_slug("")
        assert "不能为空" in str(exc_info.value)
    
    def test_invalid_slug_too_long(self):
        """测试过长的 Slug"""
        with pytest.raises(InvalidSlugError) as exc_info:
            validate_slug("a" * 101)  # 超过 100 个字符
        assert "长度不能超过" in str(exc_info.value)
    
    def test_invalid_slug_special_chars(self):
        """测试包含特殊字符的 Slug"""
        invalid_slugs = [
            "hello@world",
            "hello.world",
            "hello world",
            "hello#world",
            "hello/world"
        ]
        
        for slug in invalid_slugs:
            with pytest.raises(InvalidSlugError):
                validate_slug(slug)


class TestFileOperations:
    """文件操作测试"""
    
    def test_read_file_content_utf8(self, tmp_path):
        """测试读取 UTF-8 文件"""
        file_path = tmp_path / "test.md"
        content = "# 测试文件\n\n这是测试内容。"
        file_path.write_text(content, encoding='utf-8')
        
        result = read_file_content(str(file_path))
        assert result == content
    
    def test_read_file_content_with_encoding(self, tmp_path):
        """测试使用指定编码读取文件"""
        file_path = tmp_path / "test.md"
        content = "# 测试文件"
        file_path.write_text(content, encoding='utf-8')
        
        result = read_file_content(str(file_path), encoding='utf-8')
        assert result == content
    
    def test_read_nonexistent_file(self):
        """测试读取不存在的文件"""
        with pytest.raises(FileNotFoundError):
            read_file_content("/nonexistent/path/file.md")
    
    def test_read_directory_instead_of_file(self, tmp_path):
        """测试读取目录而不是文件"""
        dir_path = tmp_path / "directory"
        dir_path.mkdir()
        
        with pytest.raises(FileNotFoundError) as exc_info:
            read_file_content(str(dir_path))
        assert "不是文件" in str(exc_info.value)


class TestMarkdownFileValidation:
    """Markdown 文件验证测试"""
    
    def test_valid_markdown_file(self, tmp_path):
        """测试有效的 Markdown 文件"""
        file_path = tmp_path / "test.md"
        file_path.write_text("# Test", encoding='utf-8')
        
        assert is_valid_markdown_file(str(file_path)) is True
    
    def test_markdown_file_with_different_extensions(self, tmp_path):
        """测试不同扩展名的 Markdown 文件"""
        for ext in ['.md', '.markdown', '.MD', '.Markdown']:
            file_path = tmp_path / f"test{ext}"
            file_path.write_text("# Test", encoding='utf-8')
            
            assert is_valid_markdown_file(str(file_path)) is True
    
    def test_invalid_extension(self, tmp_path):
        """测试无效扩展名"""
        file_path = tmp_path / "test.txt"
        file_path.write_text("# Test", encoding='utf-8')
        
        assert is_valid_markdown_file(str(file_path)) is False
    
    def test_nonexistent_file(self):
        """测试不存在的文件"""
        assert is_valid_markdown_file("/nonexistent/file.md") is False
    
    def test_file_too_large(self, tmp_path):
        """测试过大的文件"""
        file_path = tmp_path / "large.md"
        
        # 创建超过 10MB 的文件
        large_content = "x" * (11 * 1024 * 1024)  # 11MB
        file_path.write_text(large_content, encoding='utf-8')
        
        assert is_valid_markdown_file(str(file_path)) is False


class TestFilenameSanitization:
    """文件名清理测试"""
    
    def test_sanitize_filename(self):
        """测试文件名清理"""
        test_cases = [
            ("normal_file.md", "normal_file.md"),
            ("file with spaces.md", "file with spaces.md"),
            ("file/with/slashes.md", "file_with_slashes.md"),
            ("file\\with\\backslashes.md", "file_with_backslashes.md"),
            ("file:with:colons.md", "file_with_colons.md"),
            ("file*with*asterisks.md", "file_with_asterisks.md"),
            ("file?with?question.md", "file_with_question.md"),
            ("file"with"quotes.md", "file_with_quotes.md"),
            ("file<with>angles.md", "file_with_angles.md"),
            ("file|with|pipe.md", "file_with_pipe.md"),
            (".hidden_file.md", "hidden_file.md"),
            ("file with .md", "file with .md"),
        ]
        
        for input_name, expected in test_cases:
            result = sanitize_filename(input_name)
            assert result == expected


class TestSlugGeneration:
    """Slug 生成测试"""
    
    def test_generate_slug_from_filename(self):
        """测试从文件名生成 Slug"""
        test_cases = [
            ("simple-file.md", "simple-file"),
            ("File With Spaces.md", "file-with-spaces"),
            ("File-with-Mixed-Case.md", "file-with-mixed-case"),
            ("file_with_underscores.md", "file-with-underscores"),
            ("file-with-special@chars.md", "file-with-special-chars"),
            ("file.with.dots.md", "file-with-dots"),
            ("file-with--multiple---dashes.md", "file-with-multiple-dashes"),
            ("---file-with-leading-dashes.md", "file-with-leading-dashes"),
            ("file-with-trailing-dashes---.md", "file-with-trailing-dashes"),
            (".hidden-file.md", "hidden-file"),
            ("file.md", "file"),
            ("", "untitled"),
            (".md", "untitled"),
        ]
        
        for filename, expected in test_cases:
            result = generate_slug_from_filename(filename)
            assert result == expected
    
    def test_generate_slug_with_path(self):
        """测试从包含路径的文件名生成 Slug"""
        result = generate_slug_from_filename("/path/to/my-file.md")
        assert result == "my-file"
        
        result = generate_slug_from_filename("C:\\path\\to\\my-file.md")
        assert result == "my-file"