"""Shared Pydantic schemas"""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ConversationCreate(BaseModel):
    engagement_id: UUID | None = None
    title: str | None = None


class ConversationUpdate(BaseModel):
    title: str | None = None
    engagement_id: UUID | None = None


class ConversationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    org_id: UUID
    engagement_id: UUID | None
    user_id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime


class EngagementCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    window_start: datetime | None = None
    window_end: datetime | None = None
    max_rate_pps: int | None = Field(None, ge=1)


class EngagementUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = None
    status: str | None = None
    window_start: datetime | None = None
    window_end: datetime | None = None
    max_rate_pps: int | None = Field(None, ge=1)


class EngagementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    org_id: UUID
    name: str
    description: str | None
    status: str
    window_start: datetime | None
    window_end: datetime | None
    max_rate_pps: int | None
    created_by: UUID
    created_at: datetime
    updated_at: datetime


class TaskCreate(BaseModel):
    conversation_id: UUID
    engagement_id: UUID | None = None
    spec: dict  # Validated Task Spec
    spec_hash: str = Field(..., pattern=r"^[a-f0-9]{64}$")


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    conversation_id: UUID
    engagement_id: UUID | None
    spec: dict
    spec_hash: str
    status: str
    operation_class: str
    confirmed_by: UUID | None
    confirmed_at: datetime | None
    created_at: datetime


class ArtifactRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    org_id: UUID
    engagement_id: UUID | None
    kind: str
    provenance: str
    media_type: str
    sha256: str
    size_bytes: int
    storage_uri: str
    classification: str
    scan_status: str
    created_by: UUID | None
    created_at: datetime


class FindingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    engagement_id: UUID
    task_id: UUID | None
    agent: str
    title: str
    severity: str
    confidence: float
    status: str
    cwe: list[str]
    attack_ids: list[str]
    description: str
    remediation: str | None
    created_at: datetime


class ApprovalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    engagement_id: UUID
    task_id: UUID | None
    requested_by: UUID
    action_hash: str
    action_card: dict
    quorum: int
    status: str
    expires_at: datetime
    created_at: datetime


class ApprovalDecisionCreate(BaseModel):
    decision: str = Field(..., pattern="^(approve|deny)$")
    comment: str | None = None


# --- NLU / Task Spec schemas ---


class NLUParseRequest(BaseModel):
    text: str = Field(..., min_length=1)
    lang: str = Field(default="fa", pattern="^(fa|en)$")
    context: dict | None = None


class NLUParseResponse(BaseModel):
    task_spec: dict | None = None
    confidence: float = Field(..., ge=0.0, le=1.0)
    interpretation: dict[str, str] = Field(default_factory=dict)
    questions: list[str] = Field(default_factory=list)
    requires_clarification: bool = False


class TaskSpecInput(BaseModel):
    text: str
    lang: str = Field(default="fa", pattern="^(fa|en)$")


class TaskSpecTarget(BaseModel):
    type: str = Field(..., pattern="^(cidr|fqdn|ip|ip_range)$")
    value: str


class TaskSpecAuthorization(BaseModel):
    engagement_id: UUID
    approval_id: UUID | None = None


class TaskSpecSubtask(BaseModel):
    type: str
    params: dict = Field(default_factory=dict)


class TaskSpecInterpretation(BaseModel):
    will_do: list[str] = Field(default_factory=list)
    will_not_do: list[str] = Field(default_factory=list)
    risk_notes: list[str] = Field(default_factory=list)


class TaskSpec(BaseModel):
    version: str = "1.0"
    input: TaskSpecInput
    intent: str
    operation_class: str = Field(..., pattern="^(C1|C2|C3)$")
    target: TaskSpecTarget
    authorization: TaskSpecAuthorization
    subtasks: list[TaskSpecSubtask] = Field(default_factory=list)
    interpretation: TaskSpecInterpretation = Field(default_factory=TaskSpecInterpretation)


# --- Scope Guard schemas ---


class ScopeCheckRequest(BaseModel):
    engagement_id: UUID
    target: TaskSpecTarget


class ScopeCheckResponse(BaseModel):
    allowed: bool
    reason: str
    normalized: TaskSpecTarget | None = None
    scope_snapshot_id: UUID | None = None


# --- Approval schemas ---


class ApprovalRequest(BaseModel):
    engagement_id: UUID
    task_id: UUID
    requested_by: UUID
    action_hash: str
    action_card: dict
    quorum: int = Field(default=1, ge=1)
    expires_in_seconds: int | None = None


class ApprovalDecision(BaseModel):
    decision: str = Field(..., pattern="^(approve|deny)$")
    comment: str | None = None
    decided_by: UUID


# --- Audit schemas ---


class AuditLogEntry(BaseModel):
    event_type: str
    actor: dict
    action: dict
    result: dict | None = None
    correlation_id: UUID


class AuditVerifyRequest(BaseModel):
    from_seq: int | None = None
    to_seq: int | None = None


# --- Cell schemas ---


class CellExecuteRequest(BaseModel):
    tool: str
    args: dict
    approval_token: str | None = None
    timeout_seconds: int | None = None


class CellExecuteResponse(BaseModel):
    status: str
    output: dict | None = None
    error: str | None = None
    execution_time_ms: int | None = None


# --- Report schemas ---


class ReportGenerateRequest(BaseModel):
    engagement_id: UUID
    template: str = Field(..., pattern="^(technical|executive|compliance)$")
    language: str = Field(default="fa", pattern="^(fa|en)$")
    format: str = Field(default="pdf", pattern="^(pdf|docx|html)$")
    sections: list[str] | None = None


class ReportGenerateResponse(BaseModel):
    artifact_id: UUID
    status: str
    download_url: str | None = None


# --- Cell Provisioning schemas ---


class CellProvisionRequest(BaseModel):
    engagement_id: UUID
    profile: str
    config: dict = Field(default_factory=dict)


class CellProvisionResponse(BaseModel):
    cell_id: UUID
    hermes_url: str
    api_key: str
    status: str


# --- Lab schemas ---


class LabRangeCreate(BaseModel):
    name: str
    description: str | None = None
    network_cidr: str
    gateway_ip: str | None = None
    dns_servers: list[str] = Field(default_factory=list)


class LabScenarioCreate(BaseModel):
    name: str
    description: str | None = None
    category: str
    difficulty: str = "beginner"
    objectives: list[str] = Field(default_factory=list)
    prerequisites: list[str] = Field(default_factory=list)
    scope_json: dict = Field(default_factory=dict)
    steps: list[dict] = Field(default_factory=list)
    expected_findings: list[dict] = Field(default_factory=list)
    estimated_duration_minutes: int = 60


class LabInstanceCreate(BaseModel):
    lab_range_id: UUID
    scenario_id: UUID
    engagement_id: UUID | None = None


class LabInstanceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lab_range_id: UUID
    scenario_id: UUID
    engagement_id: UUID | None
    created_by: UUID
    status: str
    allocated_cidr: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime


# --- Health Check ---


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str = "0.1.0"
    uptime_seconds: float | None = None