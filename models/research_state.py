from pydantic import BaseModel, Field

from .query_spec import QuerySpec
from .task import Task
from .finding import Finding
from .citation import Citation
from dataclasses import dataclass, field
from models.finding import Finding
from models.citation import Citation


class ResearchState(BaseModel):
    query_spec: QuerySpec | None = None

    tasks: dict[str, Task] = Field(
        default_factory=dict
    )

    findings: dict[str, Finding] = Field(
        default_factory=dict
    )

    citations: dict[str, Citation] = Field(
        default_factory=dict
    )

    degraded_tasks: list[str] = Field(
        default_factory=list
    )

@dataclass
class ResearchState:
    findings: dict[
        str,
        Finding,
    ] = field(
        default_factory=dict
    )

    citations: list[
        Citation
    ] = field(
        default_factory=list
    )

    degraded_tasks: set[
        str
    ] = field(
        default_factory=set
    )