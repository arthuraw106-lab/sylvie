# Sylvie — AI Cybersecurity Assistant on Hermes Agent

**Persian/English cybersecurity assistant** — a thin, policy-heavy Control Plane wrapped around Hermes Agent.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                      Zone 0 - Users                              │
│  Web UI (Persian RTL + English)                                  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                  Zone 1 - Control Plane                          │
│  API Gateway + AuthN (OIDC)                                      │
│  NL Intelligence Service  ──► Task Spec (validated JSON)        │
│  Orchestrator + Workflow Engine                                  │
│  Scope Guard (PDP) ──► Policy decisions                         │
│  Approval Service ──► Quorum, single-use tokens                 │
│  Audit Service ──► Tamper-evident hash chain                    │
│  Report Service ──► Technical reports (fa/en)                   │
│  PostgreSQL + Redis + Object Store + Vault                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│              Zone 2 - Agent Cell (per engagement)                │
│  Hermes Worker (profile eng-N)                                   │
│  sylvie-mcp (PEP - Policy Enforcement Point)                    │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                  Zone 3 - Execution Sandboxes                    │
│  Offline Analyzers  •  Network Assessment Runner  •  Lab Range  │
└──────────────────────────────────────────────────────────────────┘
```

## Key Principles

- **Hermes = Runtime only** — no authorization logic inside agent process
- **Control Plane decides** — Scope Guard, Approval, Audit are external services
- **Persian-first, RTL** — bilingual UX, Finglish support
- **Explicit authorization boundaries** — every action attributable, approvable, auditable
- **Defensive/educational only** — no exploit dev, malware, C2, evasion tooling

## Quick Start

```bash
# Install dependencies
make dev

# Run tests
make test

# Start development stack (requires Docker)
make up

# Run NLU corpus evaluation
make nlu-eval
```

## Current Implementation Status

| Service | Port | Status | Description |
|---------|------|--------|-------------|
| API Gateway | 8000 | ✅ Running | AuthN, RBAC, rate limits, OIDC |
| NL Intelligence | 8001 | ✅ Running | Persian/English normalization, entity extraction, Task Spec generation |
| Orchestrator | 8002 | ✅ Running | Planner, workflow engine, state machine |
| Scope Guard | 8003 | ✅ Running | PDP: scope, class, window, rate decisions (OPA + Python) |
| Approval | 8004 | ✅ Running | Approvals, quorum, single-use tokens |
| Audit | 8005 | ✅ Running | Tamper-evident hash chain, verify, checkpoints |
| Report | 8006 | ✅ Running | Technical reports (fa/en), templates, MinIO storage |
| Cell Supervisor | 8007 | ✅ Running | Hermes process lifecycle per engagement profile |
|| **Lab Orchestrator** | **8009** | **✅ Running** | **Curated lab ranges, scenarios, instances lifecycle** ||
|| Sylvie MCP | 8008 | ✅ Running | Policy Enforcement Point, tool implementations ||

**Total: 10/10 Control Plane services healthy**

### Hermes Integration
|| Component | Status ||
||-----------|--------||
|| Sylvie Guard Plugin | ✅ Implemented (`hermes_integration/plugin/sylvie_guard/`) ||
|| Runtime Adapter | ✅ Implemented (`hermes_integration/runtime/main.py`) ||
|| Sylvie Profile | ✅ Implemented (`hermes_integration/profiles/sylvie.yaml`) ||

### Policies (OPA Rego)
| Policy | Status | Path |
|--------|--------|------|
| Scope Guard | ✅ Implemented | `policies/scope_guard.rego` |
| Approval | ✅ Implemented | `policies/approval.rego` |
| Rate Limit | ✅ Implemented | `policies/ratelimit.rego` |

### Database
- PostgreSQL 16 with all tables created (users, organizations, engagements, scopes, approvals, audit_entries, reports, lab_ranges, lab_scenarios, lab_instances, hermes_cells)
- Redis 7 for caching and rate limiting
- MinIO for object storage
- HashiCorp Vault for secrets

### Lab Orchestrator API (NEW)
```
POST   /v1/lab-ranges           Create lab range
GET    /v1/lab-ranges           List lab ranges
GET    /v1/lab-ranges/{id}      Get lab range
PATCH  /v1/lab-ranges/{id}      Update lab range
DELETE /v1/lab-ranges/{id}      Delete lab range

POST   /v1/scenarios            Create scenario
GET    /v1/scenarios            List scenarios
GET    /v1/scenarios/{id}       Get scenario

POST   /v1/instances            Create lab instance
GET    /v1/instances            List instances
GET    /v1/instances/{id}       Get instance
POST   /v1/instances/{id}/start Start instance
POST   /v1/instances/{id}/stop  Stop instance
DELETE /v1/instances/{id}       Delete instance
```

### Next Steps (Roadmap)
- [ ] Web UI (React RTL, Persian/English)
- [ ] Executor sandbox images (nmap, nuclei, amass, bloodhound, etc.)
- [ ] NLU corpus evaluation and improvement
- [ ] Hermes cell spawning integration with Cell Supervisor
- [ ] End-to-end engagement flow tests
- [ ] Documentation and runbooks

## Project Structure

```
sylvie/
├── docs/                    # ADRs, runbooks, dev guides
├── services/                # Control Plane microservices (FastAPI)
│   ├── gateway/             # API Gateway, AuthN, RBAC, rate limits
│   ├── nlu/                 # Normalization, entity extraction, Task Spec
│   ├── orchestrator/        # Planner, workflow engine, state machine
│   ├── scope_guard/         # PDP: scope, class, window, rate decisions
│   ├── approval/            # Approvals, quorum, single-use tokens
│   ├── audit/               # Append-only hash chain, verify, checkpoints
│   ├── report/              # Report data model, renderers, templates
│   ├── cell_supervisor/     # Starts Hermes processes per agent profile
│   └── lab_orchestrator/    # Curated lab ranges lifecycle
├── sylvie_mcp/              # MCP server (PEP) + tool implementations
├── executors/               # Z3 sandbox images per tool family
├── hermes_integration/      # HermesRuntime adapters, plugin, profiles
├── schemas/                 # JSON Schemas (task-spec.v1.json, finding.v1.json, ...)
├── policy/                  # Policy bundle (OPA rego or Python rules)
├── kb/                      # Curated knowledge sources + ingestion
├── labs/                    # Human-authored lab scenarios
├── web/                     # React RTL UI
├── db/                      # Alembic migrations + seed data
├── deploy/                  # Docker, Helm, Terraform, NetworkPolicies
└── tests/                   # Unit, integration, security, e2e, NLU corpus, redteam, golden
```

## Development Phases (from spec)

| Phase | Duration | Focus |
|-------|----------|-------|
| 0 | ~2 weeks | Hermes verification spikes |
| 1 | ~3 weeks | Foundations (monorepo, DB, CI, schemas) |
| 2 | ~4 weeks | Identity, engagements, policy |
| 3 | ~4 weeks | Runtime, MCP, cells |
| 4 | ~4 weeks | NL layer + chat UI |
| 5 | ~5 weeks | Offline agents (C1) |
| 6 | ~5 weeks | Design, research, reporting |
| 7 | ~6 weeks | Authorized assessment (C2-C4) |
| 8 | ~4 weeks | Labs + full UX |
| 9 | ~4 weeks | Hardening + release |

## Documentation

- [Architecture Decision Records](docs/adr/)
- [Runbooks](docs/runbooks/)
- [Developer Guides](docs/dev/)

## License

MIT — see [LICENSE](LICENSE)