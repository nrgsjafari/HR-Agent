
import unicodedata
from typing import Any, Optional

from src.guardrails.base import BaseGuardrail, GuardrailResult


class InputValidationGuardrail(BaseGuardrail):
    """Validate user input before passing it to the agent."""

    name = "input_validation"

    def __init__(self, max_length: int = 5000):
        if max_length <= 0:
            raise ValueError("max_length must be greater than zero.")

        self.max_length = max_length

    def check(
        self,
        value: Any,
        context: Optional[dict[str, Any]] = None,
    ) -> GuardrailResult:
        # Reject non-string inputs.
        if not isinstance(value, str):
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Input must be a text string.",
            )

        # Reject empty or whitespace-only inputs.
        if not value.strip():
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Input cannot be empty.",
            )

        # Reject inputs exceeding the configured length.
        if len(value) > self.max_length:
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Input exceeds the maximum allowed length.",
                metadata={
                    "input_length": len(value),
                    "max_length": self.max_length,
                },
            )

        # Reject Unicode control characters except common whitespace.
        for char in value:
            if unicodedata.category(char) == "Cc" and char not in "\n\r\t":
                return GuardrailResult.block(
                    guardrail_name=self.name,
                    message="Input contains invalid control characters.",
                )

        # Input passed all validation checks.
        return GuardrailResult.allow(
            guardrail_name=self.name,
            message="Input validation passed.",
            data=value,
        )
