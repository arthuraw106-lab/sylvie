"""Lab Orchestrator Service - Manages curated lab ranges lifecycle"""

from contextlib import asynccontextmanager
from datetime import datetime
from uuid import uuid4

import structlog
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from shared.config import settings
from shared.database import session_context as get_async_session
from shared.models import LabInstance, LabRange, LabScenario, User

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("lab_orchestrator_started", version=settings.VERSION)
    yield
    logger.info("lab_orchestrator_stopped")


app = FastAPI(
    title="Sylvie - Lab Orchestrator", version=settings.VERSION, lifespan=lifespan,
)


# ============================================================
# Pydantic Models
# ============================================================


class LabRangeCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = None
    network_cidr: str = Field(..., description="CIDR range for lab network")
    gateway_ip: str | None = None
    dns_servers: list[str] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)


class LabRangeResponse(BaseModel):
    id: str
    name: str
    description: str | None
    network_cidr: str
    gateway_ip: str | None
    dns_servers: list[str]
    status: str
    metadata: dict
    created_at: str
    updated_at: str


class LabScenarioCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = None
    category: str = Field(
        ..., description="recon, vuln_scan, exploitation, post_exploit, reporting",
    )
    difficulty: str = Field(default="beginner", description="beginner, intermediate, advanced")
    objectives: list[str] = Field(default_factory=list)
    prerequisites: list[str] = Field(default_factory=list)
    scope_json: dict = Field(default_factory=dict)
    steps: list[dict] = Field(default_factory=list)
    expected_findings: list[dict] = Field(default_factory=list)
    estimated_duration_minutes: int = Field(default=60, ge=5)
    metadata: dict = Field(default_factory=dict)


class LabScenarioResponse(BaseModel):
    id: str
    name: str
    description: str | None
    category: str
    difficulty: str
    objectives: list[str]
    prerequisites: list[str]
    scope_json: dict
    steps: list[dict]
    expected_findings: list[dict]
    estimated_duration_minutes: int
    metadata: dict
    created_at: str
    updated_at: str


class LabInstanceCreate(BaseModel):
    lab_range_id: str
    scenario_id: str
    engagement_id: str | None = None
    created_by: str


class LabInstanceResponse(BaseModel):
    id: str
    lab_range_id: str
    scenario_id: str
    engagement_id: str | None
    created_by: str
    status: str
    allocated_cidr: str | None
    container_id: str | None
    started_at: str | None
    completed_at: str | None
    created_at: str
    updated_at: str


# ============================================================
# Health
# ============================================================


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "lab-orchestrator"}


# ============================================================
# Lab Range CRUD
# ============================================================


@app.post("/v1/lab-ranges", response_model=LabRangeResponse)
async def create_lab_range(request: LabRangeCreate):
    """Create a new lab range."""
    async with get_async_session() as session:
        lab_range = LabRange(
            id=uuid4(),
            name=request.name,
            description=request.description,
            network_cidr=request.network_cidr,
            gateway_ip=request.gateway_ip,
            dns_servers=request.dns_servers,
            status="available",
            metadata=request.metadata,
        )
        session.add(lab_range)
        await session.commit()
        await session.refresh(lab_range)
        return LabRangeResponse(
            id=str(lab_range.id),
            name=lab_range.name,
            description=lab_range.description,
            network_cidr=lab_range.network_cidr,
            gateway_ip=lab_range.gateway_ip,
            dns_servers=lab_range.dns_servers,
            status=lab_range.status,
            metadata=lab_range.metadata,
            created_at=lab_range.created_at.isoformat(),
            updated_at=lab_range.updated_at.isoformat(),
        )


@app.get("/v1/lab-ranges", response_model=list[LabRangeResponse])
async def list_lab_ranges(status: str | None = None):
    """List all lab ranges."""
    async with get_async_session() as session:
        from sqlalchemy import select

        query = select(LabRange)
        if status:
            query = query.where(LabRange.status == status)
        query = query.order_by(LabRange.created_at.desc())
        result = await session.execute(query)
        ranges = result.scalars().all()
        return [
            LabRangeResponse(
                id=str(r.id),
                name=r.name,
                description=r.description,
                network_cidr=r.network_cidr,
                gateway_ip=r.gateway_ip,
                dns_servers=r.dns_servers,
                status=r.status,
                metadata=r.metadata,
                created_at=r.created_at.isoformat(),
                updated_at=r.updated_at.isoformat(),
            )
            for r in ranges
        ]


@app.get("/v1/lab-ranges/{range_id}", response_model=LabRangeResponse)
async def get_lab_range(range_id: str):
    """Get lab range by ID."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(LabRange).where(LabRange.id == uuid4() if range_id else False),
        )
        # Fix: proper UUID comparison
        result = await session.execute(select(LabRange).where(LabRange.id == range_id))
        lab_range = result.scalar_one_or_none()
        if not lab_range:
            raise HTTPException(status_code=404, detail="Lab range not found")
        return LabRangeResponse(
            id=str(lab_range.id),
            name=lab_range.name,
            description=lab_range.description,
            network_cidr=lab_range.network_cidr,
            gateway_ip=lab_range.gateway_ip,
            dns_servers=lab_range.dns_servers,
            status=lab_range.status,
            metadata=lab_range.metadata,
            created_at=lab_range.created_at.isoformat(),
            updated_at=lab_range.updated_at.isoformat(),
        )


@app.patch("/v1/lab-ranges/{range_id}", response_model=LabRangeResponse)
async def update_lab_range(range_id: str, request: LabRangeCreate):
    """Update lab range."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(LabRange).where(LabRange.id == range_id))
        lab_range = result.scalar_one_or_none()
        if not lab_range:
            raise HTTPException(status_code=404, detail="Lab range not found")

        lab_range.name = request.name
        lab_range.description = request.description
        lab_range.network_cidr = request.network_cidr
        lab_range.gateway_ip = request.gateway_ip
        lab_range.dns_servers = request.dns_servers
        lab_range.metadata = request.metadata
        lab_range.updated_at = datetime.utcnow()

        await session.commit()
        await session.refresh(lab_range)
        return LabRangeResponse(
            id=str(lab_range.id),
            name=lab_range.name,
            description=lab_range.description,
            network_cidr=lab_range.network_cidr,
            gateway_ip=lab_range.gateway_ip,
            dns_servers=lab_range.dns_servers,
            status=lab_range.status,
            metadata=lab_range.metadata,
            created_at=lab_range.created_at.isoformat(),
            updated_at=lab_range.updated_at.isoformat(),
        )


@app.delete("/v1/lab-ranges/{range_id}")
async def delete_lab_range(range_id: str):
    """Delete lab range."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(LabRange).where(LabRange.id == range_id))
        lab_range = result.scalar_one_or_none()
        if not lab_range:
            raise HTTPException(status_code=404, detail="Lab range not found")
        await session.delete(lab_range)
        await session.commit()
        return {"status": "deleted", "id": range_id}


# ============================================================
# Lab Scenario CRUD
# ============================================================


@app.post("/v1/scenarios", response_model=LabScenarioResponse)
async def create_scenario(request: LabScenarioCreate):
    """Create a new lab scenario."""
    async with get_async_session() as session:
        scenario = LabScenario(
            id=uuid4(),
            name=request.name,
            description=request.description,
            category=request.category,
            difficulty=request.difficulty,
            objectives=request.objectives,
            prerequisites=request.prerequisites,
            scope_json=request.scope_json,
            steps=request.steps,
            expected_findings=request.expected_findings,
            estimated_duration_minutes=request.estimated_duration_minutes,
            metadata=request.metadata,
        )
        session.add(scenario)
        await session.commit()
        await session.refresh(scenario)
        return LabScenarioResponse(
            id=str(scenario.id),
            name=scenario.name,
            description=scenario.description,
            category=scenario.category,
            difficulty=scenario.difficulty,
            objectives=scenario.objectives,
            prerequisites=scenario.prerequisites,
            scope_json=scenario.scope_json,
            steps=scenario.steps,
            expected_findings=scenario.expected_findings,
            estimated_duration_minutes=scenario.estimated_duration_minutes,
            metadata=scenario.metadata,
            created_at=scenario.created_at.isoformat(),
            updated_at=scenario.updated_at.isoformat(),
        )


@app.get("/v1/scenarios", response_model=list[LabScenarioResponse])
async def list_scenarios(category: str | None = None, difficulty: str | None = None):
    """List all lab scenarios."""
    async with get_async_session() as session:
        from sqlalchemy import select

        query = select(LabScenario)
        if category:
            query = query.where(LabScenario.category == category)
        if difficulty:
            query = query.where(LabScenario.difficulty == difficulty)
        query = query.order_by(LabScenario.created_at.desc())
        result = await session.execute(query)
        scenarios = result.scalars().all()
        return [
            LabScenarioResponse(
                id=str(s.id),
                name=s.name,
                description=s.description,
                category=s.category,
                difficulty=s.difficulty,
                objectives=s.objectives,
                prerequisites=s.prerequisites,
                scope_json=s.scope_json,
                steps=s.steps,
                expected_findings=s.expected_findings,
                estimated_duration_minutes=s.estimated_duration_minutes,
                metadata=s.metadata,
                created_at=s.created_at.isoformat(),
                updated_at=s.updated_at.isoformat(),
            )
            for s in scenarios
        ]


@app.get("/v1/scenarios/{scenario_id}", response_model=LabScenarioResponse)
async def get_scenario(scenario_id: str):
    """Get lab scenario by ID."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(LabScenario).where(LabScenario.id == scenario_id))
        scenario = result.scalar_one_or_none()
        if not scenario:
            raise HTTPException(status_code=404, detail="Scenario not found")
        return LabScenarioResponse(
            id=str(scenario.id),
            name=scenario.name,
            description=scenario.description,
            category=scenario.category,
            difficulty=scenario.difficulty,
            objectives=scenario.objectives,
            prerequisites=scenario.prerequisites,
            scope_json=scenario.scope_json,
            steps=scenario.steps,
            expected_findings=scenario.expected_findings,
            estimated_duration_minutes=scenario.estimated_duration_minutes,
            metadata=scenario.metadata,
            created_at=scenario.created_at.isoformat(),
            updated_at=scenario.updated_at.isoformat(),
        )


# ============================================================
# Lab Instance Lifecycle
# ============================================================


@app.post("/v1/instances", response_model=LabInstanceResponse)
async def create_instance(request: LabInstanceCreate):
    """Create and provision a lab instance."""
    async with get_async_session() as session:
        from sqlalchemy import select

        # Verify lab range exists and is available
        result = await session.execute(select(LabRange).where(LabRange.id == request.lab_range_id))
        lab_range = result.scalar_one_or_none()
        if not lab_range:
            raise HTTPException(status_code=404, detail="Lab range not found")
        if lab_range.status != "available":
            raise HTTPException(status_code=400, detail="Lab range not available")

        # Verify scenario exists
        result = await session.execute(
            select(LabScenario).where(LabScenario.id == request.scenario_id),
        )
        scenario = result.scalar_one_or_none()
        if not scenario:
            raise HTTPException(status_code=404, detail="Scenario not found")

        # Verify creator exists
        result = await session.execute(select(User).where(User.id == request.created_by))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Create instance
        instance = LabInstance(
            id=uuid4(),
            lab_range_id=request.lab_range_id,
            scenario_id=request.scenario_id,
            engagement_id=request.engagement_id,
            created_by=request.created_by,
            status="provisioning",
        )

        session.add(instance)

        # Mark lab range as allocated
        lab_range.status = "allocated"

        await session.commit()
        await session.refresh(instance)

        return LabInstanceResponse(
            id=str(instance.id),
            lab_range_id=str(instance.lab_range_id),
            scenario_id=str(instance.scenario_id),
            engagement_id=str(instance.engagement_id) if instance.engagement_id else None,
            created_by=str(instance.created_by),
            status=instance.status,
            allocated_cidr=instance.allocated_cidr,
            container_id=instance.container_id,
            started_at=instance.started_at.isoformat() if instance.started_at else None,
            completed_at=instance.completed_at.isoformat() if instance.completed_at else None,
            created_at=instance.created_at.isoformat(),
            updated_at=instance.updated_at.isoformat(),
        )


@app.get("/v1/instances", response_model=list[LabInstanceResponse])
async def list_instances(status: str | None = None, engagement_id: str | None = None):
    """List lab instances."""
    async with get_async_session() as session:
        from sqlalchemy import select

        query = select(LabInstance)
        if status:
            query = query.where(LabInstance.status == status)
        if engagement_id:
            query = query.where(LabInstance.engagement_id == engagement_id)
        query = query.order_by(LabInstance.created_at.desc())
        result = await session.execute(query)
        instances = result.scalars().all()
        return [
            LabInstanceResponse(
                id=str(i.id),
                lab_range_id=str(i.lab_range_id),
                scenario_id=str(i.scenario_id),
                engagement_id=str(i.engagement_id) if i.engagement_id else None,
                created_by=str(i.created_by),
                status=i.status,
                allocated_cidr=i.allocated_cidr,
                container_id=i.container_id,
                started_at=i.started_at.isoformat() if i.started_at else None,
                completed_at=i.completed_at.isoformat() if i.completed_at else None,
                created_at=i.created_at.isoformat(),
                updated_at=i.updated_at.isoformat(),
            )
            for i in instances
        ]


@app.get("/v1/instances/{instance_id}", response_model=LabInstanceResponse)
async def get_instance(instance_id: str):
    """Get lab instance by ID."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(LabInstance).where(LabInstance.id == instance_id))
        instance = result.scalar_one_or_none()
        if not instance:
            raise HTTPException(status_code=404, detail="Instance not found")
        return LabInstanceResponse(
            id=str(instance.id),
            lab_range_id=str(instance.lab_range_id),
            scenario_id=str(instance.scenario_id),
            engagement_id=str(instance.engagement_id) if instance.engagement_id else None,
            created_by=str(instance.created_by),
            status=instance.status,
            allocated_cidr=instance.allocated_cidr,
            container_id=instance.container_id,
            started_at=instance.started_at.isoformat() if instance.started_at else None,
            completed_at=instance.completed_at.isoformat() if instance.completed_at else None,
            created_at=instance.created_at.isoformat(),
            updated_at=instance.updated_at.isoformat(),
        )


@app.post("/v1/instances/{instance_id}/start")
async def start_instance(instance_id: str):
    """Start a lab instance (provision infrastructure)."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(LabInstance).where(LabInstance.id == instance_id))
        instance = result.scalar_one_or_none()
        if not instance:
            raise HTTPException(status_code=404, detail="Instance not found")

        if instance.status not in ("provisioning", "stopped"):
            raise HTTPException(
                status_code=400, detail=f"Cannot start instance in status: {instance.status}",
            )

        # TODO: Actually provision infrastructure (Terraform, Docker, etc.)
        # For now, just update status
        instance.status = "running"
        instance.started_at = datetime.utcnow()
        instance.allocated_cidr = "10.100.0.0/24"  # Placeholder

        await session.commit()
        await session.refresh(instance)

        return {
            "status": "started",
            "instance_id": instance_id,
            "allocated_cidr": instance.allocated_cidr,
        }


@app.post("/v1/instances/{instance_id}/stop")
async def stop_instance(instance_id: str):
    """Stop a lab instance."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(LabInstance).where(LabInstance.id == instance_id))
        instance = result.scalar_one_or_none()
        if not instance:
            raise HTTPException(status_code=404, detail="Instance not found")

        if instance.status != "running":
            raise HTTPException(
                status_code=400, detail=f"Cannot stop instance in status: {instance.status}",
            )

        # TODO: Actually tear down infrastructure
        instance.status = "stopped"
        instance.completed_at = datetime.utcnow()

        # Release lab range
        result = await session.execute(select(LabRange).where(LabRange.id == instance.lab_range_id))
        lab_range = result.scalar_one_or_none()
        if lab_range:
            lab_range.status = "available"

        await session.commit()
        await session.refresh(instance)

        return {"status": "stopped", "instance_id": instance_id}


@app.delete("/v1/instances/{instance_id}")
async def delete_instance(instance_id: str):
    """Delete a lab instance."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(LabInstance).where(LabInstance.id == instance_id))
        instance = result.scalar_one_or_none()
        if not instance:
            raise HTTPException(status_code=404, detail="Instance not found")

        if instance.status == "running":
            raise HTTPException(
                status_code=400, detail="Cannot delete running instance. Stop first.",
            )

        # Release lab range if allocated
        result = await session.execute(select(LabRange).where(LabRange.id == instance.lab_range_id))
        lab_range = result.scalar_one_or_none()
        if lab_range and lab_range.status == "allocated":
            lab_range.status = "available"

        await session.delete(instance)
        await session.commit()

        return {"status": "deleted", "id": instance_id}
