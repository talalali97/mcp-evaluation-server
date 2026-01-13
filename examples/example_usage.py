"""
Example usage of the MCP Evaluation Server.

This script demonstrates:
1. Loading test scenarios
2. Running a mock agent against scenarios
3. Validating results
4. Generating reports
"""

import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.mock_agent import MockAgent, run_all_scenarios, print_summary
from src.scenarios import (
    ALL_SCENARIOS,
    SCENARIO_FILE_CREATION,
    SCENARIO_FILE_WORKFLOW,
    SCENARIO_API_WORKFLOW,
    get_scenarios_by_difficulty,
)
from src.validators import ActionValidator


async def run_single_scenario_example() -> None:
    """Example: Run a single scenario."""
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Running a Single Scenario")
    print("=" * 80)

    # Create a mock agent
    agent = MockAgent(delay_between_actions=0.1)

    # Run the basic file creation scenario
    print(f"\nRunning scenario: {SCENARIO_FILE_CREATION.name}")
    print(f"Description: {SCENARIO_FILE_CREATION.description}")

    result = await agent.run_scenario(SCENARIO_FILE_CREATION)

    # Print results
    print(f"\nResult: {'[PASS]' if result.passed else '[FAIL]'}")
    print(f"Score: {result.score:.1f}%")
    print(f"Actions: {result.successful_actions}/{result.total_actions} succeeded")
    print(f"Execution Time: {result.execution_time:.3f}s")

    if result.details:
        print("\nDetails:")
        for detail in result.details:
            print(f"  - {detail}")

    if result.failures:
        print("\nFailures:")
        for failure in result.failures:
            print(f"  - {failure}")


async def run_multiple_scenarios_example() -> None:
    """Example: Run multiple scenarios."""
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Running Multiple Scenarios")
    print("=" * 80)

    # Create a mock agent
    agent = MockAgent(delay_between_actions=0.05)

    # Select first 3 scenarios
    scenarios = ALL_SCENARIOS[:3]

    print(f"\nRunning {len(scenarios)} scenarios:")
    for i, scenario in enumerate(scenarios, 1):
        print(f"  {i}. {scenario.name} ({scenario.difficulty})")

    # Run all scenarios
    results = await run_all_scenarios(scenarios, agent)

    # Print summary
    print_summary(results)


async def run_scenarios_by_difficulty_example() -> None:
    """Example: Run scenarios filtered by difficulty."""
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Running Scenarios by Difficulty")
    print("=" * 80)

    # Get all easy scenarios
    easy_scenarios = get_scenarios_by_difficulty("easy")

    print(f"\nFound {len(easy_scenarios)} easy scenario(s):")
    for scenario in easy_scenarios:
        print(f"  - {scenario.name}")

    # Run easy scenarios
    agent = MockAgent(delay_between_actions=0.05)
    results = await run_all_scenarios(easy_scenarios, agent)

    # Calculate statistics
    passed = sum(1 for r in results if r.passed)
    avg_score = sum(r.score for r in results) / len(results) if results else 0

    print(f"\nResults:")
    print(f"  Passed: {passed}/{len(results)}")
    print(f"  Average Score: {avg_score:.1f}%")


async def demonstrate_action_history_example() -> None:
    """Example: Access action history."""
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Accessing Action History")
    print("=" * 80)

    agent = MockAgent(delay_between_actions=0.05)

    # Run a scenario
    print(f"\nRunning: {SCENARIO_FILE_WORKFLOW.name}")
    await agent.run_scenario(SCENARIO_FILE_WORKFLOW)

    # Access action history
    history = agent.get_action_history()

    print(f"\nAction History ({len(history)} actions):")
    for i, action in enumerate(history, 1):
        status = "[OK]" if action.success else "[FAIL]"
        print(f"  {i}. {status} {action.tool}({action.params})")
        print(f"     Duration: {action.duration:.3f}s")


async def compare_expected_vs_random_example() -> None:
    """Example: Compare expected actions vs random actions."""
    print("\n" + "=" * 80)
    print("EXAMPLE 5: Expected Actions vs Random Actions")
    print("=" * 80)

    scenario = SCENARIO_API_WORKFLOW

    # Run with expected actions
    agent_expected = MockAgent(delay_between_actions=0.0)
    result_expected = await agent_expected.run_scenario(scenario, execute_expected=True)

    # Run with random actions
    agent_random = MockAgent(delay_between_actions=0.0)
    result_random = await agent_random.run_scenario(scenario, execute_expected=False)

    print(f"\nScenario: {scenario.name}")
    print("\nExpected Actions:")
    print(f"  Passed: {result_expected.passed}")
    print(f"  Score: {result_expected.score:.1f}%")
    print(f"  Actions: {result_expected.total_actions}")

    print("\nRandom Actions:")
    print(f"  Passed: {result_random.passed}")
    print(f"  Score: {result_random.score:.1f}%")
    print(f"  Actions: {result_random.total_actions}")


async def run_all_examples() -> None:
    """Run all examples."""
    print("\n" + "=" * 80)
    print("MCP EVALUATION SERVER - EXAMPLE USAGE")
    print("=" * 80)

    await run_single_scenario_example()
    await run_multiple_scenarios_example()
    await run_scenarios_by_difficulty_example()
    await demonstrate_action_history_example()
    await compare_expected_vs_random_example()

    print("\n" + "=" * 80)
    print("All examples completed!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(run_all_examples())
