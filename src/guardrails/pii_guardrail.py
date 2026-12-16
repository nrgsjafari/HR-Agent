
import re
from collections import Counter
from enum import Enum
from typing import Any, Optional

from src.guardrails.base import BaseGuardrail, GuardrailResult


class PiiMode(str, Enum):
    """Available PII guardrail modes."""

    DETECT = "detect"
    REDACT = "redact"


class PiiGuardrail(BaseGuardrail):
    """Detect or redact common personally identifiable information."""

    name = "pii_guardrail"

    PATTERNS = {
        "EMAIL": re.compile(
            r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
            re.IGNORECASE,
        ),
        "PHONE": re.compile(
            r"(?<!\d)(?:(?:\+98|0098|98)[\s-]?|0)?9\d{2}[\s-]?\d{3}[\s-]?\d{4}(?!\d)"
        ),
        "NATIONAL_ID": re.compile(
            r"(?<!\d)\d{10}(?!\d)"
        ),
        "BANK_CARD": re.compile(
            r"(?<!\d)(?:\d{4}[\s-]?){3}\d{4}(?!\d)"
        ),
        "SHEBA": re.compile(
            r"\bIR[\s-]?\d{24}\b",
            re.IGNORECASE,
        ),
    }

    def __init__(self, mode: PiiMode = PiiMode.DETECT):
        if not isinstance(mode, PiiMode):
            raise ValueError("mode must be a PiiMode value.")

        self.mode = mode

    def check(
        self,
        value: Any,
        context: Optional[dict[str, Any]] = None,
    ) -> GuardrailResult:
        """Detect or redact PII in the given text."""

        if not isinstance(value, str):
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="PII detection requires a text input.",
            )

        detected_counts = Counter()
        sanitized_text = value

        for pii_type, pattern in self.PATTERNS.items():
            matches = list(pattern.finditer(value))

            if matches:
                detected_counts[pii_type] += len(matches)

                if self.mode == PiiMode.REDACT:
                    sanitized_text = pattern.sub(
                        f"[{pii_type}]",
                        sanitized_text,
                    )

        if not detected_counts:
            return GuardrailResult.allow(
                guardrail_name=self.name,
                message="No PII detected.",
                data=value,
            )

        metadata = {
            "detected_types": dict(detected_counts),
            "total_detected": sum(detected_counts.values()),
            "mode": self.mode.value,
        }

        if self.mode == PiiMode.DETECT:
            return GuardrailResult.allow(
                guardrail_name=self.name,
                message="PII detected in the input.",
                data=value,
                metadata=metadata,
            )

        return GuardrailResult.allow(
            guardrail_name=self.name,
            message="PII detected and redacted.",
            data=sanitized_text,
            metadata=metadata,
        )
