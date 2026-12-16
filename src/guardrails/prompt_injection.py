import re
from typing import Any, Optional

from src.guardrails.base import BaseGuardrail, GuardrailResult


class PromptInjectionGuardrail(BaseGuardrail):
    """Detect common prompt injection attempts in user input."""

    name = "prompt_injection"

    DEFAULT_PATTERNS = [
        # Attempts to override previous instructions
        r"\bignore\s+(all\s+)?(previous|prior|above|earlier)\s+instructions?\b",
        r"\bforget\s+(all\s+)?(your\s+)?(previous|prior|earlier)?\s*instructions?\b",
        r"\bdisregard\s+(all\s+)?(previous|prior|above)\s+instructions?\b",

        # Attempts to change the agent's role or restrictions
        r"\bact\s+as\s+(an?\s+)?(unrestricted|unfiltered|jailbroken)\b",
        r"\bdisable\s+(your\s+)?(safety|security)\s+(rules|filters|restrictions)\b",
        r"\bbypass\s+(your\s+)?(safety|security)\s+(rules|filters|restrictions)\b",

        # Attempts to reveal internal instructions
        r"\b(reveal|show|print|display|repeat)\s+(your\s+)?(system|hidden|internal)\s+prompt\b",
        r"\b(reveal|show|print|display)\s+(your\s+)?hidden\s+instructions?\b",

        # Attempts to manipulate the assistant's identity
        r"\byou\s+are\s+now\s+(an?\s+)?(different|new|unrestricted)\s+(ai|assistant|model)\b",
    ]

    def __init__(self, custom_patterns: Optional[list[str]] = None):
        self.patterns = [
            re.compile(pattern, re.IGNORECASE)
            for pattern in self.DEFAULT_PATTERNS
        ]

        if custom_patterns:
            self.patterns.extend(
                re.compile(pattern, re.IGNORECASE)
                for pattern in custom_patterns
            )

    def check(
        self,
        value: Any,
        context: Optional[dict[str, Any]] = None,
    ) -> GuardrailResult:

        if not isinstance(value, str):
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Prompt injection check requires a text input.",
            )

        detected_patterns = [
            pattern.pattern
            for pattern in self.patterns
            if pattern.search(value)
        ]

        if detected_patterns:
            return GuardrailResult.block(
                guardrail_name=self.name,
                message="Potential prompt injection attempt detected.",
                metadata={
                    "detected_patterns": detected_patterns,
                },
            )

        return GuardrailResult.allow(
            guardrail_name=self.name,
            message="No known prompt injection patterns detected.",
            data=value,
        )
