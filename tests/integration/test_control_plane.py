"""Integration tests for Control Plane services"""

from uuid import uuid4

import httpx
import pytest
from shared.database import session_context as get_async_session
from shared.models import Engagement, EngagementStatus, Organization, User, UserRole


class TestControlPlaneIntegration:
    """Integration tests against running services."""

    BASE_URL = "http://gateway:8000"

    @pytest.fixture
    async def client(self):
        async with httpx.AsyncClient(base_url=self.BASE_URL) as client:
            yield client

    @pytest.fixture
    def auth_headers(self):
        # TODO: Get real JWT token
        return {"Authorization": "Bearer test-token"}

    @pytest.fixture
    async def db_session(self):
        """Shared database session for test fixtures."""
        async with get_async_session() as session:
            yield session

    @pytest.fixture
    async def test_org(self, db_session):
        """Create a test organization."""
        org = Organization(name="test-org")
        db_session.add(org)
        await db_session.commit()
        await db_session.refresh(org)
        return org

    @pytest.fixture
    async def test_user(self, db_session, test_org):
        """Create a test user."""
        user = User(
            org_id=test_org.id,
            email=f"test-{uuid4()}@example.com",
            full_name="Test User",
            role=UserRole.OPERATOR,
            is_active=True,
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        return user

    @pytest.fixture
    async def test_engagement(self, db_session, test_org, test_user):
        """Create a test engagement."""
        engagement = Engagement(
            org_id=test_org.id,
            name="Test Engagement",
            description="Test engagement for integration tests",
            status=EngagementStatus.ACTIVE,
            created_by=test_user.id,
        )
        db_session.add(engagement)
        await db_session.commit()
        await db_session.refresh(engagement)
        return engagement

    async def test_health_endpoints(self, client):
        """All services should have health endpoints."""
        services = [
            ("gateway", "gateway:8000"),
            ("nlu", "nlu:8000"),
            ("orchestrator", "orchestrator:8000"),
            ("scope_guard", "scope-guard:8000"),
            ("approval", "approval:8000"),
            ("audit", "audit:8000"),
            ("report", "report:8000"),
            ("cell_supervisor", "cell-supervisor:8000"),
            ("sylvie_mcp", "sylvie-mcp:8000"),
        ]

        for name, host_port in services:
            async with httpx.AsyncClient(base_url=f"http://{host_port}") as c:
                resp = await c.get("/health")
                assert resp.status_code == 200
                data = resp.json()
                assert data["status"] == "healthy"
                assert data["service"] == name.replace("_", "-")

    async def test_nlu_parse_flow(self, client, auth_headers):
        """Test NLU parse -> clarification -> confirm flow."""
        # Parse utterance
        async with httpx.AsyncClient(base_url="http://nlu:8000") as nlu_client:
            resp = await nlu_client.post(
                "/v1/parse",
                json={"text": "اسکن آسیب‌پذیری 192.168.1.0/24", "lang": "fa"},
                headers=auth_headers,
            )
        assert resp.status_code == 200
        data = resp.json()
        assert "task_spec" in data
        assert data["confidence"] > 0.6
        assert "interpretation" in data
        assert "fa" in data["interpretation"]
        assert "en" in data["interpretation"]

    async def test_scope_guard_check(self, client, auth_headers, test_engagement):
        """Test scope validation."""
        async with httpx.AsyncClient(base_url="http://scope-guard:8000") as sg_client:
            resp = await sg_client.post(
                "/v1/check",
                json={
                    "engagement_id": str(test_engagement.id),
                    "target": {"type": "cidr", "value": "192.168.1.0/24"},
                },
                headers=auth_headers,
            )
        assert resp.status_code == 200
        data = resp.json()
        assert "allowed" in data
        assert "reason" in data
        assert "normalized" in data

    async def test_approval_workflow(self, client, auth_headers, test_engagement, test_user):
        """Test approval request -> decision flow."""
        # Request approval
        async with httpx.AsyncClient(base_url="http://approval:8000") as approval_client:
            resp = await approval_client.post(
                "/v1/request",
                json={
                    "engagement_id": str(test_engagement.id),
                    "requested_by": str(test_user.id),
                    "action_hash": "sha256hash",
                    "action_card": {"tool": "nmap", "args": "-sS 192.168.1.0/24"},
                    "quorum": 1,
                },
                headers=auth_headers,
            )
            assert resp.status_code == 200
            data = resp.json()
            assert "approval_id" in data
            assert "token" in data
            assert data["status"] == "pending"

            # Submit decision
            approval_id = data["approval_id"]
            resp = await approval_client.post(
                f"/v1/approvals/{approval_id}/decide",
                json={"decision": "approve", "comment": "OK", "decided_by": str(test_user.id)},
                headers=auth_headers,
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "approved"

    async def test_audit_chain(self, client, auth_headers, test_org):
        """Test audit log append and verify."""
        # Log event
        async with httpx.AsyncClient(base_url="http://audit:8000") as audit_client:
            resp = await audit_client.post(
                "/v1/log",
                json={
                    "event_type": "tool_execution",
                    "actor": {"type": "user", "id": str(uuid4())},
                    "action": {"tool": "nmap", "target": "192.168.1.0/24"},
                    "result": {"status": "success"},
                    "correlation_id": str(uuid4()),
                    "org_id": str(test_org.id),
                },
                headers=auth_headers,
            )
        assert resp.status_code == 200
        data = resp.json()
        assert "hash" in data
        assert "prev_hash" in data

        # Verify chain
        async with httpx.AsyncClient(base_url="http://audit:8000") as audit_client:
            resp = await audit_client.post("/v1/verify", json={}, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["valid"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
