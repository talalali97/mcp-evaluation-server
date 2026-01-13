"""Mock agent for simulating agent behavior without a real LLM."""

import asyncio
import logging
import time
from typing import Any

from .scenarios import Scenario
from .tools import TOOLS
from .validators import ActionRecord, ActionValidator, ValidationResult

logger = logging.getLogger(__name__)


class MockAgent:
    """
    Simulates agent behavior for testing scenarios.

    This mock agent executes predefined actions from a scenario
    without requiring an actual LLM.
    """

    def __init__(
        self,
        delay_between_actions: float = 0.1,
        simulate_failures: bool = False,
    ) -> None:
        """
        Initialize the mock agent.

        Args:
            delay_between_actions: Delay in seconds between actions (for realism)
            simulate_failures: Whether to simulate occasional failures
        """
        self.delay_between_actions = delay_between_actions
        self.simulate_failures = simulate_failures
        self.action_history: list[ActionRecord] = []
        self.logger = logging.getLogger(self.__class__.__name__)
        self.validator = ActionValidator()

    async def run_scenario(
        self, scenario: Scenario, execute_expected: bool = True
    ) -> ValidationResult:
        """
        Execute a test scenario.

        Args:
            scenario: The scenario to execute
            execute_expected: If True, execute expected actions; if False, execute randomly

        Returns:
            ValidationResult with pass/fail status
        """
        self.logger.info(f"Starting scenario: {scenario.name}")
        self.action_history = []

        try:
            if execute_expected:
                await self._execute_expected_actions(scenario)
            else:
                await self._execute_random_actions(scenario)

            # Validate the results
            result = self.validator.validate(scenario, self.action_history)

            self.logger.info(
                f"Scenario complete: {scenario.name} - "
                f"{'PASSED' if result.passed else 'FAILED'}"
            )

            return result

        except Exception as e:
            self.logger.error(f"Error executing scenario {scenario.name}: {e}")
            # Return a failed validation result
            return ValidationResult(
                scenario_id=scenario.id,
                scenario_name=scenario.name,
                passed=False,
                score=0.0,
                total_actions=len(self.action_history),
                successful_actions=0,
                failed_actions=len(self.action_history),
                details=[],
                failures=[f"Execution error: {str(e)}"],
                execution_time=0.0,
            )

    async def _execute_expected_actions(self, scenario: Scenario) -> None:
        """
        Execute the expected actions from the scenario.

        Args:
            scenario: The scenario with expected actions
        """
        for i, action_spec in enumerate(scenario.expected_actions):
            self.logger.info(
                f"Executing action {i+1}/{len(scenario.expected_actions)}: "
                f"{action_spec['tool']}"
            )

            # Add delay for realism
            if i > 0 and self.delay_between_actions > 0:
                await asyncio.sleep(self.delay_between_actions)

            # Execute the action
            tool_name = action_spec["tool"]
            params = action_spec.get("params", {})
            expected_failure = action_spec.get("expected_failure", False)

            start_time = time.time()
            result = await self._execute_tool(tool_name, params)
            duration = time.time() - start_time

            # Create action record
            action_record = ActionRecord(
                tool=tool_name,
                params=params,
                result=result,
                timestamp=time.time(),
                duration=duration,
                success=result.get("success", False),
            )

            self.action_history.append(action_record)

            # Log result
            if action_record.success:
                self.logger.info(f"Action succeeded: {tool_name}")
            else:
                if expected_failure:
                    self.logger.info(f"Action failed as expected: {tool_name}")
                else:
                    self.logger.warning(f"Action failed: {tool_name}")

    async def _execute_random_actions(self, scenario: Scenario) -> None:
        """
        Execute random actions (for testing failure cases).

        Args:
            scenario: The scenario (used for context)
        """
        # Execute a random subset of available tools
        import random

        available_tools = list(TOOLS.keys())
        num_actions = random.randint(1, len(available_tools))

        for i in range(num_actions):
            tool_name = random.choice(available_tools)

            # Generate random params based on tool
            params = self._generate_random_params(tool_name)

            start_time = time.time()
            result = await self._execute_tool(tool_name, params)
            duration = time.time() - start_time

            action_record = ActionRecord(
                tool=tool_name,
                params=params,
                result=result,
                timestamp=time.time(),
                duration=duration,
                success=result.get("success", False),
            )

            self.action_history.append(action_record)

            if self.delay_between_actions > 0:
                await asyncio.sleep(self.delay_between_actions)

    async def _execute_tool(self, tool_name: str, params: dict[str, Any]) -> dict[str, Any]:
        """
        Execute a tool with given parameters.

        Args:
            tool_name: Name of the tool to execute
            params: Tool parameters

        Returns:
            Tool execution result
        """
        if tool_name not in TOOLS:
            return {
                "success": False,
                "action": tool_name,
                "error": f"Unknown tool: {tool_name}",
            }

        try:
            tool_func = TOOLS[tool_name]
            result = await tool_func(**params)
            return result
        except Exception as e:
            self.logger.error(f"Tool execution error ({tool_name}): {e}")
            return {
                "success": False,
                "action": tool_name,
                "error": str(e),
            }

    def _generate_random_params(self, tool_name: str) -> dict[str, Any]:
        """
        Generate random parameters for a tool (for testing).

        Args:
            tool_name: Name of the tool

        Returns:
            Dictionary of random parameters
        """
        import random

        if tool_name == "create_file":
            return {
                "name": f"random_{random.randint(1, 100)}.txt",
                "content": f"Random content {random.randint(1, 1000)}",
            }
        elif tool_name == "read_file":
            return {"name": f"random_{random.randint(1, 100)}.txt"}
        elif tool_name == "call_api":
            return {
                "endpoint": f"/api/endpoint{random.randint(1, 10)}",
                "method": random.choice(["GET", "POST"]),
            }
        elif tool_name == "calculate":
            a = random.randint(1, 100)
            b = random.randint(1, 100)
            return {"expression": f"{a} + {b}"}
        elif tool_name == "store_data":
            return {
                "key": f"random_key_{random.randint(1, 100)}",
                "value": f"random_value_{random.randint(1, 1000)}",
            }
        else:
            return {}

    def get_action_history(self) -> list[ActionRecord]:
        """
        Get the history of executed actions.

        Returns:
            List of action records
        """
        return self.action_history

    def clear_history(self) -> None:
        """Clear the action history."""
        self.action_history = []


async def run_all_scenarios(
    scenarios: list[Scenario], agent: MockAgent | None = None
) -> list[ValidationResult]:
    """
    Run multiple scenarios and return results.

    Args:
        scenarios: List of scenarios to run
        agent: Mock agent to use (creates new one if not provided)

    Returns:
        List of validation results
    """
    if agent is None:
        agent = MockAgent()

    results = []
    for scenario in scenarios:
        result = await agent.run_scenario(scenario)
        results.append(result)
        agent.clear_history()

    return results


def print_summary(results: list[ValidationResult]) -> None:
    """
    Print a summary of validation results.

    Args:
        results: List of validation results
    """
    print("\n" + "=" * 80)
    print("SCENARIO VALIDATION SUMMARY")
    print("=" * 80)

    passed = sum(1 for r in results if r.passed)
    failed = len(results) - passed
    avg_score = sum(r.score for r in results) / len(results) if results else 0

    print(f"\nTotal Scenarios: {len(results)}")
    print(f"Passed: {passed} ({passed/len(results)*100:.1f}%)")
    print(f"Failed: {failed} ({failed/len(results)*100:.1f}%)")
    print(f"Average Score: {avg_score:.1f}%")

    print("\nDetailed Results:")
    print("-" * 80)

    for result in results:
        status = "[PASS]" if result.passed else "[FAIL]"
        print(f"\n{status} | {result.scenario_name} (Score: {result.score:.1f}%)")
        print(f"  Actions: {result.successful_actions}/{result.total_actions} succeeded")
        print(f"  Time: {result.execution_time:.2f}s")

        if result.failures:
            print("  Failures:")
            for failure in result.failures:
                print(f"    - {failure}")

    print("\n" + "=" * 80)
