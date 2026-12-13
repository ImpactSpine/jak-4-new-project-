from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TaskStatus(str, Enum):
    PLANNED = "planned"
    NEEDS_APPROVAL = "needs_approval"


class TaskRequest(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=5, max_length=5000)
    preferred_agent: Optional[str] = None


class AgentInfo(BaseModel):
    id: str
    name: str
    specialty: str
    mode: str
    capabilities: list[str]


class TaskWorkstream(BaseModel):
    agent_id: str
    objective: str
    deliverables: list[str]
    depends_on: list[str] = Field(default_factory=list)


class TaskRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    description: str
    assigned_agent: str
    assigned_agents: list[str] = Field(default_factory=list)
    routing_reason: str = ""
    workstreams: list[TaskWorkstream] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.PLANNED
    plan: list[str]
    acceptance_criteria: list[str]
    safety_notes: list[str]
    created_at: datetime = Field(default_factory=utc_now)


class AIAnalysisRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
