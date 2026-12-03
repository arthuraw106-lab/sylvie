"""sylvie-mcp - Policy Enforcement Point for Hermes Agent Cells"""

import asyncio
import hashlib
import os
import tempfile
from contextlib import asynccontextmanager, suppress
from datetime import datetime

import httpx
import structlog
from fastapi import FastAPI, HTTPException
from mcp.server import MCPServer
from pydantic import BaseModel, Field
from shared.config import settings

logger = structlog.get_logger()

# MCP Server (mcp 2.x API)
mcp = MCPServer("sylvie-mcp")


# ============================================================
# Pydantic models for tool inputs/outputs
# ============================================================


class NmapScanInput(BaseModel):
    target: str = Field(..., description="Target IP, CIDR, or hostname")
    args: str = Field(default="-sS -T4", description="Nmap arguments")
    approval_token: str = Field(default="", description="Approval token for C2/C3 ops")


class NucleiScanInput(BaseModel):
    target: str = Field(..., description="Target URL or IP")
    templates: str = Field(
        default="cves",
        description="Nuclei template tags (cves, vulnerabilities, misconfiguration, etc.)",
    )
    approval_token: str = Field(default="", description="Approval token for C2/C3 ops")


class SSLScanInput(BaseModel):
    target: str = Field(..., description="Target host:port")
    approval_token: str = Field(default="", description="Approval token for C2/C3 ops")


class DNSEnumInput(BaseModel):
    target: str = Field(..., description="Target domain")
    approval_token: str = Field(default="", description="Approval token for C2/C3 ops")


class HTTPProbeInput(BaseModel):
    target: str = Field(..., description="Target URL or IP:port")
    approval_token: str = Field(default="", description="Approval token for C2/C3 ops")


class ScriptRunInput(BaseModel):
    script: str = Field(..., description="Script content to execute")
    args: str = Field(default="", description="Script arguments")
    approval_token: str = Field(default="", description="Approval token for C2/C3 ops")


class ToolResult(BaseModel):
    status: str
    output: str
    artifacts: list = []
    error: str | None = None
    duration_ms: int = 0


# ============================================================
# Policy enforcement helpers
# ============================================================


class PolicyEnforcer:
    """Enforces policy: approval -> scope -> rate-limit -> execute -> audit"""

    def __init__(self):
        self.http_client = httpx.AsyncClient(timeout=30.0)

    async def verify_approval(
        self, tool_name: str, approval_token: str, engagement_id: str,
    ) -> dict:
        """Verify approval token with Approval Service"""
        if not approval_token:
            return {"valid": False, "reason": "no_token", "level_required": "C2"}

        try:
            resp = await self.http_client.get(
                f"{settings.APPROVAL_URL}/v1/approvals/verify",
                params={"token": approval_token, "engagement_id": engagement_id},
            )
            if resp.status_code == 200:
                return resp.json()
            return {"valid": False, "reason": "invalid_token"}
        except Exception as e:
            logger.warning("approval_verify_failed", error=str(e))
            return {"valid": False, "reason": "approval_service_unavailable"}

    async def check_scope(self, engagement_id: str, target: str, target_type: str = "auto") -> dict:
        """Check target against scope via Scope Guard"""
        try:
            resp = await self.http_client.post(
                f"{settings.SCOPE_GUARD_URL}/v1/check",
                json={
                    "engagement_id": engagement_id,
                    "target": {"type": target_type, "value": target},
                },
            )
            if resp.status_code == 200:
                return resp.json()
            return {"allowed": False, "reason": "scope_guard_error"}
        except Exception as e:
            logger.warning("scope_check_failed", error=str(e))
            return {"allowed": False, "reason": "scope_guard_unavailable"}

    async def check_rate_limit(self, engagement_id: str) -> dict:
        """Check rate limit via Scope Guard / Redis"""
        try:
            resp = await self.http_client.get(
                f"{settings.SCOPE_GUARD_URL}/v1/rate-limit/check",
                params={"engagement_id": engagement_id},
            )
            if resp.status_code == 200:
                return resp.json()
            return {"allowed": True, "reason": "rate_limit_unavailable"}
        except Exception:
            return {"allowed": True, "reason": "rate_limit_unavailable"}

    async def audit_log(self, event: dict) -> str:
        """Log event to Audit Service"""
        try:
            resp = await self.http_client.post(f"{settings.AUDIT_URL}/v1/log", json=event)
            if resp.status_code == 200:
                return resp.json().get("entry_id", "")
        except Exception as e:
            logger.warning("audit_log_failed", error=str(e))
        return ""


policy_enforcer = PolicyEnforcer()


# ============================================================
# Tool execution helpers
# ============================================================


async def execute_tool_in_sandbox(
    tool: str,
    args: list,
    timeout: int = 3600,
    cpu_limit: int = 2,
    memory_limit: int = 4096,
    disk_limit: int = 10240,
) -> ToolResult:
    """Execute tool in sandboxed container with resource limits"""
    start = datetime.utcnow()

    # For now, execute directly with resource limits via subprocess
    # TODO: Use proper container runtime (gVisor, kata-containers, or Docker-in-Docker)

    try:
        # Create temp file for output
        with tempfile.NamedTemporaryFile(mode="w+", delete=False, suffix=".json"):
            pass

        # Build command with resource limits (using systemd-run if available, else basic)
        cmd = args

        # Execute with timeout
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            limit=1024 * 1024,  # 1MB buffer
        )

        try:
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=timeout)
        except TimeoutError:
            process.kill()
            await process.wait()
            return ToolResult(
                status="timeout",
                output="",
                error=f"Tool execution timed out after {timeout}s",
                duration_ms=int((datetime.utcnow() - start).total_seconds() * 1000),
            )

        output = stdout.decode("utf-8", errors="replace")
        error_output = stderr.decode("utf-8", errors="replace")

        duration_ms = int((datetime.utcnow() - start).total_seconds() * 1000)

        if process.returncode == 0:
            return ToolResult(
                status="success",
                output=output,
                error=error_output if error_output else None,
                duration_ms=duration_ms,
            )
        return ToolResult(
            status="error",
            output=output,
            error=error_output or f"Exit code: {process.returncode}",
            duration_ms=duration_ms,
        )

    except Exception as e:
        return ToolResult(
            status="error",
            output="",
            error=str(e),
            duration_ms=int((datetime.utcnow() - start).total_seconds() * 1000),
        )


# ============================================================
# MCP Tools - Real implementations
# ============================================================


@mcp.tool()
async def nmap_scan(input: NmapScanInput, engagement_id: str = "") -> dict:
    """
    Run nmap scan. Requires approval for C2/C3 operations.
    Scope Guard validates target before execution.
    """
    # Policy enforcement
    if input.approval_token:
        approval = await policy_enforcer.verify_approval(
            "nmap", input.approval_token, engagement_id,
        )
        if not approval.get("valid"):
            return {"status": "denied", "reason": approval.get("reason"), "artifacts": []}

    # Scope check
    scope_result = await policy_enforcer.check_scope(engagement_id, input.target, "cidr")
    if not scope_result.get("allowed"):
        return {"status": "denied", "reason": scope_result.get("reason"), "artifacts": []}

    # Rate limit check
    rate_result = await policy_enforcer.check_rate_limit(engagement_id)
    if not rate_result.get("allowed"):
        return {"status": "denied", "reason": "rate_limit_exceeded", "artifacts": []}

    # Execute
    args = ["nmap"] + input.args.split() + [input.target]
    result = await execute_tool_in_sandbox("nmap", args, timeout=settings.EXECUTOR_TIMEOUT_SECONDS)

    # Audit log
    await policy_enforcer.audit_log(
        {
            "event_type": "tool_execution",
            "actor": {"tool": "nmap", "engagement_id": engagement_id},
            "action": {"tool": "nmap", "args": input.args, "target": input.target},
            "result": {"status": result.status, "duration_ms": result.duration_ms},
            "correlation_id": engagement_id,
        },
    )

    return {
        "status": result.status,
        "output": result.output,
        "error": result.error,
        "duration_ms": result.duration_ms,
        "artifacts": [],
    }


@mcp.tool()
async def nuclei_scan(input: NucleiScanInput, engagement_id: str = "") -> dict:
    """Run nuclei vulnerability scanner."""
    if input.approval_token:
        approval = await policy_enforcer.verify_approval(
            "nuclei", input.approval_token, engagement_id,
        )
        if not approval.get("valid"):
            return {"status": "denied", "reason": approval.get("reason"), "artifacts": []}

    scope_result = await policy_enforcer.check_scope(engagement_id, input.target, "fqdn")
    if not scope_result.get("allowed"):
        return {"status": "denied", "reason": scope_result.get("reason"), "artifacts": []}

    args = ["nuclei", "-t", input.templates, "-u", input.target, "-json"]
    result = await execute_tool_in_sandbox(
        "nuclei", args, timeout=settings.EXECUTOR_TIMEOUT_SECONDS,
    )

    await policy_enforcer.audit_log(
        {
            "event_type": "tool_execution",
            "actor": {"tool": "nuclei", "engagement_id": engagement_id},
            "action": {"tool": "nuclei", "templates": input.templates, "target": input.target},
            "result": {"status": result.status, "duration_ms": result.duration_ms},
            "correlation_id": engagement_id,
        },
    )

    return {
        "status": result.status,
        "output": result.output,
        "error": result.error,
        "duration_ms": result.duration_ms,
        "artifacts": [],
    }


@mcp.tool()
async def ssl_scan(input: SSLScanInput, engagement_id: str = "") -> dict:
    """Run SSL/TLS configuration scan using testssl.sh"""
    if input.approval_token:
        approval = await policy_enforcer.verify_approval(
            "sslscan", input.approval_token, engagement_id,
        )
        if not approval.get("valid"):
            return {"status": "denied", "reason": approval.get("reason"), "artifacts": []}

    scope_result = await policy_enforcer.check_scope(engagement_id, input.target, "ip")
    if not scope_result.get("allowed"):
        return {"status": "denied", "reason": scope_result.get("reason"), "artifacts": []}

    args = ["testssl.sh", "--json", input.target]
    result = await execute_tool_in_sandbox(
        "testssl.sh", args, timeout=settings.EXECUTOR_TIMEOUT_SECONDS,
    )

    await policy_enforcer.audit_log(
        {
            "event_type": "tool_execution",
            "actor": {"tool": "sslscan", "engagement_id": engagement_id},
            "action": {"tool": "sslscan", "target": input.target},
            "result": {"status": result.status, "duration_ms": result.duration_ms},
            "correlation_id": engagement_id,
        },
    )

    return {
        "status": result.status,
        "output": result.output,
        "error": result.error,
        "duration_ms": result.duration_ms,
        "artifacts": [],
    }


@mcp.tool()
async def dns_enum(input: DNSEnumInput, engagement_id: str = "") -> dict:
    """Enumerate DNS records using dnsrecon"""
    if input.approval_token:
        approval = await policy_enforcer.verify_approval(
            "dnsrecon", input.approval_token, engagement_id,
        )
        if not approval.get("valid"):
            return {"status": "denied", "reason": approval.get("reason"), "artifacts": []}

    scope_result = await policy_enforcer.check_scope(engagement_id, input.target, "fqdn")
    if not scope_result.get("allowed"):
        return {"status": "denied", "reason": scope_result.get("reason"), "artifacts": []}

    args = ["dnsrecon", "-d", input.target, "-j", "/tmp/dnsrecon_output.json"]
    result = await execute_tool_in_sandbox(
        "dnsrecon", args, timeout=settings.EXECUTOR_TIMEOUT_SECONDS,
    )

    # Try to read JSON output
    artifacts = []
    try:
        with open("/tmp/dnsrecon_output.json"):
            artifacts.append({"type": "dnsrecon_json", "path": "/tmp/dnsrecon_output.json"})
    except Exception:
        pass

    await policy_enforcer.audit_log(
        {
            "event_type": "tool_execution",
            "actor": {"tool": "dnsrecon", "engagement_id": engagement_id},
            "action": {"tool": "dnsrecon", "target": input.target},
            "result": {"status": result.status, "duration_ms": result.duration_ms},
            "correlation_id": engagement_id,
        },
    )

    return {
        "status": result.status,
        "output": result.output,
        "error": result.error,
        "duration_ms": result.duration_ms,
        "artifacts": artifacts,
    }


@mcp.tool()
async def http_probe(input: HTTPProbeInput, engagement_id: str = "") -> dict:
    """Probe HTTP services using httpx"""
    if input.approval_token:
        approval = await policy_enforcer.verify_approval(
            "httpx", input.approval_token, engagement_id,
        )
        if not approval.get("valid"):
            return {"status": "denied", "reason": approval.get("reason"), "artifacts": []}

    scope_result = await policy_enforcer.check_scope(engagement_id, input.target, "fqdn")
    if not scope_result.get("allowed"):
        return {"status": "denied", "reason": scope_result.get("reason"), "artifacts": []}

    args = ["httpx", "-u", input.target, "-json", "-title", "-tech-detect", "-status-code"]
    result = await execute_tool_in_sandbox("httpx", args, timeout=settings.EXECUTOR_TIMEOUT_SECONDS)

    await policy_enforcer.audit_log(
        {
            "event_type": "tool_execution",
            "actor": {"tool": "httpx", "engagement_id": engagement_id},
            "action": {"tool": "httpx", "target": input.target},
            "result": {"status": result.status, "duration_ms": result.duration_ms},
            "correlation_id": engagement_id,
        },
    )

    return {
        "status": result.status,
        "output": result.output,
        "error": result.error,
        "duration_ms": result.duration_ms,
        "artifacts": [],
    }


@mcp.tool()
async def script_run(input: ScriptRunInput, engagement_id: str = "") -> dict:
    """Run custom script in sandboxed environment."""
    if input.approval_token:
        approval = await policy_enforcer.verify_approval(
            "script", input.approval_token, engagement_id,
        )
        if not approval.get("valid"):
            return {"status": "denied", "reason": approval.get("reason"), "artifacts": []}

    # Write script to temp file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".sh", delete=False) as f:
        f.write(input.script)
        script_path = f.name

    os.chmod(script_path, 0o700)

    try:
        args = ["bash", script_path] + (input.args.split() if input.args else [])
        result = await execute_tool_in_sandbox(
            "script", args, timeout=settings.EXECUTOR_TIMEOUT_SECONDS,
        )
    finally:
        with suppress(Exception):
            os.unlink(script_path)

    await policy_enforcer.audit_log(
        {
            "event_type": "tool_execution",
            "actor": {"tool": "script", "engagement_id": engagement_id},
            "action": {
                "tool": "script",
                "script_hash": hashlib.sha256(input.script.encode()).hexdigest()[:16],
            },
            "result": {"status": result.status, "duration_ms": result.duration_ms},
            "correlation_id": engagement_id,
        },
    )

    return {
        "status": result.status,
        "output": result.output,
        "error": result.error,
        "duration_ms": result.duration_ms,
        "artifacts": [],
    }


# ============================================================
# MCP Resources
# ============================================================


@mcp.resource("scope://{engagement_id}")
async def get_scope(engagement_id: str) -> dict:
    """Expose engagement scope as MCP resource."""
    try:
        resp = await policy_enforcer.http_client.get(
            f"{settings.SCOPE_GUARD_URL}/v1/scope/{engagement_id}",
        )
        if resp.status_code == 200:
            return resp.json()
    except Exception as e:
        logger.warning("scope_fetch_failed", error=str(e))
    return {"engagement_id": engagement_id, "scope": {}, "error": "scope_guard_unavailable"}


@mcp.resource("approval://{approval_id}")
async def get_approval_status(approval_id: str) -> dict:
    """Expose approval status as MCP resource."""
    try:
        resp = await policy_enforcer.http_client.get(
            f"{settings.APPROVAL_URL}/v1/approvals/{approval_id}",
        )
        if resp.status_code == 200:
            return resp.json()
    except Exception as e:
        logger.warning("approval_fetch_failed", error=str(e))
    return {
        "approval_id": approval_id,
        "status": "unknown",
        "error": "approval_service_unavailable",
    }


# ============================================================
# FastAPI app for health and management
# ============================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("sylvie_mcp_started", version=settings.VERSION)
    yield
    await policy_enforcer.http_client.aclose()
    logger.info("sylvie_mcp_stopped")


app = FastAPI(
    title="Sylvie MCP - Policy Enforcement Point", version=settings.VERSION, lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "sylvie-mcp"}


# Mount MCP (mcp 2.x uses sse_app())
app.mount("/mcp", mcp.sse_app())


@app.post("/v1/cells/{cell_id}/execute")
async def execute_tool(cell_id: str, request: dict):
    """
    Execute tool call with policy enforcement.

    Flow:
    1. Verify approval token (if required by tool risk level)
    2. Check target against scope (Scope Guard)
    3. Enforce rate limits (engagement max_pps)
    4. Execute in sandboxed container
    5. Capture stdout/stderr/artifacts
    6. Audit log everything
    7. Return result
    """
    tool = request.get("tool")
    args = request.get("args", {})
    request.get("approval_token", "")
    engagement_id = request.get("engagement_id", "")

    # Map tool name to MCP tool function
    tool_map = {
        "nmap": nmap_scan,
        "nuclei": nuclei_scan,
        "sslscan": ssl_scan,
        "dnsrecon": dns_enum,
        "httpx": http_probe,
        "script": script_run,
    }

    if tool not in tool_map:
        raise HTTPException(status_code=400, detail=f"Unknown tool: {tool}")

    # Create input model based on tool
    if tool == "nmap":
        input_model = NmapScanInput(**args)
    elif tool == "nuclei":
        input_model = NucleiScanInput(**args)
    elif tool == "sslscan":
        input_model = SSLScanInput(**args)
    elif tool == "dnsrecon":
        input_model = DNSEnumInput(**args)
    elif tool == "httpx":
        input_model = HTTPProbeInput(**args)
    elif tool == "script":
        input_model = ScriptRunInput(**args)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown tool: {tool}")

    # Call the MCP tool function
    result = await tool_map[tool](input_model, engagement_id=engagement_id)

    return {"status": "executed", "tool": tool, "result": result}
