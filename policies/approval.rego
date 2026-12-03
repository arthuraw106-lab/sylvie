package secops.approval

# Default deny
default allow = false

# Allow if valid approval token exists
allow if {
    token := data.tokens[input.token]
    token.engagement_id == input.engagement_id
    token.operation_class == input.operation_class
    token.status == "active"
    not token_expired(token)
}

# Allow if approval request exists and is approved
allow if {
    request := data.requests[input.request_id]
    request.engagement_id == input.engagement_id
    request.operation_class == input.operation_class
    request.status == "approved"
    not request_expired(request)
}

token_expired(token) if {
    token.expires_at
    time.now_ns() > time.parse_ns(token.expires_at)
}

request_expired(request) if {
    request.expires_at
    time.now_ns() > time.parse_ns(request.expires_at)
}

# Data schema:
# data.tokens = {
#   "token-id": {
#     "engagement_id": "eng-id",
#     "operation_class": "C2",
#     "status": "active",
#     "expires_at": "2024-12-31T23:59:59Z",
#     "created_by": "user-id",
#     "metadata": {}
#   }
# }
# data.requests = {
#   "request-id": {
#     "engagement_id": "eng-id",
#     "operation_class": "C3",
#     "status": "approved",
#     "expires_at": "2024-12-31T23:59:59Z",
#     "requested_by": "user-id",
#     "approved_by": "approver-id",
#     "metadata": {}
#   }
# }