
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class GuardrailStatus(str, Enum):
    """Standard outcomes of guardrail checks."""

    ALLOW = "allow"
    BLOCK = "block"
    REQUIRE_CONFIRMATION = "require_confirmation"


@dataclass
class GuardrailResult:
    """Standard result returned by every guardrail."""

    status: GuardrailStatus
    guardrail_name: str
    message: str = ""
    data: Any = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def is_allowed(self) -> bool:
        return self.status == GuardrailStatus.ALLOW

    @property
    def is_blocked(self) -> bool:
        return self.status == GuardrailStatus.BLOCK

    @property
    def requires_confirmation(self) -> bool:
        return self.status == GuardrailStatus.REQUIRE_CONFIRMATION

    @classmethod
    def allow(
        cls,
        guardrail_name: str,
        message: str = "",
        data: Any = None,
        metadata: Optional[dict[str, Any]] = None,
    ) -> "GuardrailResult":
        return cls(
            status=GuardrailStatus.ALLOW,
            guardrail_name=guardrail_name,
            message=message,
            data=data,
            metadata=metadata or {},
        )

    @classmethod
    def block(
        cls,
        guardrail_name: str,
        message: str,
        metadata: Optional[dict[str, Any]] = None,
    ) -> "GuardrailResult":
        return cls(
            status=GuardrailStatus.BLOCK,
            guardrail_name=guardrail_name,
            message=message,
            metadata=metadata or {},
        )

    @classmethod
    def require_confirmation(
        cls,
        guardrail_name: str,
        message: str,
        data: Any = None,
        metadata: Optional[dict[str, Any]] = None,
    ) -> "GuardrailResult":
        return cls(
            status=GuardrailStatus.REQUIRE_CONFIRMATION,
            guardrail_name=guardrail_name,
            message=message,
            data=data,
            metadata=metadata or {},
        )


class BaseGuardrail(ABC):
    """Abstract base class for all guardrails."""

    name: str = "base_guardrail"

    @abstractmethod
    def check(
        self,
        value: Any,
        context: Optional[dict[str, Any]] = None,
    ) -> GuardrailResult:
        """Evaluate input and return a standardized guardrail result."""
        raise NotImplementedError
