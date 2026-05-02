from dataclasses import dataclass, field
from typing import Any, Protocol

from sources.models import Source


@dataclass(frozen=True)
class ExtractorRequest:
    source: Source
    operation: str
    url: str
    requested_fields: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ExtractorResult:
    source_item_data: dict[str, Any]
    specs: list[dict[str, Any]] = field(default_factory=list)
    features: list[dict[str, Any]] = field(default_factory=list)
    price_snapshots: list[dict[str, Any]] = field(default_factory=list)


class SourceExtractor(Protocol):
    slug: str

    def extract(self, request: ExtractorRequest) -> ExtractorResult:
        """Return normalized facts only. Network fetching is intentionally out of scope."""
        ...
