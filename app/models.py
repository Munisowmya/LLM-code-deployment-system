from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from enum import Enum


class TaskRound(str, Enum):
    ROUND_1 = "1"
    ROUND_2 = "2"


class Attachment(BaseModel):
    name: str
    url: str  # Data URI format


class TaskRequest(BaseModel):
    email: str
    secret: str
    task: str
    round: TaskRound
    nonce: str
    brief: str
    checks: List[str]
    evaluation_url: str
    attachments: List[Attachment] = []


class EvaluationResponse(BaseModel):
    email: str
    task: str
    round: TaskRound
    nonce: str
    repo_url: str
    commit_sha: str
    pages_url: str


class TaskTemplate(BaseModel):
    id: str
    brief: str
    attachments: List[Attachment] = []
    checks: List[str]
    round2: Optional[List[Dict[str, Any]]] = None


class AppGenerationRequest(BaseModel):
    brief: str
    attachments: List[Attachment]
    checks: List[str]
    task_id: str


class AppGenerationResponse(BaseModel):
    success: bool
    repo_url: Optional[str] = None
    pages_url: Optional[str] = None
    commit_sha: Optional[str] = None
    error: Optional[str] = None
