"""Tests for mock agent."""

import pytest

from src.mock_agent import MockAgent, run_all_scenarios
from src.scenarios import SCENARIO_FILE_CREATION, SCENARIO_FILE_WORKFLOW, ALL_SCENARIOS


@pytest.fixture
def agent() -> MockAgent:
    """Create a mock agent instance."""
    return MockAgent(delay_between_actions=0.0)  # No delay for faster tests


@pytest.mark.asyncio
async def test_mock_agent_initialization() -> None:
    """Test mock agent initialization."""
    agent = MockAgent(delay_between_actions=0.5, simulate_failures=True)

    assert agent.delay_between_actions == 0.5
    assert agent.simulate_failures is True
    assert len(agent.action_history) == 0


@pytest.mark.asyncio
async def test_run_simple_scenario(agent: MockAgent) -> None:
    """Test running a simple scenario."""
    result = await agent.run_scenario(SCENARIO_FILE_CREATION)

    assert result is not None
    assert result.scenario_id == "file_creation_basic"
    assert result.total_actions >= 1
    assert len(agent.action_history) >= 1


@pytest.mark.asyncio
async def test_run_multi_step_scenario(agent: MockAgent) -> None:
    """Test running a multi-step scenario."""
    result = await agent.run_scenario(SCENARIO_FILE_WORKFLOW)

    assert result is not None
    assert result.scenario_id == "file_workflow_multi_step"
    assert result.total_actions >= 3


@pytest.mark.asyncio
async def test_action_history_tracking(agent: MockAgent) -> None:
    """Test that action history is tracked correctly."""
    await agent.run_scenario(SCENARIO_FILE_CREATION)

    history = agent.get_action_history()
    assert len(history) > 0
    assert all(hasattr(record, "tool") for record in history)
    assert all(hasattr(record, "params") for record in history)
    assert all(hasattr(record, "result") for record in history)


@pytest.mark.asyncio
async def test_clear_history(agent: MockAgent) -> None:
    """Test clearing action history."""
    await agent.run_scenario(SCENARIO_FILE_CREATION)
    assert len(agent.action_history) > 0

    agent.clear_history()
    assert len(agent.action_history) == 0


@pytest.mark.asyncio
async def test_run_scenario_with_expected_actions(agent: MockAgent) -> None:
    """Test running scenario with expected actions."""
    result = await agent.run_scenario(SCENARIO_FILE_CREATION, execute_expected=True)

    assert result.passed is True
    assert result.score >= 70.0


@pytest.mark.asyncio
async def test_run_scenario_with_random_actions(agent: MockAgent) -> None:
    """Test running scenario with random actions."""
    result = await agent.run_scenario(SCENARIO_FILE_CREATION, execute_expected=False)

    # Random actions likely won't match expected scenario
    assert result.total_actions > 0


@pytest.mark.asyncio
async def test_run_all_scenarios_function() -> None:
    """Test running all scenarios function."""
    # Just run first 2 scenarios for faster testing
    scenarios = ALL_SCENARIOS[:2]
    results = await run_all_scenarios(scenarios)

    assert len(results) == len(scenarios)
    assert all(r.scenario_id in [s.id for s in scenarios] for r in results)


@pytest.mark.asyncio
async def test_successful_actions_count(agent: MockAgent) -> None:
    """Test counting successful actions."""
    result = await agent.run_scenario(SCENARIO_FILE_CREATION)

    # When executing expected actions, most should succeed
    assert result.successful_actions > 0


@pytest.mark.asyncio
async def test_execution_time_tracking(agent: MockAgent) -> None:
    """Test that execution time is tracked."""
    result = await agent.run_scenario(SCENARIO_FILE_CREATION)

    assert result.execution_time >= 0.0
    assert result.execution_time < 100.0  # Should be reasonably fast


@pytest.mark.asyncio
async def test_multiple_scenarios_sequential(agent: MockAgent) -> None:
    """Test running multiple scenarios sequentially."""
    result1 = await agent.run_scenario(SCENARIO_FILE_CREATION)
    agent.clear_history()
    result2 = await agent.run_scenario(SCENARIO_FILE_WORKFLOW)

    assert result1.scenario_id != result2.scenario_id
    assert result1.passed or result2.passed  # At least one should pass
