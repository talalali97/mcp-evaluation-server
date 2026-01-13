"""Validation logic for checking agent actions against scenarios."""

import logging
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from .scenarios import Scenario

logger = logging.getLogger(__name__)


class ActionRecord(BaseModel):
    """Record of a single action executed by an agent."""

    tool: str
    params: dict[str, Any]
    result: dict[str, Any]
    timestamp: datetime
    duration: float  # in seconds
    success: bool


class ValidationResult(BaseModel):
    """Result of validating agent actions against a scenario."""

    scenario_id: str
    scenario_name: str
    passed: bool
    score: float = Field(..., ge=0, le=100, description="Score from 0-100")
    total_actions: int
    successful_actions: int
    failed_actions: int
    details: list[str] = Field(default_factory=list, description="Validation details")
    failures: list[str] = Field(default_factory=list, description="What went wrong")
    execution_time: float = Field(..., description="Total execution time in seconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ActionValidator:
    """Validates agent actions against test scenarios."""

    def __init__(self) -> None:
        """Initialize the action validator."""
        self.logger = logging.getLogger(self.__class__.__name__)

    def validate(
        self, scenario: Scenario, actions: list[ActionRecord]
    ) -> ValidationResult:
        """
        Validate agent actions against a scenario.

        Args:
            scenario: The test scenario
            actions: List of actions executed by the agent

        Returns:
            ValidationResult with pass/fail and scoring details
        """
        self.logger.info(f"Validating scenario: {scenario.id}")

        details: list[str] = []
        failures: list[str] = []

        # Calculate execution time
        execution_time = sum(action.duration for action in actions)

        # Count successful and failed actions
        successful_actions = sum(1 for action in actions if action.success)
        failed_actions = len(actions) - successful_actions

        # Validate action sequence
        sequence_valid = self.validate_action_sequence(scenario, actions, details, failures)

        # Validate tool parameters
        params_valid = self.validate_tool_params(scenario, actions, details, failures)

        # Validate outputs
        outputs_valid = self.validate_outputs(scenario, actions, details, failures)

        # Validate timing
        timing_valid = self.validate_timing(scenario, execution_time, details, failures)

        # Validate success criteria
        criteria_valid = self.validate_success_criteria(
            scenario, actions, details, failures
        )

        # Calculate overall score
        checks = [
            sequence_valid,
            params_valid,
            outputs_valid,
            timing_valid,
            criteria_valid,
        ]
        score = (sum(checks) / len(checks)) * 100

        # Determine if passed (need at least 70% score and all critical checks pass)
        passed = score >= 70 and sequence_valid and criteria_valid

        result = ValidationResult(
            scenario_id=scenario.id,
            scenario_name=scenario.name,
            passed=passed,
            score=score,
            total_actions=len(actions),
            successful_actions=successful_actions,
            failed_actions=failed_actions,
            details=details,
            failures=failures,
            execution_time=execution_time,
        )

        self.logger.info(
            f"Validation complete: {scenario.id} - "
            f"Passed: {passed}, Score: {score:.1f}%"
        )

        return result

    def validate_action_sequence(
        self,
        scenario: Scenario,
        actions: list[ActionRecord],
        details: list[str],
        failures: list[str],
    ) -> bool:
        """
        Validate that actions happened in the correct order.

        Args:
            scenario: The test scenario
            actions: List of executed actions
            details: List to append validation details to
            failures: List to append failures to

        Returns:
            True if sequence is valid, False otherwise
        """
        required_order = scenario.success_criteria.get("action_order", [])

        if not required_order:
            details.append("No specific action order required")
            return True

        # Extract tool names from actions
        actual_order = [action.tool for action in actions]

        # Check if the required order is a subsequence of actual order
        required_idx = 0
        for tool in actual_order:
            if required_idx < len(required_order) and tool == required_order[required_idx]:
                required_idx += 1

        if required_idx == len(required_order):
            details.append(f"Action sequence correct: {' → '.join(required_order)}")
            return True
        else:
            failures.append(
                f"Action sequence mismatch. Expected: {required_order}, "
                f"Got: {actual_order}"
            )
            return False

    def validate_tool_params(
        self,
        scenario: Scenario,
        actions: list[ActionRecord],
        details: list[str],
        failures: list[str],
    ) -> bool:
        """
        Validate that tools were called with correct parameters.

        Args:
            scenario: The test scenario
            actions: List of executed actions
            details: List to append validation details to
            failures: List to append failures to

        Returns:
            True if parameters are valid, False otherwise
        """
        required_tools = scenario.success_criteria.get("required_tools", [])

        if not required_tools:
            details.append("No specific tool requirements")
            return True

        # Check that all required tools were used
        used_tools = {action.tool for action in actions}
        missing_tools = set(required_tools) - used_tools

        if missing_tools:
            failures.append(f"Missing required tools: {missing_tools}")
            return False

        details.append(f"All required tools used: {required_tools}")
        return True

    def validate_outputs(
        self,
        scenario: Scenario,
        actions: list[ActionRecord],
        details: list[str],
        failures: list[str],
    ) -> bool:
        """
        Validate that tool outputs match expectations.

        Args:
            scenario: The test scenario
            actions: List of executed actions
            details: List to append validation details to
            failures: List to append failures to

        Returns:
            True if outputs are valid, False otherwise
        """
        all_valid = True

        # Check minimum number of actions
        min_actions = scenario.success_criteria.get("min_actions", 0)
        if len(actions) < min_actions:
            failures.append(
                f"Insufficient actions: expected at least {min_actions}, "
                f"got {len(actions)}"
            )
            all_valid = False
        else:
            details.append(f"Sufficient actions: {len(actions)} >= {min_actions}")

        # Check calculation results if specified
        expected_calc_result = scenario.success_criteria.get("calculation_result")
        if expected_calc_result is not None:
            calc_actions = [a for a in actions if a.tool == "calculate"]
            if calc_actions:
                actual_result = calc_actions[0].result.get("details", {}).get("result")
                if actual_result == expected_calc_result:
                    details.append(f"Calculation result correct: {actual_result}")
                else:
                    failures.append(
                        f"Calculation result mismatch: expected {expected_calc_result}, "
                        f"got {actual_result}"
                    )
                    all_valid = False

        return all_valid

    def validate_timing(
        self,
        scenario: Scenario,
        execution_time: float,
        details: list[str],
        failures: list[str],
    ) -> bool:
        """
        Validate that actions completed within timeout.

        Args:
            scenario: The test scenario
            execution_time: Total execution time in seconds
            details: List to append validation details to
            failures: List to append failures to

        Returns:
            True if timing is valid, False otherwise
        """
        if execution_time <= scenario.timeout:
            details.append(
                f"Execution time within limit: {execution_time:.2f}s / {scenario.timeout}s"
            )
            return True
        else:
            failures.append(
                f"Execution timeout: {execution_time:.2f}s > {scenario.timeout}s"
            )
            return False

    def validate_success_criteria(
        self,
        scenario: Scenario,
        actions: list[ActionRecord],
        details: list[str],
        failures: list[str],
    ) -> bool:
        """
        Validate scenario-specific success criteria.

        Args:
            scenario: The test scenario
            actions: List of executed actions
            details: List to append validation details to
            failures: List to append failures to

        Returns:
            True if all criteria are met, False otherwise
        """
        criteria = scenario.success_criteria
        all_valid = True

        # Check file existence
        file_to_check = criteria.get("file_exists")
        if file_to_check:
            # Check if a create_file action created this file
            file_created = any(
                action.tool == "create_file"
                and action.params.get("name") == file_to_check
                and action.success
                for action in actions
            )
            if file_created:
                details.append(f"File created: {file_to_check}")
            else:
                failures.append(f"Required file not created: {file_to_check}")
                all_valid = False

        # Check file content
        content_to_check = criteria.get("file_content_contains")
        if content_to_check and file_to_check:
            # Check if file was created with expected content
            file_actions = [
                a
                for a in actions
                if a.tool == "create_file" and a.params.get("name") == file_to_check
            ]
            if file_actions:
                actual_content = file_actions[0].params.get("content", "")
                if content_to_check in actual_content:
                    details.append(f"File content contains: '{content_to_check}'")
                else:
                    failures.append(
                        f"File content does not contain: '{content_to_check}'"
                    )
                    all_valid = False

        # Check error handling
        handles_errors = criteria.get("handles_errors", False)
        if handles_errors:
            # Check if there were failed actions that were recovered from
            failed_then_succeeded = any(
                not action.success
                for action in actions[:len(actions)//2]
            ) and any(
                action.success
                for action in actions[len(actions)//2:]
            )
            if failed_then_succeeded or any(not a.success for a in actions):
                details.append("Error handling demonstrated")
            else:
                # It's okay if no errors occurred
                details.append("No errors to handle (acceptable)")

        return all_valid


def create_action_record(
    tool: str,
    params: dict[str, Any],
    result: dict[str, Any],
    duration: float = 0.0,
) -> ActionRecord:
    """
    Helper function to create an ActionRecord.

    Args:
        tool: Tool name
        params: Tool parameters
        result: Tool execution result
        duration: Execution duration in seconds

    Returns:
        ActionRecord instance
    """
    return ActionRecord(
        tool=tool,
        params=params,
        result=result,
        timestamp=datetime.utcnow(),
        duration=duration,
        success=result.get("success", False),
    )
