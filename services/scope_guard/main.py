"""Scope Guard Service - Policy Decision Point"""

import ipaddress
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

import redis.asyncio as redis
import structlog
from fastapi import FastAPI
from shared.config import settings
from shared.database import session_context as get_async_session
from shared.models import Engagement, ScopeSnapshot

logger = structlog.get_logger()

redis_client = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global redis_client
    logger.info("scope_guard_started", version=settings.VERSION)
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    yield
    await redis_client.close()
    logger.info("scope_guard_stopped")


app = FastAPI(title="Sylvie - Scope Guard", version=settings.VERSION, lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "scope-guard"}


@app.post("/v1/check")
async def check_scope(request: dict):
    """
    Check if a target is within authorized scope.

    Input: { "engagement_id": "uuid", "target": {"type": "cidr|fqdn|ip", "value": "..."} }
    Output: { "allowed": true, "reason": "...", "normalized": {...} }
    """
    engagement_id = request.get("engagement_id")
    target = request.get("target", {})
    target_type = target.get("type", "auto")
    target_value = target.get("value")

    if not engagement_id or not target_value:
        return {"allowed": False, "reason": "missing_parameters", "normalized": target}

    # Load engagement scope from DB
    scope_data = await _get_engagement_scope(engagement_id)

    # Deny by default if no scope defined for engagement
    if not scope_data:
        return {
            "allowed": False,
            "reason": "no_scope_defined",
            "normalized": target,
            "engagement_id": engagement_id,
        }

    # Determine target type if auto
    if target_type == "auto":
        target_type = _detect_target_type(target_value)

    allowed = True
    reason = "within_scope"
    normalized = target

    if target_type == "cidr":
        try:
            network = ipaddress.ip_network(target_value, strict=False)
            # Check CIDR size limits
            if network.version == 4 and network.prefixlen < settings.SCOPE_MAX_CIDR_IPV4:
                allowed = False
                reason = f"cidr_too_broad_ipv4_max_{settings.SCOPE_MAX_CIDR_IPV4}"
            elif network.version == 6 and network.prefixlen < settings.SCOPE_MAX_CIDR_IPV6:
                allowed = False
                reason = f"cidr_too_broad_ipv6_max_{settings.SCOPE_MAX_CIDR_IPV6}"
            # Check loopback
            if network.is_loopback and not settings.SCOPE_ALLOW_LOOPBACK_IN_LAB:
                allowed = False
                reason = "loopback_not_allowed"
            # Check against scope
            if allowed and scope_data:
                allowed, reason = _check_cidr_against_scope(network, scope_data)
            normalized = {"type": "cidr", "value": str(network)}
        except ValueError:
            allowed = False
            reason = "invalid_cidr"

    elif target_type == "fqdn":
        normalized = {"type": "fqdn", "value": target_value.lower()}
        if scope_data:
            allowed, reason = _check_fqdn_against_scope(target_value.lower(), scope_data)

    elif target_type == "ip":
        try:
            ip = ipaddress.ip_address(target_value)
            if ip.is_loopback and not settings.SCOPE_ALLOW_LOOPBACK_IN_LAB:
                allowed = False
                reason = "loopback_not_allowed"
            normalized = {"type": "ip", "value": str(ip)}
            if scope_data:
                allowed, reason = _check_ip_against_scope(ip, scope_data)
        except ValueError:
            allowed = False
            reason = "invalid_ip"

    return {
        "allowed": allowed,
        "reason": reason,
        "normalized": normalized,
        "engagement_id": engagement_id,
    }


@app.post("/v1/validate-task")
async def validate_task(request: dict):
    """Validate entire TaskSpec against scope."""
    # TODO: Validate all targets in task spec
    return {"valid": True, "checks": []}


@app.get("/v1/scope/{engagement_id}")
async def get_scope(engagement_id: str):
    """Get engagement scope."""
    scope_data = await _get_engagement_scope(engagement_id)
    return {"engagement_id": engagement_id, "scope": scope_data or {}}


@app.get("/v1/rate-limit/check")
async def check_rate_limit(engagement_id: str):
    """Check if engagement has exceeded rate limit."""
    if not redis_client:
        return {"allowed": True, "reason": "redis_unavailable"}

    try:
        # Get engagement max_rate_pps
        async with get_async_session() as session:
            from sqlalchemy import select

            result = await session.execute(
                select(Engagement.max_rate_pps).where(Engagement.id == engagement_id),
            )
            max_pps = result.scalar_one_or_none()

        if not max_pps:
            return {"allowed": True, "reason": "no_rate_limit"}

        # Check current rate using sliding window
        key = f"rate_limit:{engagement_id}"
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=1)

        # Remove old entries
        await redis_client.zremrangebyscore(key, 0, window_start.timestamp())

        # Count current requests in window
        current = await redis_client.zcard(key)

        if current >= max_pps:
            return {
                "allowed": False,
                "reason": "rate_limit_exceeded",
                "current": current,
                "limit": max_pps,
            }

        # Add current request
        await redis_client.zadd(key, {f"{now.timestamp()}:{secrets.token_hex(4)}": now.timestamp()})
        await redis_client.expire(key, 2)

        return {"allowed": True, "current": current + 1, "limit": max_pps}
    except Exception as e:
        logger.warning("rate_limit_check_failed", error=str(e))
        return {"allowed": True, "reason": "rate_limit_check_failed"}


# ============================================================
# Helper functions
# ============================================================


async def _get_engagement_scope(engagement_id: str) -> dict | None:
    """Load latest scope snapshot for engagement."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(ScopeSnapshot.scope_json)
            .where(ScopeSnapshot.engagement_id == engagement_id)
            .order_by(ScopeSnapshot.created_at.desc())
            .limit(1),
        )
        return result.scalar_one_or_none()


def _detect_target_type(value: str) -> str:
    """Auto-detect target type."""
    if "/" in value:
        try:
            ipaddress.ip_network(value, strict=False)
            return "cidr"
        except ValueError:
            pass
    try:
        ipaddress.ip_address(value)
        return "ip"
    except ValueError:
        pass
    return "fqdn"


def _check_cidr_against_scope(
    network: ipaddress.IPv4Network | ipaddress.IPv6Network, scope: dict,
) -> tuple[bool, str]:
    """Check if CIDR is within allowed scope."""
    allowed_ranges = scope.get("allowed_cidrs", [])
    denied_ranges = scope.get("denied_cidrs", [])

    # Check denied first
    for denied in denied_ranges:
        try:
            denied_net = ipaddress.ip_network(denied, strict=False)
            if network.subnet_of(denied_net) or denied_net.subnet_of(network):
                return False, "cidr_in_denied_range"
        except ValueError:
            continue

    # If allowed ranges specified, check if within any
    if allowed_ranges:
        for allowed in allowed_ranges:
            try:
                allowed_net = ipaddress.ip_network(allowed, strict=False)
                if network.subnet_of(allowed_net):
                    return True, "within_scope"
            except ValueError:
                continue
        return False, "cidr_not_in_allowed_ranges"

    return True, "within_scope"


def _check_fqdn_against_scope(fqdn: str, scope: dict) -> tuple[bool, str]:
    """Check if FQDN is within allowed scope."""
    allowed_domains = scope.get("allowed_domains", [])
    denied_domains = scope.get("denied_domains", [])

    # Check denied
    for denied in denied_domains:
        if fqdn.endswith(denied) or fqdn == denied:
            return False, "fqdn_in_denied_domain"

    # Check allowed
    if allowed_domains:
        for allowed in allowed_domains:
            if fqdn.endswith(allowed) or fqdn == allowed:
                return True, "within_scope"
        return False, "fqdn_not_in_allowed_domains"

    return True, "within_scope"


def _check_ip_against_scope(
    ip: ipaddress.IPv4Address | ipaddress.IPv6Address, scope: dict,
) -> tuple[bool, str]:
    """Check if IP is within allowed scope."""
    allowed_cidrs = scope.get("allowed_cidrs", [])
    denied_cidrs = scope.get("denied_cidrs", [])

    for denied in denied_cidrs:
        try:
            if ip in ipaddress.ip_network(denied, strict=False):
                return False, "ip_in_denied_range"
        except ValueError:
            continue

    if allowed_cidrs:
        for allowed in allowed_cidrs:
            try:
                if ip in ipaddress.ip_network(allowed, strict=False):
                    return True, "within_scope"
            except ValueError:
                continue
        return False, "ip_not_in_allowed_ranges"

    return True, "within_scope"


import secrets
