# ADR-0001: Control Plane External to Hermes Agent

## Status
Accepted

## Context
The project brief requires building a Persian/English cybersecurity assistant on top of Hermes Agent. Hermes describes itself as a single-tenant personal agent; its security policy states that nothing inside the agent process constitutes containment. Container backends skip the dangerous-command gate because the container is the boundary, and per-caller capabilities inside one gateway adapter are not modelled.

Authorization boundaries therefore cannot be delegated to Hermes configuration alone.

## Decision
We build a **thin, policy-heavy Control Plane wrapped around Hermes Agent**. Hermes supplies the agent loop, model-provider abstraction, tool/skill/plugin/MCP extension points, sessions, and delegation. We supply everything that decides whether an action may happen: scope, authorization, RBAC, multi-party approval, rate limits, and tamper-evident audit.

The Control Plane consists of these services (Zone 1):
- API Gateway + AuthN (OIDC)
- NL Intelligence Service
- Orchestrator + Workflow Engine
- Scope Guard (Policy Decision Point)
- Approval Service
- Audit Service
- Report Service
- PostgreSQL + Redis + Object Store + Vault

Hermes runs in isolated **Agent Cells** (Zone 2) — one per engagement — with a `secops-mcp` sidecar acting as Policy Enforcement Point.

## Consequences

### Positive
- Clear separation of concerns: Hermes = runtime, Control Plane = policy
- Authorization decisions are auditable and tamper-evident
- Can upgrade/swap Hermes without touching policy logic
- Multi-tenant isolation at infrastructure level (K8s namespaces, NetworkPolicy)
- Hermes configuration drift cannot bypass authorization

### Negative
- More operational complexity (multiple services)
- Latency overhead for policy checks (mitigated by local Scope Guard cache)
- Need to maintain HermesRuntime adapter for version compatibility

## Alternatives Considered
1. **Embed authorization in Hermes plugins** — Rejected: Hermes plugins run inside agent process; no containment guarantee.
2. **Use Hermes config for tool allowlists only** — Rejected: Per-caller capabilities not modelled; no approval flow; no audit chain.
3. **Fork Hermes and add authz internally** — Rejected: High maintenance burden; diverges from upstream; loses MIT licensing benefits.

## References
- Spec: Section 1 (Executive Summary), Section 2.4 (Critical Findings), Section 4 (System Architecture)
- Hermes Security Policy: "nothing inside the agent process constitutes containment"