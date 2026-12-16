
from typing import Any, Optional

from src.guardrails.base import (
    BaseGuardrail,
    GuardrailResult,
    GuardrailStatus,
)
from src.guardrails.input_validation import InputValidationGuardrail
from src.guardrails.prompt_injection import PromptInjectionGuardrail
from src.guardrails.pii_guardrail import PiiGuardrail, PiiMode
from src.guardrails.tool_guardrail import ToolGuardrail
from src.guardrails.output_guardrail import OutputGuardrail


class GuardrailManager:
    """Coordinate all guardrails used by the HR Agent."""

    def __init__(self):
        self.input_validation = InputValidationGuardrail()
        self.prompt_injection = PromptInjectionGuardrail()
        self.pii_input = PiiGuardrail(mode=PiiMode.DETECT)
        self.tool_guardrail = ToolGuardrail()
        self.output_guardrail = OutputGuardrail()

    def check_input(
        self,
        value: Any,
        context: Optional[dict[str, Any]] = None,
    ) -> GuardrailResult:
        """Run all input guardrails before sending input to the agent."""

        checks = [
            self.input_validation,
            self.prompt_injection,
            self.pii_input,
        ]

        results = {}

        for guardrail in checks:
            result = guardrail.check(value, context)
            results[guardrail.name] = {
                "status": result.status.value,
                "message": result.message,
                "metadata": result.metadata,
            }

            if result.status != GuardrailStatus.ALLOW:
                return GuardrailResult(
                    status=result.status,
                    guardrail_name="guardrail_manager",
                    message=result.message,
                    metadata={"checks": results},
                )

        return GuardrailResult.allow(
            guardrail_name="guardrail_manager",
            message="All input guardrails passed.",
            data=value,
            metadata={"checks": results},
        )

    def check_tool_call(
        self,
        value: Any,
        context: Optional[dict[str, Any]] = None,
    ) -> GuardrailResult:
        """Validate a tool call before executing it in the MCP server."""

        return self.tool_guardrail.check(value, context)

    def check_output(
        self,
        value: Any,
        context: Optional[dict[str, Any]] = None,
    ) -> GuardrailResult:
        """Validate and sanitize the final agent response."""

        return self.output_guardrail.check(value, context)
