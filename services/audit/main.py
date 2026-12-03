"""Audit Service - Tamper-evident audit log"""

import hashlib
import json
from contextlib import asynccontextmanager
from datetime import datetime
from uuid import UUID, uuid4

import structlog
from fastapi import FastAPI
from shared.config import settings
from shared.database import session_context as get_async_session
from shared.models import AuditLog

logger = structlog.get_logger()


class AuditChain:
    """Simple hash chain for tamper evidence."""

    def __init__(self):
        self.last_hash = "0" * 64  # Genesis

    def append(self, entry: dict) -> str:
        # Include previous hash in current entry
        entry["prev_hash"] = self.last_hash
        entry["timestamp"] = datetime.utcnow().isoformat()
        canonical = json.dumps(entry, sort_keys=True, separators=(",", ":"))
        current_hash = hashlib.sha256(canonical.encode()).hexdigest()
        entry["hash"] = current_hash
        self.last_hash = current_hash
        return current_hash


audit_chain = AuditChain()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("audit_started", version=settings.VERSION)
    # Load last hash from DB on startup
    global audit_chain
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(AuditLog.record_hash).order_by(AuditLog.seq.desc()).limit(1),
        )
        last = result.scalar_one_or_none()
        if last:
            audit_chain.last_hash = last.hex() if isinstance(last, bytes) else last
    yield
    logger.info("audit_stopped")


app = FastAPI(title="Sylvie - Audit Service", version=settings.VERSION, lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "audit"}


@app.post("/v1/log")
async def log_event(request: dict):
    """
    Append event to audit log.

    Input: { "event_type": "...", "actor": {...}, "action": {...}, "result": {...}, "correlation_id": "..." }
    Output: { "entry_id": "...", "hash": "...", "prev_hash": "..." }
    """
    entry = {
        "event_type": request.get("event_type"),
        "actor": request.get("actor"),
        "action": request.get("action"),
        "result": request.get("result"),
        "correlation_id": request.get("correlation_id"),
    }

    entry_hash = audit_chain.append(entry)
    prev_hash = entry.get("prev_hash")

    # Persist to DB
    async with get_async_session() as session:
        audit_entry = AuditLog(
            org_id=UUID(request.get("org_id", "00000000-0000-0000-0000-000000000000")),
            actor=entry["actor"],
            event=entry["event_type"],
            payload=entry,
            prev_hash=bytes.fromhex(prev_hash) if prev_hash else bytes(32),
            record_hash=bytes.fromhex(entry_hash),
        )
        session.add(audit_entry)
        await session.commit()

    return {"entry_id": f"audit-{entry_hash[:16]}", "hash": entry_hash, "prev_hash": prev_hash}


@app.post("/v1/verify")
async def verify_chain(request: dict):
    """Verify audit chain integrity."""
    org_id = request.get("org_id")
    from_seq = request.get("from_seq", 0)
    to_seq = request.get("to_seq")

    async with get_async_session() as session:
        from sqlalchemy import select

        query = select(AuditLog).order_by(AuditLog.seq)
        if org_id:
            query = query.where(AuditLog.org_id == UUID(org_id))
        if from_seq:
            query = query.where(AuditLog.seq >= from_seq)
        if to_seq:
            query = query.where(AuditLog.seq <= to_seq)

        result = await session.execute(query)
        entries = result.scalars().all()

    if not entries:
        return {"valid": True, "entries_verified": 0, "message": "No entries to verify"}

    # Recompute hash chain
    last_hash = "0" * 64  # Genesis
    verified = 0
    failed = []

    for entry in entries:
        # Reconstruct the entry as it was hashed
        payload = entry.payload or {}
        reconstructed = {
            "event_type": entry.event,
            "actor": entry.actor,
            "action": payload.get("action"),
            "result": payload.get("result"),
            "correlation_id": payload.get("correlation_id"),
            "prev_hash": last_hash,
            "timestamp": entry.ts.isoformat(),
        }
        canonical = json.dumps(reconstructed, sort_keys=True, separators=(",", ":"))
        computed_hash = hashlib.sha256(canonical.encode()).hexdigest()

        stored_hash = entry.record_hash.hex() if entry.record_hash else ""
        if computed_hash == stored_hash:
            verified += 1
        else:
            failed.append({
                "seq": entry.seq,
                "expected": stored_hash,
                "computed": computed_hash,
            })

        last_hash = stored_hash

    return {
        "valid": len(failed) == 0,
        "entries_verified": verified,
        "total_entries": len(entries),
        "failures": failed,
    }


@app.get("/v1/checkpoints")
async def list_checkpoints():
    """List WORM checkpoints."""
    return {"checkpoints": []}


@app.post("/v1/checkpoint")
async def create_checkpoint():
    """Create signed checkpoint for WORM storage."""
    # TODO: Sign current chain head, store to WORM
    return {
        "checkpoint_id": str(uuid4()),
        "hash": audit_chain.last_hash,
        "stored_at": datetime.utcnow().isoformat(),
    }


@app.get("/v1/entries")
async def list_entries(
    org_id: str = None,
    event_type: str = None,
    correlation_id: str = None,
    limit: int = 100,
    offset: int = 0,
):
    """List audit entries with filters."""
    async with get_async_session() as session:
        from sqlalchemy import select

        query = select(AuditLog).order_by(AuditLog.seq.desc())

        if org_id:
            query = query.where(AuditLog.org_id == UUID(org_id))
        if event_type:
            query = query.where(AuditLog.event == event_type)
        if correlation_id:
            # Search in payload JSON
            query = query.where(AuditLog.payload.op("->>")("correlation_id") == correlation_id)

        query = query.limit(limit).offset(offset)

        result = await session.execute(query)
        entries = result.scalars().all()

        return {
            "entries": [
                {
                    "seq": e.seq,
                    "ts": e.ts.isoformat(),
                    "org_id": str(e.org_id),
                    "actor": e.actor,
                    "event": e.event,
                    "entity_type": e.entity_type,
                    "entity_id": str(e.entity_id) if e.entity_id else None,
                    "payload": e.payload,
                    "prev_hash": e.prev_hash.hex() if e.prev_hash else None,
                    "record_hash": e.record_hash.hex() if e.record_hash else None,
                }
                for e in entries
            ],
        }
