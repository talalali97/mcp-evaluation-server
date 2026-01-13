"""Tests for validation logic."""

import pytest
from datetime import datetime

from src.validators import ActionValidator, ActionRecord, create_action_record
from src.scenarios import SCENARIO_FILE_CREATION, SCENARIO_FILE_WORKFLOW


@pytest.fixture
def validator() -> ActionValidator:
    """Create a validator instance."""
    return ActionValidator()


@pytest.fixture
def sample_actions() -> list[ActionRecord]:
    """Create sample action records."""
    return [
        create_action_record(
            tool="create_file",
            params={"name": "test.txt", "content": "Hello World"},
            result={
                "success": True,
                "action": "create_file",
                "details": {"filename": "test.txt", "size": 11},
            },
            duration=0.05,
        ),
        create_action_record(
            tool="read_file",
            params={"name": "test.txt"},
            result={
                "success": True,
                "action": "read_file",
                "details": {"filename": "test.txt", "content": "Hello World"},
            },
            duration=0.03,
        ),
    ]


def test_create_action_record() -> None:
    """Test creating action records."""
    record = create_action_record(
        tool="test_tool",
        params={"param1": "value1"},
        result={"success": True},
        duration=0.5,
    )

    assert record.tool == "test_tool"
    assert record.params == {"param1": "value1"}
    assert record.success is True
    assert record.duration == 0.5
    assert isinstance(record.timestamp, datetime)


def test_validate_simple_scenario(
    validator: ActionValidator, sample_actions: list[ActionRecord]
) -> None:
    """Test validating a simple successful scenario."""
    # Use only the first action for file creation scenario
    actions = [sample_actions[0]]

    result = validator.validate(SCENARIO_FILE_CREATION, actions)

    assert result.scenario_id == "file_creation_basic"
    assert result.passed is True
    assert result.score >= 70.0
    assert result.total_actions == 1
    assert result.successful_actions == 1
    assert result.failed_actions == 0


def test_validate_multi_step_workflow(validator: ActionValidator) -> None:
    """Test validating a multi-step workflow."""
    actions = [
        create_action_record(
            tool="create_file",
            params={"name": "data.txt", "content": "Initial data"},
            result={"success": True, "action": "create_file", "details": {}},
            duration=0.05,
        ),
        create_action_record(
            tool="read_file",
            params={"name": "data.txt"},
            result={
                "success": True,
                "action": "read_file",
                "details": {"content": "Initial data"},
            },
            duration=0.03,
        ),
        create_action_record(
            tool="store_data",
            params={"key": "file_content", "value": "Initial data"},
            result={"success": True, "action": "store_data", "details": {}},
            duration=0.02,
        ),
    ]

    result = validator.validate(SCENARIO_FILE_WORKFLOW, actions)

    assert result.passed is True
    assert result.total_actions == 3
    assert result.successful_actions == 3
    assert result.score >= 70.0


def test_validate_action_sequence(validator: ActionValidator) -> None:
    """Test action sequence validation."""
    actions = [
        create_action_record(
            tool="create_file",
            params={},
            result={"success": True, "action": "create_file"},
        ),
        create_action_record(
            tool="read_file",
            params={},
            result={"success": True, "action": "read_file"},
        ),
        create_action_record(
            tool="store_data",
            params={},
            result={"success": True, "action": "store_data"},
        ),
    ]

    details: list[str] = []
    failures: list[str] = []

    result = validator.validate_action_sequence(
        SCENARIO_FILE_WORKFLOW, actions, details, failures
    )

    assert result is True
    assert len(failures) == 0


def test_validate_action_sequence_wrong_order(validator: ActionValidator) -> None:
    """Test action sequence validation with wrong order."""
    actions = [
        create_action_record(
            tool="read_file",
            params={},
            result={"success": True, "action": "read_file"},
        ),
        create_action_record(
            tool="create_file",
            params={},
            result={"success": True, "action": "create_file"},
        ),
    ]

    details: list[str] = []
    failures: list[str] = []

    result = validator.validate_action_sequence(
        SCENARIO_FILE_WORKFLOW, actions, details, failures
    )

    assert result is False
    assert len(failures) > 0


def test_validate_tool_params(validator: ActionValidator) -> None:
    """Test tool parameter validation."""
    actions = [
        create_action_record(
            tool="create_file",
            params={},
            result={"success": True, "action": "create_file"},
        ),
    ]

    details: list[str] = []
    failures: list[str] = []

    result = validator.validate_tool_params(
        SCENARIO_FILE_CREATION, actions, details, failures
    )

    assert result is True


def test_validate_tool_params_missing_tools(validator: ActionValidator) -> None:
    """Test tool parameter validation with missing tools."""
    actions = [
        create_action_record(
            tool="read_file",
            params={},
            result={"success": True, "action": "read_file"},
        ),
    ]

    details: list[str] = []
    failures: list[str] = []

    result = validator.validate_tool_params(
        SCENARIO_FILE_CREATION, actions, details, failures
    )

    assert result is False
    assert len(failures) > 0


def test_validate_timing_within_limit(validator: ActionValidator) -> None:
    """Test timing validation within limit."""
    details: list[str] = []
    failures: list[str] = []

    result = validator.validate_timing(
        SCENARIO_FILE_CREATION, execution_time=5.0, details=details, failures=failures
    )

    assert result is True
    assert len(failures) == 0


def test_validate_timing_exceeds_limit(validator: ActionValidator) -> None:
    """Test timing validation exceeding limit."""
    details: list[str] = []
    failures: list[str] = []

    result = validator.validate_timing(
        SCENARIO_FILE_CREATION, execution_time=100.0, details=details, failures=failures
    )

    assert result is False
    assert len(failures) > 0


def test_validate_outputs_sufficient_actions(validator: ActionValidator) -> None:
    """Test output validation with sufficient actions."""
    actions = [
        create_action_record(
            tool="create_file",
            params={},
            result={"success": True, "action": "create_file"},
        ),
    ]

    details: list[str] = []
    failures: list[str] = []

    result = validator.validate_outputs(
        SCENARIO_FILE_CREATION, actions, details, failures
    )

    assert result is True


def test_validate_outputs_insufficient_actions(validator: ActionValidator) -> None:
    """Test output validation with insufficient actions."""
    actions: list[ActionRecord] = []

    details: list[str] = []
    failures: list[str] = []

    result = validator.validate_outputs(
        SCENARIO_FILE_WORKFLOW, actions, details, failures
    )

    assert result is False
    assert len(failures) > 0


def test_validate_failed_actions(validator: ActionValidator) -> None:
    """Test validation with failed actions."""
    actions = [
        create_action_record(
            tool="create_file",
            params={"name": "test.txt"},
            result={"success": False, "action": "create_file", "error": "Failed"},
            duration=0.05,
        ),
    ]

    result = validator.validate(SCENARIO_FILE_CREATION, actions)

    assert result.passed is False
    assert result.failed_actions == 1
    assert result.successful_actions == 0
