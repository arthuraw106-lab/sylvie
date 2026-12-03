package secops.ratelimit

# Default deny
default allow = false
default remaining = 0
default reset_at = ""

# Allow if under rate limit
allow if {
    bucket := data.buckets[input.engagement_id][input.bucket]
    bucket.count < bucket.limit
}

remaining := bucket.limit - bucket.count if {
    bucket := data.buckets[input.engagement_id][input.bucket]
}

reset_at := bucket.window_end if {
    bucket := data.buckets[input.engagement_id][input.bucket]
}

# Data schema:
# data.buckets = {
#   "engagement-id": {
#     "default": {
#       "count": 5,
#       "limit": 100,
#       "window_start": "2024-01-01T00:00:00Z",
#       "window_end": "2024-01-01T01:00:00Z"
#     },
#     "scanning": {
#       "count": 10,
#       "limit": 50,
#       "window_start": "2024-01-01T00:00:00Z",
#       "window_end": "2024-01-01T01:00:00Z"
#     }
#   }
# }

# Input:
# {
#   "engagement_id": "eng-id",
#   "bucket": "default"  # or "scanning", "exploitation", etc.
# }

# Output:
# {
#   "allow": true,
#   "remaining": 95,
#   "reset_at": "2024-01-01T01:00:00Z"
# }