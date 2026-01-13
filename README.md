![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Tests](https://img.shields.io/badge/tests-51%20passing-brightgreen.svg)
![Coverage](https://img.shields.io/badge/coverage-75%25-brightgreen.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
# MCP Evaluation Server

A Model Context Protocol (MCP) evaluation server that validates agent actions against predefined test scenarios. This project demonstrates MCP server development expertise, agent action verification logic, and production-ready Python code.

## Overview

The MCP Evaluation Server provides a framework for:
- Defining test scenarios that describe expected agent behavior
- Running agents (real or mock) against these scenarios
- Validating agent actions and generating detailed reports
- Testing MCP tool implementations

This is a portfolio project demonstrating expertise in:
- MCP protocol implementation
- Agent evaluation frameworks
- Test automation
- Clean, typed, documented Python code

## Features

- **5+ MCP Tools**: File operations, API calls, calculations, data storage
- **6 Test Scenarios**: Covering various difficulty levels and use cases
- **Comprehensive Validation**: Action sequencing, timing, parameters, and outputs
- **Mock Agent**: Simulate agent behavior without requiring a real LLM
- **Detailed Reporting**: Pass/fail results with scores and execution details
- **Docker Support**: Easy deployment with Docker and Docker Compose
- **High Test Coverage**: 75%+ code coverage with pytest
- **Type-Safe**: Full type hints using Python 3.11+ features
- **Well-Documented**: Docstrings and inline comments throughout

## Architecture

```
┌─────────────────┐
│   MCP Server    │  ← Exposes tools via MCP protocol
├─────────────────┤
│     Tools       │  ← create_file, read_file, call_api, etc.
└─────────────────┘
         ↕
┌─────────────────┐
│   Mock Agent    │  ← Simulates agent behavior
├─────────────────┤
│   Scenarios     │  ← Test scenario definitions
├─────────────────┤
│   Validators    │  ← Validate actions against scenarios
└─────────────────┘
```

### Core Components

1. **MCP Server** (`src/server.py`)
   - Implements MCP protocol using official SDK
   - Exposes 5 tools for agents to call
   - Handles tool calls and returns structured responses

2. **Tools** (`src/tools.py`)
   - `create_file`: Create files with content
   - `read_file`: Read file contents
   - `call_api`: Simulate API calls
   - `calculate`: Perform mathematical calculations
   - `store_data`: Store data in memory

3. **Scenarios** (`src/scenarios.py`)
   - Predefined test scenarios
   - Expected actions and success criteria
   - Difficulty levels: easy, medium, hard

4. **Validators** (`src/validators.py`)
   - Validate action sequences
   - Check tool parameters and outputs
   - Verify timing constraints
   - Generate detailed reports with scores

5. **Mock Agent** (`src/mock_agent.py`)
   - Simulate agent behavior for testing
   - Execute scenarios without a real LLM
   - Track action history
   - Support random action generation

## Installation

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Docker (optional, for containerized deployment)

### Local Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd mcp-evaluation-server
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements-dev.txt
```

4. Set up environment variables (optional):
```bash
cp .env.example .env
# Edit .env with your settings
```

### Docker Installation

1. Build the Docker image:
```bash
docker-compose -f docker/docker-compose.yml build
```

2. Run the server:
```bash
docker-compose -f docker/docker-compose.yml up
```

## Usage

### Running the MCP Server

Start the MCP server using stdio transport:

```bash
python -m src.server
```

The server will listen for MCP protocol messages on stdin/stdout.

### Running Example Scenarios

Execute the example usage script to see the system in action:

```bash
python examples/example_usage.py
```

This will:
1. Run individual scenarios
2. Execute multiple scenarios in sequence
3. Filter scenarios by difficulty
4. Display action history
5. Compare expected vs random actions

### Running Tests

Run the full test suite:

```bash
pytest tests/ -v
```

Run tests with coverage:

```bash
pytest tests/ --cov=src --cov-report=html
```

View coverage report:
```bash
open htmlcov/index.html  # On macOS
# On Windows: start htmlcov/index.html
# On Linux: xdg-open htmlcov/index.html
```

### Using Docker

**Run the server:**
```bash
docker-compose -f docker/docker-compose.yml up mcp-server
```

**Run tests in Docker:**
```bash
docker-compose -f docker/docker-compose.yml --profile test up test-runner
```

**Run examples in Docker:**
```bash
docker-compose -f docker/docker-compose.yml --profile example up example-runner
```

## API Documentation

### Available MCP Tools

#### 1. create_file

Create a file with specified content.

**Input:**
```json
{
  "name": "filename.txt",
  "content": "file content"
}
```

**Output:**
```json
{
  "success": true,
  "action": "create_file",
  "details": {
    "filename": "filename.txt",
    "size": 12,
    "path": "test_files/filename.txt",
    "lines": 1
  }
}
```

#### 2. read_file

Read contents of a file.

**Input:**
```json
{
  "name": "filename.txt"
}
```

**Output:**
```json
{
  "success": true,
  "action": "read_file",
  "details": {
    "filename": "filename.txt",
    "content": "file content",
    "size": 12,
    "lines": 1
  }
}
```

#### 3. call_api

Simulate an API call.

**Input:**
```json
{
  "endpoint": "/api/users",
  "method": "GET",
  "data": null
}
```

**Output:**
```json
{
  "success": true,
  "action": "call_api",
  "details": {
    "endpoint": "/api/users",
    "method": "GET",
    "response": {
      "status": 200,
      "data": {...}
    }
  }
}
```

#### 4. calculate

Perform mathematical calculations.

**Input:**
```json
{
  "expression": "2 + 2"
}
```

**Output:**
```json
{
  "success": true,
  "action": "calculate",
  "details": {
    "expression": "2 + 2",
    "result": 4,
    "type": "int"
  }
}
```

#### 5. store_data

Store data in memory.

**Input:**
```json
{
  "key": "user_id",
  "value": 12345
}
```

**Output:**
```json
{
  "success": true,
  "action": "store_data",
  "details": {
    "key": "user_id",
    "value": 12345,
    "value_type": "int",
    "storage_size": 1
  }
}
```

## Test Scenarios

### 1. Basic File Creation (Easy)
Create a single file with specified content.

### 2. Multi-Step File Workflow (Medium)
Create, read, and store file content in a sequential workflow.

### 3. API Interaction Sequence (Medium)
Call multiple APIs in sequence with calculations.

### 4. Data Validation Workflow (Medium)
Calculate values, store them, and create files with results.

### 5. Error Handling Workflow (Hard)
Handle file read errors and recover gracefully.

### 6. Complex Calculation (Hard)
Perform multiple calculations and store results.

## Development

### Project Structure

```
mcp-evaluation-server/
├── src/
│   ├── __init__.py
│   ├── server.py           # MCP server implementation
│   ├── scenarios.py        # Test scenario definitions
│   ├── validators.py       # Action validation logic
│   ├── tools.py            # MCP tool implementations
│   └── mock_agent.py       # Mock agent for testing
├── tests/
│   ├── test_server.py
│   ├── test_validators.py
│   ├── test_scenarios.py
│   ├── test_tools.py
│   └── test_mock_agent.py
├── docker/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── .dockerignore
├── examples/
│   └── example_usage.py
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
└── README.md
```

### Code Quality

The project follows these best practices:

- **Type Hints**: All functions have complete type annotations
- **Documentation**: Docstrings on all classes and functions
- **Testing**: 75%+ code coverage with comprehensive tests
- **Formatting**: Black code formatter (line length: 100)
- **Linting**: Ruff for fast Python linting
- **Type Checking**: MyPy for static type checking

Run code quality checks:

```bash
# Format code
black src/ tests/ examples/

# Lint code
ruff check src/ tests/ examples/

# Type check
mypy src/
```

### Adding New Tools

1. Define the tool function in `src/tools.py`:
```python
async def my_new_tool(param1: str, param2: int) -> dict[str, Any]:
    """Tool description."""
    # Implementation
    return ToolResult(...).model_dump()
```

2. Add input schema:
```python
class MyNewToolInput(BaseModel):
    param1: str = Field(..., description="Description")
    param2: int = Field(..., description="Description")
```

3. Register in `src/server.py`:
```python
@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        # ... existing tools
        Tool(
            name="my_new_tool",
            description="Tool description",
            inputSchema=MyNewToolInput.model_json_schema(),
        ),
    ]
```

4. Add to tool registry in `src/tools.py`:
```python
TOOLS = {
    # ... existing tools
    "my_new_tool": my_new_tool,
}
```

### Adding New Scenarios

1. Define the scenario in `src/scenarios.py`:
```python
SCENARIO_MY_TEST = Scenario(
    id="my_test_scenario",
    name="My Test Scenario",
    description="What the agent should do",
    expected_actions=[...],
    success_criteria={...},
    timeout=30,
    difficulty="medium",
    tags=["category"],
)
```

2. Add to `ALL_SCENARIOS` list

3. Write tests in `tests/test_scenarios.py`

## Contributing

Contributions are welcome! This project demonstrates best practices and clean code architecture.

### Guidelines

1. Write tests for all new features
2. Maintain or improve code coverage
3. Follow existing code style (Black formatter)
4. Add type hints to all functions
5. Write clear docstrings
6. Update README for new features

### Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linters
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Acknowledgments

- Built with [Anthropic MCP SDK](https://github.com/modelcontextprotocol/python-sdk)
- Uses [FastAPI](https://fastapi.tiangolo.com/) for potential HTTP endpoints
- Testing with [pytest](https://pytest.org/)

## Contact

For questions or feedback about this project, please open an issue on GitHub.

---

**Built with ❤️ as a portfolio project demonstrating MCP server development expertise**
