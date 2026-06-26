from pydantic import BaseModel, Field


class Citation(BaseModel):
    id: str
    title: str
    url: str

    authors: list[str] = Field(
        default_factory=list
    )

    publication: str
    excerpt: str