from enum import Enum
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"
    DEGRADED = "degraded"


class Task(BaseModel):
    id: str
    question: str

    dependencies: list[str] = Field(
        default_factory=list
    )

    assigned_agent: str = "web_research_agent"

    status: TaskStatus = TaskStatus.PENDING