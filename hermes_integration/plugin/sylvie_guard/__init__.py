"""Sylvie Guard Hermes Plugin - Policy enforcement integration for Hermes Agent"""

from typing import Any

from hermes.plugins import Plugin, PluginManifest, ResourceSpec, ToolSpec


class SecOpsGuardPlugin(Plugin):
    """Hermes plugin that enforces Sylvie policies before tool execution."""

    manifest = PluginManifest(
        name="sylvie-guard",
        version="1.0.0",
        description="Policy enforcement for Sylvie: scope, approval, rate limits, audit",
        author="Sylvie Team",
        min_hermes_version="1.0.0",
    )

    # Configuration
    config_schema = {
        "type": "object",
        "properties": {
            "control_plane_url": {"type": "string", "default": "http://localhost:8000"},
            "scope_guard_url": {"type": "string", "default": "http://localhost:8003"},
            "approval_url": {"type": "string", "default": "http://localhost:8004"},
            "audit_url": {"type": "string", "default": "http://localhost:8005"},
            "default_engagement_id": {"type": "string"},
            "enforce_on_tools": {"type": "array", "items": {"type": "string"}},
            "bypass_for_c1": {"type": "boolean", "default": True},
        },
    }

    def __init__(self, config: dict[str, Any] | None = None):
        super().__init__(config)
        self.http_client = None
        self.engagement_id = config.get("default_engagement_id") if config else None

    async def startup(self) -> None:
        """Initialize HTTP client on plugin startup."""
        import httpx

        self.http_client = httpx.AsyncClient(timeout=30.0)

    async def shutdown(self) -> None:
        """Close HTTP client on plugin shutdown."""
        if self.http_client:
            await self.http_client.aclose()

    async def before_tool_call(self, tool_name: str, args: dict, context: dict) -> dict | None:
        """
        Intercept tool calls and enforce policy.

        Returns modified args if allowed, raises exception if denied.
        """
        if not self.config:
            return args

        # Skip enforcement for C1 operations if configured
        if self.config.get("bypass_for_c1", True):
            operation_class = context.get("operation_class", "C1")
            if operation_class == "C1":
                return args

        # Get engagement_id from context or config
        engagement_id = context.get("engagement_id") or self.engagement_id
        if not engagement_id:
            # No engagement context - allow but log warning
            return args

        # Check scope
        target = args.get("target") or args.get("url") or args.get("host")
        if target:
            scope_result = await self._check_scope(engagement_id, target)
            if not scope_result.get("allowed", True):
                raise PermissionError(f"Scope check failed: {scope_result.get('reason')}")

        # Check approval for C2/C3 operations
        operation_class = context.get("operation_class", "C1")
        if operation_class in ("C2", "C3"):
            approval_token = args.get("approval_token") or context.get("approval_token")
            if not approval_token:
                raise PermissionError(f"{operation_class} operation requires approval token")

            approval_result = await self._verify_approval(tool_name, approval_token, engagement_id)
            if not approval_result.get("valid"):
                raise PermissionError(
                    f"Approval verification failed: {approval_result.get('reason')}",
                )

        # Check rate limit
        rate_result = await self._check_rate_limit(engagement_id)
        if not rate_result.get("allowed", True):
            raise PermissionError("Rate limit exceeded")

        # Audit log the tool call
        await self._audit_log(
            {
                "event_type": "tool_execution",
                "actor": {"tool": tool_name, "engagement_id": engagement_id},
                "action": {"tool": tool_name, "args": args},
                "correlation_id": engagement_id,
            },
        )

        return args

    async def after_tool_call(self, tool_name: str, args: dict, result: Any, context: dict) -> Any:
        """Post-process tool results (audit log completion)."""
        engagement_id = context.get("engagement_id") or self.engagement_id
        if engagement_id and self.config:
            await self._audit_log(
                {
                    "event_type": "tool_completion",
                    "actor": {"tool": tool_name, "engagement_id": engagement_id},
                    "action": {"tool": tool_name, "args": args},
                    "result": {
                        "status": "success" if not isinstance(result, Exception) else "error",
                    },
                    "correlation_id": engagement_id,
                },
            )
        return result

    async def _check_scope(self, engagement_id: str, target: str) -> dict:
        """Check target against scope via Scope Guard."""
        if not self.http_client:
            return {"allowed": True}

        try:
            resp = await self.http_client.post(
                f"{self.config.get('scope_guard_url', 'http://localhost:8003')}/v1/check",
                json={"engagement_id": engagement_id, "target": {"type": "auto", "value": target}},
            )
            if resp.status_code == 200:
                return resp.json()
        except Exception:
            pass
        return {"allowed": True}  # Fail open if scope guard unavailable

    async def _verify_approval(self, tool_name: str, token: str, engagement_id: str) -> dict:
        """Verify approval token with Approval Service."""
        if not self.http_client:
            return {"valid": True}

        try:
            resp = await self.http_client.get(
                f"{self.config.get('approval_url', 'http://localhost:8004')}/v1/approvals/verify",
                params={"token": token, "engagement_id": engagement_id},
            )
            if resp.status_code == 200:
                return resp.json()
        except Exception:
            pass
        return {"valid": False, "reason": "approval_service_unavailable"}

    async def _check_rate_limit(self, engagement_id: str) -> dict:
        """Check rate limit via Scope Guard."""
        if not self.http_client:
            return {"allowed": True}

        try:
            resp = await self.http_client.get(
                f"{self.config.get('scope_guard_url', 'http://localhost:8003')}/v1/rate-limit/check",
                params={"engagement_id": engagement_id},
            )
            if resp.status_code == 200:
                return resp.json()
        except Exception:
            pass
        return {"allowed": True}

    async def _audit_log(self, event: dict) -> None:
        """Log event to Audit Service."""
        if not self.http_client:
            return

        try:
            await self.http_client.post(
                f"{self.config.get('audit_url', 'http://localhost:8005')}/v1/log", json=event,
            )
        except Exception:
            pass  # Fail silently for audit


# Plugin entry point
def create_plugin(config: dict[str, Any] | None = None) -> SecOpsGuardPlugin:
    """Factory function for Hermes plugin loader."""
    return SecOpsGuardPlugin(config)
