from pydantic import BaseModel, Field


class QuerySpec(BaseModel):
    original_query: str
    clarified_query: str

    objectives: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)

    audience: str | None = None
    timeframe: str | None = None