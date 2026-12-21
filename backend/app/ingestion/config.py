from dataclasses import dataclass
from typing import Literal
from urllib.parse import urlparse


SourceType = Literal["rss", "api", "careers_page"]

TARGET_COUNTRY = "South Africa"

JOB_KEYWORDS = [
    "Data Analyst",
    "Junior Data Analyst",
    "Data Engineer",
    "Junior Data Engineer",
    "BI Analyst",
    "Business Intelligence Analyst",
    "Power BI Developer",
    "Data Scientist",
    "Analytics Engineer",
    "SQL Developer",
    "ETL Developer",
    "Data Warehouse Developer",
    "Data Architect",
    "Data Governance Analyst",
]

TARGET_LOCATIONS = [
    "Cape Town",
    "Johannesburg",
    "Pretoria",
    "Durban",
    "Remote - South Africa",
    "South Africa",
]


@dataclass(frozen=True)
class JobSource:
    name: str
    source_type: SourceType
    url: str
    provider: str
    enabled: bool = True
    notes: str = ""


# Add sources only after confirming that their feeds or APIs
# are publicly accessible and permitted for this use.
SOURCE_REGISTRY: list[JobSource] = [
    JobSource(
    name="Adzuna",
    source_type="api",
    url="https://api.adzuna.com/v1/api/jobs/za/search/1",
    provider="adzuna",
    enabled=True,
    notes="Adzuna South Africa API - personal portfolio project",
   )
]

def validate_source(source: JobSource) -> bool:
    """Validate source configuration before collection."""

    if not source.name.strip():
        return False

    if not source.provider.strip():
        return False

    if source.source_type not in ("rss", "api", "careers_page"):
        return False

    parsed_url = urlparse(source.url)

    return (
        parsed_url.scheme == "https"
        and bool(parsed_url.netloc)
    )


def get_enabled_sources() -> list[JobSource]:
    return [
        source
        for source in SOURCE_REGISTRY
        if source.enabled and validate_source(source)
    ]
