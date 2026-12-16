
from datetime import date
from typing import Any, Optional

from src.guardrails.base import BaseGuardrail, GuardrailResult


class ToolGuardrail(BaseGuardrail):
    """Validate tool calls and enforce tool execution permissions."""

    name = "tool_guardrail"

    # Define the required arguments for each available tool.
    TOOL_SCHEMAS = {
        "search_policies": {
            "query": str,
        },
        "get_calendar": {
            "employee_id": int,
            "start_date": str,
            "end_date": str,
        },
        "get_leave_balance": {
            "employee_id": int,
        },
        "submit_leave_request": {
            "employee_id": int,
            "leave_type": str,
            "start_date": str,
            "end_date": str,
        },
        "calculator": {
            "expression": str,
        },
    }

    # Tools that require explicit user confirmation.
    CONFIRMATION_REQUIRED_TOOLS = {
        "submit_leave_request",
    }

    def check(
        self,
        value: Any,
        context: Optional[dict[str, Any]] = None,
    ) -> GuardrailResult:
        """Validate a tool call before execution."""

        # Step 1: Validate the tool call structure.
        if not isinstance(value, dict):
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Tool call must be a dictionary.",
            )

        tool_name = value.get("tool_name")
        arguments = value.get("arguments")

        if not isinstance(tool_name, str) or not tool_name:
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Invalid or missing tool name.",
            )

        if tool_name not in self.TOOL_SCHEMAS:
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Tool is not allowed.",
                metadata={"tool_name": tool_name},
            )

        if not isinstance(arguments, dict):
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Tool arguments must be a dictionary.",
            )

        # Step 2: Validate required and unexpected arguments.
        expected_schema = self.TOOL_SCHEMAS[tool_name]

        missing_arguments = set(expected_schema) - set(arguments)
        unexpected_arguments = set(arguments) - set(expected_schema)

        if missing_arguments or unexpected_arguments:
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Invalid tool arguments.",
                metadata={
                    "missing_arguments": sorted(missing_arguments),
                    "unexpected_arguments": sorted(unexpected_arguments),
                },
            )

        # Step 3: Validate argument types and values.
        for argument_name, expected_type in expected_schema.items():
            argument_value = arguments[argument_name]

            # bool is a subclass of int in Python, so use exact type checking.
            if expected_type is int:
                valid_type = type(argument_value) is int
            else:
                valid_type = isinstance(argument_value, expected_type)

            if not valid_type:
                return GuardrailResult.block(
                    guardrail_name=self.name,
                    message=f"Invalid type for argument: {argument_name}.",
                    metadata={
                        "argument": argument_name,
                        "expected_type": expected_type.__name__,
                    },
                )

            if expected_type is str and not argument_value.strip():
                return GuardrailResult.block(
                    guardrail_name=self.name,
                    message=f"Argument cannot be empty: {argument_name}.",
                    metadata={"argument": argument_name},
                )

            if argument_name == "employee_id" and argument_value <= 0:
                return GuardrailResult.block(
                    guardrail_name=self.name,
                    message="Employee ID must be a positive integer.",
                )

        # Step 4: Validate date arguments.
        if "start_date" in arguments and "end_date" in arguments:
            try:
                start_date = date.fromisoformat(arguments["start_date"])
                end_date = date.fromisoformat(arguments["end_date"])
            except ValueError:
                return GuardrailResult.block(
                    guardrail_name=self.name,
                    message="Dates must be valid and use YYYY-MM-DD format.",
                )

            if start_date.isoformat() != arguments["start_date"]:
                return GuardrailResult.block(
                    guardrail_name=self.name,
                    message="Start date must use YYYY-MM-DD format.",
                )

            if end_date.isoformat() != arguments["end_date"]:
                return GuardrailResult.block(
                    guardrail_name=self.name,
                    message="End date must use YYYY-MM-DD format.",
                )

            if start_date > end_date:
                return GuardrailResult.block(
                    guardrail_name=self.name,
                    message="Start date cannot be after end date.",
                )

        # Step 5: Enforce explicit confirmation for sensitive tools.
        if tool_name in self.CONFIRMATION_REQUIRED_TOOLS:
            trusted_confirmation = None

            if context:
                trusted_confirmation = context.get(
                    "confirmed_tool_call"
                )

            # Confirmation must come from trusted server-side context.
            # It must match the exact tool name and arguments.
            if trusted_confirmation != {
                "tool_name": tool_name,
                "arguments": arguments,
            }:
                return GuardrailResult.require_confirmation(
                    guardrail_name=self.name,
                    message=(
                        "Explicit user confirmation is required "
                        "before executing this tool."
                    ),
                    data=value,
                    metadata={"tool_name": tool_name},
                )

        # Step 6: Allow the validated tool call.
        return GuardrailResult.allow(
            guardrail_name=self.name,
            message="Tool call validation passed.",
            data=value,
        )
