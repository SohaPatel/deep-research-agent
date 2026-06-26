from pydantic import BaseModel, Field
from models import Finding


class OrchestratorState(BaseModel):
    findings: dict[str, Finding] = Field(
        default_factory=dict
    )
    degraded_tasks: list[str] = Field(
        default_factory=list
    )