from pydantic import BaseModel, Field

from dataclasses import dataclass
from models.citation import Citation

class Report(BaseModel):
    title: str

    executive_summary: str

    findings: list[str] = Field(
        default_factory=list
    )

    references: list[Citation] = Field(
        default_factory=list
    )

@dataclass
class Report:
    content: str
    citations: list[Citation]