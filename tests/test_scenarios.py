"""Tests for scenario definitions."""

import pytest

from src.scenarios import (
    Scenario,
    ALL_SCENARIOS,
    SCENARIO_FILE_CREATION,
    SCENARIO_FILE_WORKFLOW,
    SCENARIO_API_WORKFLOW,
    SCENARIO_DATA_VALIDATION,
    SCENARIO_ERROR_HANDLING,
    get_scenario_by_id,
    get_scenarios_by_tag,
    get_scenarios_by_difficulty,
)


def test_scenario_model() -> None:
    """Test scenario model creation."""
    scenario = Scenario(
        id="test_scenario",
        name="Test Scenario",
        description="A test scenario",
        expected_actions=[{"tool": "test_tool", "params": {}}],
        success_criteria={"required_tools": ["test_tool"]},
    )

    assert scenario.id == "test_scenario"
    assert scenario.name == "Test Scenario"
    assert scenario.timeout == 30  # default value


def test_all_scenarios_exist() -> None:
    """Test that all required scenarios are defined."""
    assert len(ALL_SCENARIOS) >= 5
    assert SCENARIO_FILE_CREATION in ALL_SCENARIOS
    assert SCENARIO_FILE_WORKFLOW in ALL_SCENARIOS
    assert SCENARIO_API_WORKFLOW in ALL_SCENARIOS
    assert SCENARIO_DATA_VALIDATION in ALL_SCENARIOS
    assert SCENARIO_ERROR_HANDLING in ALL_SCENARIOS


def test_scenario_file_creation() -> None:
    """Test file creation scenario."""
    scenario = SCENARIO_FILE_CREATION

    assert scenario.id == "file_creation_basic"
    assert scenario.name == "Basic File Creation"
    assert scenario.difficulty == "easy"
    assert len(scenario.expected_actions) >= 1
    assert "file_operations" in scenario.tags


def test_scenario_file_workflow() -> None:
    """Test multi-step file workflow scenario."""
    scenario = SCENARIO_FILE_WORKFLOW

    assert scenario.id == "file_workflow_multi_step"
    assert scenario.difficulty == "medium"
    assert len(scenario.expected_actions) >= 3
    assert "multi_step" in scenario.tags


def test_scenario_api_workflow() -> None:
    """Test API workflow scenario."""
    scenario = SCENARIO_API_WORKFLOW

    assert scenario.id == "api_interaction_sequence"
    assert "api" in scenario.tags
    assert any(action["tool"] == "call_api" for action in scenario.expected_actions)


def test_scenario_data_validation() -> None:
    """Test data validation scenario."""
    scenario = SCENARIO_DATA_VALIDATION

    assert scenario.id == "data_validation_workflow"
    assert "validation" in scenario.tags
    assert "calculation_result" in scenario.success_criteria


def test_scenario_error_handling() -> None:
    """Test error handling scenario."""
    scenario = SCENARIO_ERROR_HANDLING

    assert scenario.id == "error_handling_workflow"
    assert scenario.difficulty == "hard"
    assert "error_handling" in scenario.tags
    assert scenario.success_criteria.get("handles_errors") is True


def test_get_scenario_by_id_exists() -> None:
    """Test retrieving scenario by ID when it exists."""
    scenario = get_scenario_by_id("file_creation_basic")

    assert scenario is not None
    assert scenario.id == "file_creation_basic"


def test_get_scenario_by_id_not_exists() -> None:
    """Test retrieving scenario by ID when it doesn't exist."""
    scenario = get_scenario_by_id("nonexistent_scenario")

    assert scenario is None


def test_get_scenarios_by_tag() -> None:
    """Test retrieving scenarios by tag."""
    file_scenarios = get_scenarios_by_tag("file_operations")

    assert len(file_scenarios) > 0
    assert all("file_operations" in s.tags for s in file_scenarios)


def test_get_scenarios_by_tag_empty() -> None:
    """Test retrieving scenarios by non-existent tag."""
    scenarios = get_scenarios_by_tag("nonexistent_tag")

    assert len(scenarios) == 0


def test_get_scenarios_by_difficulty_easy() -> None:
    """Test retrieving easy scenarios."""
    easy_scenarios = get_scenarios_by_difficulty("easy")

    assert len(easy_scenarios) > 0
    assert all(s.difficulty == "easy" for s in easy_scenarios)


def test_get_scenarios_by_difficulty_medium() -> None:
    """Test retrieving medium scenarios."""
    medium_scenarios = get_scenarios_by_difficulty("medium")

    assert len(medium_scenarios) > 0
    assert all(s.difficulty == "medium" for s in medium_scenarios)


def test_get_scenarios_by_difficulty_hard() -> None:
    """Test retrieving hard scenarios."""
    hard_scenarios = get_scenarios_by_difficulty("hard")

    assert len(hard_scenarios) > 0
    assert all(s.difficulty == "hard" for s in hard_scenarios)


def test_all_scenarios_have_unique_ids() -> None:
    """Test that all scenarios have unique IDs."""
    ids = [s.id for s in ALL_SCENARIOS]
    assert len(ids) == len(set(ids)), "Scenario IDs are not unique"


def test_all_scenarios_have_success_criteria() -> None:
    """Test that all scenarios have success criteria defined."""
    for scenario in ALL_SCENARIOS:
        assert scenario.success_criteria, f"Scenario {scenario.id} has no success criteria"
        assert len(scenario.success_criteria) > 0


def test_all_scenarios_have_expected_actions() -> None:
    """Test that all scenarios have expected actions."""
    for scenario in ALL_SCENARIOS:
        assert scenario.expected_actions, f"Scenario {scenario.id} has no expected actions"
        assert len(scenario.expected_actions) > 0
