"""Main MCP server using official Anthropic MCP Python SDK."""

import asyncio
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .tools import (
    create_file,
    read_file,
    call_api,
    calculate,
    store_data,
    FileCreateInput,
    FileReadInput,
    ApiCallInput,
    CalculateInput,
    StoreDataInput,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create MCP server instance
app = Server("mcp-evaluation-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """
    List all available tools.

    Returns:
        List of tool definitions with schemas
    """
    return [
        Tool(
            name="create_file",
            description="Create a file with given name and content",
            inputSchema=FileCreateInput.model_json_schema(),
        ),
        Tool(
            name="read_file",
            description="Read file contents",
            inputSchema=FileReadInput.model_json_schema(),
        ),
        Tool(
            name="call_api",
            description="Simulate an API call to a given endpoint",
            inputSchema=ApiCallInput.model_json_schema(),
        ),
        Tool(
            name="calculate",
            description="Perform mathematical calculation",
            inputSchema=CalculateInput.model_json_schema(),
        ),
        Tool(
            name="store_data",
            description="Store data in memory",
            inputSchema=StoreDataInput.model_json_schema(),
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """
    Handle tool calls from agents.

    Args:
        name: Name of the tool to call
        arguments: Tool arguments

    Returns:
        List of text content responses

    Raises:
        ValueError: If tool is not found
    """
    logger.info(f"Tool called: {name} with arguments: {arguments}")

    try:
        if name == "create_file":
            result = await create_file(**arguments)
        elif name == "read_file":
            result = await read_file(**arguments)
        elif name == "call_api":
            result = await call_api(**arguments)
        elif name == "calculate":
            result = await calculate(**arguments)
        elif name == "store_data":
            result = await store_data(**arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")

        # Format result as text content
        import json

        return [TextContent(type="text", text=json.dumps(result, indent=2))]

    except Exception as e:
        logger.error(f"Tool execution failed: {e}")
        error_result = {
            "success": False,
            "action": name,
            "error": str(e),
        }
        import json

        return [TextContent(type="text", text=json.dumps(error_result, indent=2))]


async def main() -> None:
    """Run the MCP server."""
    logger.info("Starting MCP Evaluation Server...")
    logger.info("Available tools: create_file, read_file, call_api, calculate, store_data")

    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
