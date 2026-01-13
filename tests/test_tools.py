"""Tests for MCP tools."""

import pytest
from src.tools import create_file, read_file, call_api, calculate, store_data


@pytest.mark.asyncio
async def test_create_file_success() -> None:
    """Test successful file creation."""
    result = await create_file(name="test.txt", content="Hello World")

    assert result["success"] is True
    assert result["action"] == "create_file"
    assert result["details"]["filename"] == "test.txt"
    assert result["details"]["size"] == 11  # len("Hello World")
    assert "timestamp" in result


@pytest.mark.asyncio
async def test_create_file_empty() -> None:
    """Test creating empty file."""
    result = await create_file(name="empty.txt")

    assert result["success"] is True
    assert result["details"]["size"] == 0


@pytest.mark.asyncio
async def test_read_file_success() -> None:
    """Test successful file reading."""
    # First create a file
    await create_file(name="read_test.txt", content="Test content")

    # Then read it
    result = await read_file(name="read_test.txt")

    assert result["success"] is True
    assert result["action"] == "read_file"
    assert result["details"]["content"] == "Test content"
    assert result["details"]["filename"] == "read_test.txt"


@pytest.mark.asyncio
async def test_read_file_not_found() -> None:
    """Test reading non-existent file."""
    result = await read_file(name="nonexistent.txt")

    assert result["success"] is False
    assert result["error"] is not None


@pytest.mark.asyncio
async def test_call_api_get() -> None:
    """Test API call with GET method."""
    result = await call_api(endpoint="/api/users", method="GET")

    assert result["success"] is True
    assert result["action"] == "call_api"
    assert result["details"]["endpoint"] == "/api/users"
    assert result["details"]["method"] == "GET"
    assert "response" in result["details"]


@pytest.mark.asyncio
async def test_call_api_post() -> None:
    """Test API call with POST method and data."""
    data = {"name": "John", "email": "john@example.com"}
    result = await call_api(endpoint="/api/users", method="POST", data=data)

    assert result["success"] is True
    assert result["details"]["method"] == "POST"
    assert result["details"]["request_data"] == data


@pytest.mark.asyncio
async def test_calculate_simple() -> None:
    """Test simple calculation."""
    result = await calculate(expression="2 + 2")

    assert result["success"] is True
    assert result["action"] == "calculate"
    assert result["details"]["expression"] == "2 + 2"
    assert result["details"]["result"] == 4


@pytest.mark.asyncio
async def test_calculate_complex() -> None:
    """Test complex calculation."""
    result = await calculate(expression="(10 + 5) * 2 - 8")

    assert result["success"] is True
    assert result["details"]["result"] == 22


@pytest.mark.asyncio
async def test_calculate_invalid() -> None:
    """Test calculation with invalid expression."""
    result = await calculate(expression="import os")

    assert result["success"] is False
    assert result["error"] is not None


@pytest.mark.asyncio
async def test_store_data_simple() -> None:
    """Test storing simple data."""
    result = await store_data(key="username", value="alice")

    assert result["success"] is True
    assert result["action"] == "store_data"
    assert result["details"]["key"] == "username"
    assert result["details"]["value"] == "alice"


@pytest.mark.asyncio
async def test_store_data_complex() -> None:
    """Test storing complex data."""
    data = {"users": [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]}
    result = await store_data(key="user_data", value=data)

    assert result["success"] is True
    assert result["details"]["value"] == data
    assert result["details"]["value_type"] == "dict"
