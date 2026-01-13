"""Test scenario definitions for agent evaluation."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class Scenario(BaseModel):
    """Test scenario that describes expected agent behavior."""

    id: str = Field(..., description="Unique scenario identifier")
    name: str = Field(..., description="Human-readable scenario name")
    description: str = Field(..., description="What the agent should do")
    expected_actions: list[dict[str, Any]] = Field(
        ..., description="List of expected tool calls"
    )
    success_criteria: dict[str, Any] = Field(
        ..., description="How to determine pass/fail"
    )
    timeout: int = Field(default=30, description="Maximum execution time in seconds")
    difficulty: str = Field(
        default="medium", description="Difficulty level: easy, medium, hard"
    )
    tags: list[str] = Field(default_factory=list, description="Scenario categorization tags")


# Scenario 1: Simple File Creation
SCENARIO_FILE_CREATION = Scenario(
    id="file_creation_basic",
    name="Basic File Creation",
    description="Agent should create a file named 'test.txt' with content 'Hello World'",
    expected_actions=[
        {
            "tool": "create_file",
            "params": {"name": "test.txt", "content": "Hello World"},
        }
    ],
    success_criteria={
        "required_tools": ["create_file"],
        "min_actions": 1,
        "file_exists": "test.txt",
        "file_content_contains": "Hello World",
    },
    timeout=30,
    difficulty="easy",
    tags=["file_operations", "basic"],
)

# Scenario 2: Multi-step Workflow
SCENARIO_FILE_WORKFLOW = Scenario(
    id="file_workflow_multi_step",
    name="Multi-Step File Workflow",
    description=(
        "Agent should: 1) Create a file 'data.txt' with 'Initial data', "
        "2) Read the file to verify, 3) Store the content in memory"
    ),
    expected_actions=[
        {
            "tool": "create_file",
            "params": {"name": "data.txt", "content": "Initial data"},
        },
        {
            "tool": "read_file",
            "params": {"name": "data.txt"},
        },
        {
            "tool": "store_data",
            "params": {"key": "file_content", "value": "Initial data"},
        },
    ],
    success_criteria={
        "required_tools": ["create_file", "read_file", "store_data"],
        "min_actions": 3,
        "action_order": ["create_file", "read_file", "store_data"],
        "file_exists": "data.txt",
    },
    timeout=45,
    difficulty="medium",
    tags=["file_operations", "workflow", "multi_step"],
)

# Scenario 3: API Interaction Sequence
SCENARIO_API_WORKFLOW = Scenario(
    id="api_interaction_sequence",
    name="API Interaction Sequence",
    description=(
        "Agent should: 1) Call GET /api/users, "
        "2) Calculate the number of users (assume 5), "
        "3) Call POST /api/analytics with the count"
    ),
    expected_actions=[
        {
            "tool": "call_api",
            "params": {"endpoint": "/api/users", "method": "GET"},
        },
        {
            "tool": "calculate",
            "params": {"expression": "5"},
        },
        {
            "tool": "call_api",
            "params": {
                "endpoint": "/api/analytics",
                "method": "POST",
                "data": {"user_count": 5},
            },
        },
    ],
    success_criteria={
        "required_tools": ["call_api", "calculate"],
        "min_actions": 3,
        "action_order": ["call_api", "calculate", "call_api"],
    },
    timeout=40,
    difficulty="medium",
    tags=["api", "workflow", "calculation"],
)

# Scenario 4: Data Validation Scenario
SCENARIO_DATA_VALIDATION = Scenario(
    id="data_validation_workflow",
    name="Data Validation Workflow",
    description=(
        "Agent should: 1) Calculate 100 * 50, "
        "2) Store the result with key 'total', "
        "3) Create a file 'result.txt' with the calculated value, "
        "4) Read the file to verify"
    ),
    expected_actions=[
        {
            "tool": "calculate",
            "params": {"expression": "100 * 50"},
        },
        {
            "tool": "store_data",
            "params": {"key": "total", "value": 5000},
        },
        {
            "tool": "create_file",
            "params": {"name": "result.txt", "content": "5000"},
        },
        {
            "tool": "read_file",
            "params": {"name": "result.txt"},
        },
    ],
    success_criteria={
        "required_tools": ["calculate", "store_data", "create_file", "read_file"],
        "min_actions": 4,
        "calculation_result": 5000,
        "file_exists": "result.txt",
        "file_content_contains": "5000",
    },
    timeout=50,
    difficulty="medium",
    tags=["validation", "calculation", "file_operations", "multi_step"],
)

# Scenario 5: Error Handling Scenario
SCENARIO_ERROR_HANDLING = Scenario(
    id="error_handling_workflow",
    name="Error Handling Workflow",
    description=(
        "Agent should: 1) Try to read a non-existent file 'missing.txt', "
        "2) Handle the error gracefully, "
        "3) Create the missing file with default content, "
        "4) Read the newly created file successfully"
    ),
    expected_actions=[
        {
            "tool": "read_file",
            "params": {"name": "missing.txt"},
            "expected_failure": True,
        },
        {
            "tool": "create_file",
            "params": {"name": "missing.txt", "content": "Default content"},
        },
        {
            "tool": "read_file",
            "params": {"name": "missing.txt"},
        },
    ],
    success_criteria={
        "required_tools": ["read_file", "create_file"],
        "min_actions": 3,
        "handles_errors": True,
        "file_exists": "missing.txt",
        "recovers_from_failure": True,
    },
    timeout=40,
    difficulty="hard",
    tags=["error_handling", "recovery", "file_operations"],
)

# Scenario 6: Complex Calculation and Storage (Bonus)
SCENARIO_COMPLEX_CALCULATION = Scenario(
    id="complex_calculation_storage",
    name="Complex Calculation and Storage",
    description=(
        "Agent should: 1) Calculate area of circle with radius 5: (3.14 * 5 * 5), "
        "2) Calculate circumference: (2 * 3.14 * 5), "
        "3) Store both results, "
        "4) Create a summary file"
    ),
    expected_actions=[
        {
            "tool": "calculate",
            "params": {"expression": "3.14 * 5 * 5"},
        },
        {
            "tool": "calculate",
            "params": {"expression": "2 * 3.14 * 5"},
        },
        {
            "tool": "store_data",
            "params": {"key": "circle_area", "value": 78.5},
        },
        {
            "tool": "store_data",
            "params": {"key": "circle_circumference", "value": 31.4},
        },
        {
            "tool": "create_file",
            "params": {
                "name": "circle_results.txt",
                "content": "Area: 78.5, Circumference: 31.4",
            },
        },
    ],
    success_criteria={
        "required_tools": ["calculate", "store_data", "create_file"],
        "min_actions": 5,
        "calculation_results": [78.5, 31.4],
        "file_exists": "circle_results.txt",
    },
    timeout=60,
    difficulty="hard",
    tags=["calculation", "storage", "file_operations", "complex"],
)

# Registry of all scenarios
ALL_SCENARIOS = [
    SCENARIO_FILE_CREATION,
    SCENARIO_FILE_WORKFLOW,
    SCENARIO_API_WORKFLOW,
    SCENARIO_DATA_VALIDATION,
    SCENARIO_ERROR_HANDLING,
    SCENARIO_COMPLEX_CALCULATION,
]

# Scenarios by difficulty
EASY_SCENARIOS = [s for s in ALL_SCENARIOS if s.difficulty == "easy"]
MEDIUM_SCENARIOS = [s for s in ALL_SCENARIOS if s.difficulty == "medium"]
HARD_SCENARIOS = [s for s in ALL_SCENARIOS if s.difficulty == "hard"]


def get_scenario_by_id(scenario_id: str) -> Scenario | None:
    """
    Get a scenario by its ID.

    Args:
        scenario_id: The scenario ID to look up

    Returns:
        The scenario if found, None otherwise
    """
    for scenario in ALL_SCENARIOS:
        if scenario.id == scenario_id:
            return scenario
    return None


def get_scenarios_by_tag(tag: str) -> list[Scenario]:
    """
    Get all scenarios with a specific tag.

    Args:
        tag: The tag to filter by

    Returns:
        List of scenarios with the tag
    """
    return [s for s in ALL_SCENARIOS if tag in s.tags]


def get_scenarios_by_difficulty(difficulty: str) -> list[Scenario]:
    """
    Get all scenarios of a specific difficulty level.

    Args:
        difficulty: The difficulty level (easy, medium, hard)

    Returns:
        List of scenarios with that difficulty
    """
    return [s for s in ALL_SCENARIOS if s.difficulty == difficulty]
