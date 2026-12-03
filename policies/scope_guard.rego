package secops.scope

# Default deny
default allow = false

# Allow if target is within any allowed CIDR
allow if {
    input.target.type == "cidr"
    cidr_allowed(input.target.value)
}

# Allow if target hostname resolves to allowed CIDR
allow if {
    input.target.type == "hostname"
    hostname_allowed(input.target.value)
}

# Allow if target IP is within allowed CIDR
allow if {
    input.target.type == "ip"
    ip_allowed(input.target.value)
}

# Allow localhost/loopback for testing
allow if {
    input.target.type == "ip"
    input.target.value in ["127.0.0.1", "::1", "localhost"]
}

# CIDR matching logic
cidr_allowed(cidr) if {
    allowed := data.engagements[input.engagement_id].scope.cidrs[_]
    net.cidr_contains(allowed, cidr)
}

hostname_allowed(hostname) if {
    # In production, this would resolve hostname and check IPs
    # For now, allow if domain is in allowed_domains
    allowed := data.engagements[input.engagement_id].scope.domains[_]
    endswith(hostname, allowed)
}

ip_allowed(ip) if {
    allowed := data.engagements[input.engagement_id].scope.cidrs[_]
    net.cidr_contains(allowed, ip)
}

# Rate limiting
default rate_limit_allowed = false

rate_limit_allowed if {
    engagement := data.engagements[input.engagement_id]
    current := engagement.rate_limit.current
    limit := engagement.rate_limit.limit
    current < limit
}

# Data schema expected:
# data.engagements = {
#   "engagement-id": {
#     "scope": {
#       "cidrs": ["10.0.0.0/8", "192.168.0.0/16"],
#       "domains": ["example.com", "test.local"]
#     },
#     "rate_limit": {
#       "limit": 100,
#       "current": 5
#     }
#   }
# }