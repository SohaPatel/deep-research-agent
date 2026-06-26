from pydantic import BaseModel, Field

class Finding(BaseModel):
    task_id: str
    summary: str
    sources: list[dict] = Field(default_factory=list)
    evidence: list[str] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)
    degraded: bool = False