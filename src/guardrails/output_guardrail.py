
from typing import Any, Optional

from src.guardrails.base import BaseGuardrail, GuardrailResult
from src.guardrails.pii_guardrail import PiiGuardrail, PiiMode


class OutputGuardrail(BaseGuardrail):
    """Validate and sanitize the final agent response before displaying it."""

    name = "output_guardrail"

    def __init__(self):
        # Reuse the existing PII guardrail in redaction mode.
        self.pii_guardrail = PiiGuardrail(mode=PiiMode.REDACT)

    def check(
        self,
        value: Any,
        context: Optional[dict[str, Any]] = None,
    ) -> GuardrailResult:
        """Validate the output and redact detected PII."""

        # Step 1: Validate output type.
        if not isinstance(value, str):
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Agent output must be a text string.",
            )

        # Step 2: Reject empty or whitespace-only output.
        if not value.strip():
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Agent output cannot be empty.",
            )

        # Step 3: Detect and redact PII.
        pii_result = self.pii_guardrail.check(value)

        if pii_result.is_blocked:
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Agent output failed PII validation.",
                metadata=pii_result.metadata,
            )

        # Step 4: Return the sanitized output.
        pii_detected = pii_result.metadata.get("total_detected", 0) > 0

        return GuardrailResult.allow(
            guardrail_name=self.name,
            message=(
                "Agent output was sanitized successfully."
                if pii_detected
                else "Agent output validation passed."
            ),
            data=pii_result.data,
            metadata={
                "pii_detected": pii_detected,
                "pii_details": pii_result.metadata,
            },
        )
