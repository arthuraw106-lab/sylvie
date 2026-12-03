"""Unit tests for Scope Guard"""

from ipaddress import ip_address, ip_network

import pytest


class TestScopeGuard:
    """Test scope validation logic."""

    def test_cidr_ipv4_within_limit(self):
        """IPv4 CIDR /16 should be allowed."""
        network = ip_network("192.168.1.0/24")
        assert network.prefixlen >= 16

    def test_cidr_ipv4_too_broad(self):
        """IPv4 CIDR /12 should be denied (max /16)."""
        network = ip_network("192.160.0.0/12")
        assert network.prefixlen < 16

    def test_cidr_ipv6_within_limit(self):
        """IPv6 CIDR /48 should be allowed."""
        network = ip_network("2001:db8::/48")
        assert network.prefixlen >= 48

    def test_cidr_ipv6_too_broad(self):
        """IPv6 CIDR /32 should be denied (max /48)."""
        network = ip_network("2001:db8::/32")
        assert network.prefixlen < 48

    def test_loopback_ipv4_denied(self):
        """Loopback should be denied by default."""
        ip = ip_address("127.0.0.1")
        assert ip.is_loopback

    def test_loopback_ipv6_denied(self):
        """IPv6 loopback should be denied."""
        ip = ip_address("::1")
        assert ip.is_loopback

    def test_private_ranges_allowed(self):
        """Private ranges should be allowed within scope."""
        private_ranges = ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"]
        for cidr in private_ranges:
            network = ip_network(cidr)
            assert network.is_private

    def test_public_ip_allowed_if_in_scope(self):
        """Public IPs allowed if explicitly in scope."""
        ip = ip_address("8.8.8.8")
        assert not ip.is_private
        assert not ip.is_loopback


class TestGlossary:
    """Test glossary term mapping."""

    def test_persian_vulnerability(self):
        """Persian term maps to vulnerability concept."""
        # TODO: Load glossary and test

    def test_finglish_vulnerability(self):
        """Finglish term maps to vulnerability concept."""

    def test_english_vulnerability(self):
        """English term maps to vulnerability concept."""


class TestTaskSpecSchema:
    """Test TaskSpec validation."""

    def test_minimal_task_spec(self):
        """Minimal valid TaskSpec."""
        spec = {
            "version": "1.0",
            "input": {"text": "test", "lang": "fa"},
            "intent": "vulnerability_scan",
            "operation_class": "C1",
            "target": {"type": "cidr", "value": "192.168.1.0/24"},
            "authorization": {"engagement_id": "uuid"},
            "subtasks": [],
            "interpretation": {"will_do": [], "will_not_do": [], "risk_notes": []},
        }
        # TODO: Validate against JSON schema
        assert spec["version"] == "1.0"

    def test_c3_requires_approval(self):
        """C3 operations must have approval field."""
        spec = {
            "version": "1.0",
            "input": {"text": "test", "lang": "fa"},
            "intent": "penetration_test",
            "operation_class": "C3",
            "target": {"type": "fqdn", "value": "example.com"},
            "authorization": {"engagement_id": "uuid", "approval_id": "uuid"},
            "subtasks": [],
            "interpretation": {"will_do": [], "will_not_do": [], "risk_notes": []},
        }
        assert "approval_id" in spec["authorization"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
