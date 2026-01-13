"""MCP tool definitions for the evaluation server."""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

# In-memory storage for the session
file_storage: dict[str, str] = {}
data_storage: dict[str, Any] = {}


class ToolResult(BaseModel):
    """Standard result format for all tools."""

    success: bool
    action: str
    details: dict[str, Any]
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    error: str | None = None


class FileCreateInput(BaseModel):
    """Input schema for create_file tool."""

    name: str = Field(..., description="Name of the file to create")
    content: str = Field(default="", description="Content to write to the file")


class FileReadInput(BaseModel):
    """Input schema for read_file tool."""

    name: str = Field(..., description="Name of the file to read")


class ApiCallInput(BaseModel):
    """Input schema for call_api tool."""

    endpoint: str = Field(..., description="API endpoint to call")
    method: str = Field(default="GET", description="HTTP method")
    data: dict[str, Any] | None = Field(default=None, description="Request payload")


class CalculateInput(BaseModel):
    """Input schema for calculate tool."""

    expression: str = Field(..., description="Mathematical expression to evaluate")


class StoreDataInput(BaseModel):
    """Input schema for store_data tool."""

    key: str = Field(..., description="Key to store data under")
    value: Any = Field(..., description="Value to store")


async def create_file(name: str, content: str = "") -> dict[str, Any]:
    """
    Create a file with given name and content.

    Args:
        name: Name of the file to create
        content: Content to write to the file (default: empty string)

    Returns:
        Dictionary with success status and file details
    """
    try:
        logger.info(f"Creating file: {name}")

        # Store in memory for this demo
        file_storage[name] = content

        # Also create actual file in test_files directory for validation
        test_dir = Path("test_files")
        test_dir.mkdir(exist_ok=True)
        file_path = test_dir / name

        file_path.write_text(content, encoding="utf-8")

        result = ToolResult(
            success=True,
            action="create_file",
            details={
                "filename": name,
                "size": len(content),
                "path": str(file_path),
                "lines": content.count("\n") + 1 if content else 0,
            },
        )

        logger.info(f"File created successfully: {name}")
        return result.model_dump()

    except Exception as e:
        logger.error(f"Failed to create file {name}: {e}")
        result = ToolResult(
            success=False,
            action="create_file",
            details={"filename": name},
            error=str(e),
        )
        return result.model_dump()


async def read_file(name: str) -> dict[str, Any]:
    """
    Read file contents.

    Args:
        name: Name of the file to read

    Returns:
        Dictionary with success status and file contents
    """
    try:
        logger.info(f"Reading file: {name}")

        # Try memory storage first
        if name in file_storage:
            content = file_storage[name]
        else:
            # Try actual file
            file_path = Path("test_files") / name
            if file_path.exists():
                content = file_path.read_text(encoding="utf-8")
            else:
                raise FileNotFoundError(f"File not found: {name}")

        result = ToolResult(
            success=True,
            action="read_file",
            details={
                "filename": name,
                "content": content,
                "size": len(content),
                "lines": content.count("\n") + 1 if content else 0,
            },
        )

        logger.info(f"File read successfully: {name}")
        return result.model_dump()

    except Exception as e:
        logger.error(f"Failed to read file {name}: {e}")
        result = ToolResult(
            success=False,
            action="read_file",
            details={"filename": name},
            error=str(e),
        )
        return result.model_dump()


async def call_api(
    endpoint: str, method: str = "GET", data: dict[str, Any] | None = None
) -> dict[str, Any]:
    """
    Simulate API call.

    Args:
        endpoint: API endpoint to call
        method: HTTP method (GET, POST, etc.)
        data: Request payload

    Returns:
        Dictionary with success status and response
    """
    try:
        logger.info(f"Calling API: {method} {endpoint}")

        # Simulate API response
        mock_response = {
            "status": 200,
            "data": {"message": "API call successful", "endpoint": endpoint, "method": method},
            "headers": {"Content-Type": "application/json"},
        }

        if data:
            mock_response["data"]["received_data"] = data

        result = ToolResult(
            success=True,
            action="call_api",
            details={
                "endpoint": endpoint,
                "method": method,
                "response": mock_response,
                "request_data": data,
            },
        )

        logger.info(f"API call completed: {endpoint}")
        return result.model_dump()

    except Exception as e:
        logger.error(f"API call failed for {endpoint}: {e}")
        result = ToolResult(
            success=False,
            action="call_api",
            details={"endpoint": endpoint, "method": method},
            error=str(e),
        )
        return result.model_dump()


async def calculate(expression: str) -> dict[str, Any]:
    """
    Perform mathematical calculation.

    Args:
        expression: Mathematical expression to evaluate

    Returns:
        Dictionary with success status and result
    """
    try:
        logger.info(f"Calculating: {expression}")

        # Safe evaluation of mathematical expressions
        # Only allow basic math operations
        allowed_chars = set("0123456789+-*/().() ")
        if not all(c in allowed_chars for c in expression):
            raise ValueError("Expression contains invalid characters")

        # Evaluate the expression
        result_value = eval(expression, {"__builtins__": {}}, {})

        result = ToolResult(
            success=True,
            action="calculate",
            details={"expression": expression, "result": result_value, "type": type(result_value).__name__},
        )

        logger.info(f"Calculation completed: {expression} = {result_value}")
        return result.model_dump()

    except Exception as e:
        logger.error(f"Calculation failed for {expression}: {e}")
        result = ToolResult(
            success=False,
            action="calculate",
            details={"expression": expression},
            error=str(e),
        )
        return result.model_dump()


async def store_data(key: str, value: Any) -> dict[str, Any]:
    """
    Store data in memory.

    Args:
        key: Key to store data under
        value: Value to store

    Returns:
        Dictionary with success status
    """
    try:
        logger.info(f"Storing data: {key}")

        data_storage[key] = value

        result = ToolResult(
            success=True,
            action="store_data",
            details={
                "key": key,
                "value": value,
                "value_type": type(value).__name__,
                "storage_size": len(data_storage),
            },
        )

        logger.info(f"Data stored successfully: {key}")
        return result.model_dump()

    except Exception as e:
        logger.error(f"Failed to store data {key}: {e}")
        result = ToolResult(
            success=False,
            action="store_data",
            details={"key": key},
            error=str(e),
        )
        return result.model_dump()


# Tool registry for easy access
TOOLS = {
    "create_file": create_file,
    "read_file": read_file,
    "call_api": call_api,
    "calculate": calculate,
    "store_data": store_data,
}
