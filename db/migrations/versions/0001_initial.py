"""Initial schema for SecOps Assistant

Revision ID: 0001_initial
Revises:
Create Date: 2026-11-25
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Custom types
    op.execute("CREATE TYPE op_class AS ENUM ('C0', 'C1', 'C2', 'C3', 'C4', 'LAB', 'PROHIBITED')")
    op.execute("CREATE TYPE verdict AS ENUM ('allow', 'deny', 'approval_required')")

    # Organizations
    op.create_table(
        "organizations",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )

    # Users
    op.create_table(
        "users",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.Text(), nullable=False, unique=True),
        sa.Column("full_name", sa.Text()),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["org_id"], ["organizations.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_users_org_id", "users", ["org_id"])

    # Engagements
    op.create_table(
        "engagements",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("status", sa.Text(), nullable=False, server_default=sa.text("'draft'")),
        sa.Column("window_start", sa.DateTime(timezone=True)),
        sa.Column("window_end", sa.DateTime(timezone=True)),
        sa.Column("max_rate_pps", sa.Integer()),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["org_id"], ["organizations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
    )
    op.create_index("ix_engagements_org_id", "engagements", ["org_id"])
    op.create_index("ix_engagements_status", "engagements", ["status"])

    # Scope snapshots
    op.create_table(
        "scope_snapshots",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("engagement_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("scope_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["engagement_id"], ["engagements.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
    )
    op.create_index("ix_scope_snapshots_engagement_id", "scope_snapshots", ["engagement_id"])

    # Conversations
    op.create_table(
        "conversations",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("engagement_id", postgresql.UUID(as_uuid=True)),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.Text()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["org_id"], ["organizations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["engagement_id"], ["engagements.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_conversations_org_id", "conversations", ["org_id"])
    op.create_index("ix_conversations_engagement_id", "conversations", ["engagement_id"])

    # Tasks
    op.create_table(
        "tasks",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("conversation_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("engagement_id", postgresql.UUID(as_uuid=True)),
        sa.Column("spec", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("spec_hash", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column(
            "operation_class",
            sa.Text(),
            nullable=False,
        ),
        sa.Column("confirmed_by", postgresql.UUID(as_uuid=True)),
        sa.Column("confirmed_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["conversation_id"], ["conversations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["engagement_id"], ["engagements.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["confirmed_by"], ["users.id"]),
    )
    op.create_index("ix_tasks_conversation_id", "tasks", ["conversation_id"])
    op.create_index("ix_tasks_engagement_id", "tasks", ["engagement_id"])
    op.create_index("ix_tasks_status", "tasks", ["status"])
    op.create_index("ix_tasks_operation_class", "tasks", ["operation_class"])

    # Subtasks
    op.create_table(
        "subtasks",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("task_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("ref", sa.Text(), nullable=False),
        sa.Column("agent", sa.Text(), nullable=False),
        sa.Column("goal", sa.Text(), nullable=False),
        sa.Column(
            "operation_class",
            sa.Text(),
            nullable=False,
        ),
        sa.Column("depends_on", postgresql.ARRAY(sa.Text()), nullable=False, server_default="{}"),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column(
            "budget", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="{}",
        ),
        sa.Column("result", postgresql.JSONB(astext_type=sa.Text())),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.ForeignKeyConstraint(["task_id"], ["tasks.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_subtasks_task_id", "subtasks", ["task_id"])
    op.create_unique_constraint("uq_subtasks_task_ref", "subtasks", ["task_id", "ref"])

    # Agent runs
    op.create_table(
        "agent_runs",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("subtask_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("agent", sa.Text(), nullable=False),
        sa.Column("hermes_version", sa.Text(), nullable=False),
        sa.Column("profile", sa.Text(), nullable=False),
        sa.Column("provider", sa.Text(), nullable=False),
        sa.Column("model", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("usage", postgresql.JSONB(astext_type=sa.Text())),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.ForeignKeyConstraint(["subtask_id"], ["subtasks.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_agent_runs_subtask_id", "agent_runs", ["subtask_id"])

    # Policy decisions
    op.create_table(
        "policy_decisions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("engagement_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("snapshot_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("actor_user_id", postgresql.UUID(as_uuid=True)),
        sa.Column("agent", sa.Text(), nullable=False),
        sa.Column("tool", sa.Text(), nullable=False),
        sa.Column(
            "op_class",
            sa.Text(),
            nullable=False,
        ),
        sa.Column(
            "verdict",
            sa.Text(),
            nullable=False,
        ),
        sa.Column("reasons", postgresql.ARRAY(sa.Text()), nullable=False, server_default="{}"),
        sa.Column("constraints", postgresql.JSONB(astext_type=sa.Text())),
        sa.Column("pinned_ips", postgresql.ARRAY(postgresql.INET())),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["engagement_id"], ["engagements.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["snapshot_id"], ["scope_snapshots.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["actor_user_id"], ["users.id"]),
    )
    op.create_index(
        "ix_policy_decisions_engagement_id", "policy_decisions", ["engagement_id", "created_at"],
    )

    # Tool invocations
    op.create_table(
        "tool_invocations",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("decision_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("agent_run_id", postgresql.UUID(as_uuid=True)),
        sa.Column("tool", sa.Text(), nullable=False),
        sa.Column("args_redacted", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("result_hash", sa.Text()),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("duration_ms", sa.Integer()),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["decision_id"], ["policy_decisions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["agent_run_id"], ["agent_runs.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_tool_invocations_decision_id", "tool_invocations", ["decision_id"])

    # Approvals
    op.create_table(
        "approvals",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("engagement_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("task_id", postgresql.UUID(as_uuid=True)),
        sa.Column("requested_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("action_hash", sa.Text(), nullable=False),
        sa.Column("action_card", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("quorum", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("status", sa.Text(), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["org_id"], ["organizations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["engagement_id"], ["engagements.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["task_id"], ["tasks.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["requested_by"], ["users.id"]),
    )
    op.create_index("ix_approvals_org_id", "approvals", ["org_id"])
    op.create_index("ix_approvals_engagement_id", "approvals", ["engagement_id"])
    op.create_index("ix_approvals_status", "approvals", ["status"])

    # Approval decisions
    op.create_table(
        "approval_decisions",
        sa.Column("approval_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("approver_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("decision", sa.Text(), nullable=False),
        sa.Column("comment", sa.Text()),
        sa.Column(
            "decided_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["approval_id"], ["approvals.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["approver_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("approval_id", "approver_id"),
    )

    # Approval token use
    op.create_table(
        "approval_token_use",
        sa.Column(
            "jti",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("approval_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("decision_id", postgresql.UUID(as_uuid=True)),
        sa.Column(
            "used_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["approval_id"], ["approvals.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["decision_id"], ["policy_decisions.id"], ondelete="SET NULL"),
    )

    # Artifacts
    op.create_table(
        "artifacts",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("engagement_id", postgresql.UUID(as_uuid=True)),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("provenance", sa.Text(), nullable=False),
        sa.Column("media_type", sa.Text(), nullable=False),
        sa.Column("sha256", sa.Text(), nullable=False),
        sa.Column("size_bytes", sa.BigInteger(), nullable=False),
        sa.Column("storage_uri", sa.Text(), nullable=False),
        sa.Column("parent_artifact_id", postgresql.UUID(as_uuid=True)),
        sa.Column(
            "classification", sa.Text(), nullable=False, server_default=sa.text("'confidential'"),
        ),
        sa.Column("scan_status", sa.Text(), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("created_by", postgresql.UUID(as_uuid=True)),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["org_id"], ["organizations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["engagement_id"], ["engagements.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["parent_artifact_id"], ["artifacts.id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
    )
    op.create_index("ix_artifacts_org_id", "artifacts", ["org_id"])
    op.create_index("ix_artifacts_engagement_id", "artifacts", ["engagement_id"])
    op.create_index("ix_artifacts_sha256", "artifacts", ["sha256"])

    # Findings
    op.create_table(
        "findings",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("engagement_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("task_id", postgresql.UUID(as_uuid=True)),
        sa.Column("agent", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("severity", sa.Text(), nullable=False),
        sa.Column("confidence", sa.Numeric(3, 2), nullable=False),
        sa.Column("status", sa.Text(), nullable=False, server_default=sa.text("'open'")),
        sa.Column("cwe", postgresql.ARRAY(sa.Text()), nullable=False, server_default="{}"),
        sa.Column("attack_ids", postgresql.ARRAY(sa.Text()), nullable=False, server_default="{}"),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("remediation", sa.Text()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["engagement_id"], ["engagements.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["task_id"], ["tasks.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_findings_engagement_id", "findings", ["engagement_id"])
    op.create_index("ix_findings_task_id", "findings", ["task_id"])
    op.create_index("ix_findings_severity", "findings", ["severity"])

    # Finding evidence
    op.create_table(
        "finding_evidence",
        sa.Column("finding_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("artifact_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("locator", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["finding_id"], ["findings.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["artifact_id"], ["artifacts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("finding_id", "artifact_id", "locator"),
    )

    # Reports
    op.create_table(
        "reports",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("engagement_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("language", sa.Text(), nullable=False),
        sa.Column("template", sa.Text(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("artifact_id", postgresql.UUID(as_uuid=True)),
        sa.Column("created_by", postgresql.UUID(as_uuid=True)),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["engagement_id"], ["engagements.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["artifact_id"], ["artifacts.id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
    )
    op.create_index("ix_reports_engagement_id", "reports", ["engagement_id"])

    # Audit log - create sequence first
    op.execute("CREATE SEQUENCE audit_logs_seq_seq")

    op.create_table(
        "audit_logs",
        sa.Column(
            "seq",
            sa.BigInteger(),
            primary_key=True,
            server_default=sa.text("nextval('audit_logs_seq_seq'::regclass)"),
        ),
        sa.Column(
            "ts", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"),
        ),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("actor", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("event", sa.Text(), nullable=False),
        sa.Column("entity_type", sa.Text()),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True)),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("prev_hash", sa.LargeBinary(), nullable=False),
        sa.Column("record_hash", sa.LargeBinary(), nullable=False),
        sa.ForeignKeyConstraint(["org_id"], ["organizations.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_audit_logs_org_id", "audit_logs", ["org_id"])
    op.create_index("ix_audit_logs_ts", "audit_logs", ["ts"])

    # Revoke update/delete/truncate on audit_log
    op.execute("REVOKE UPDATE, DELETE, TRUNCATE ON audit_logs FROM PUBLIC")

    # Row Level Security policies
    op.execute("ALTER TABLE tasks ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON tasks
        USING (engagement_id IN (SELECT id FROM engagements WHERE org_id = current_setting('app.org_id')::uuid));
    """)

    op.execute("ALTER TABLE subtasks ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON subtasks
        USING (task_id IN (SELECT id FROM tasks WHERE engagement_id IN (SELECT id FROM engagements WHERE org_id = current_setting('app.org_id')::uuid)));
    """)

    op.execute("ALTER TABLE agent_runs ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON agent_runs
        USING (subtask_id IN (SELECT id FROM subtasks WHERE task_id IN (SELECT id FROM tasks WHERE engagement_id IN (SELECT id FROM engagements WHERE org_id = current_setting('app.org_id')::uuid))));
    """)

    op.execute("ALTER TABLE policy_decisions ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON policy_decisions
        USING (engagement_id IN (SELECT id FROM engagements WHERE org_id = current_setting('app.org_id')::uuid));
    """)

    op.execute("ALTER TABLE tool_invocations ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON tool_invocations
        USING (decision_id IN (SELECT id FROM policy_decisions WHERE engagement_id IN (SELECT id FROM engagements WHERE org_id = current_setting('app.org_id')::uuid)));
    """)

    op.execute("ALTER TABLE approvals ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON approvals
        USING (engagement_id IN (SELECT id FROM engagements WHERE org_id = current_setting('app.org_id')::uuid));
    """)

    op.execute("ALTER TABLE artifacts ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON artifacts
        USING (org_id = current_setting('app.org_id')::uuid);
    """)

    op.execute("ALTER TABLE findings ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON findings
        USING (engagement_id IN (SELECT id FROM engagements WHERE org_id = current_setting('app.org_id')::uuid));
    """)

    op.execute("ALTER TABLE reports ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON reports
        USING (engagement_id IN (SELECT id FROM engagements WHERE org_id = current_setting('app.org_id')::uuid));
    """)

    op.execute("ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY org_isolation ON audit_logs
        USING (org_id = current_setting('app.org_id')::uuid);
    """)


    # CHECK constraints for enum-like columns
    op.execute("""
        ALTER TABLE tasks ADD CONSTRAINT tasks_operation_class_check
        CHECK (operation_class IN ('C0', 'C1', 'C2', 'C3', 'C4', 'LAB', 'PROHIBITED'));
    """)
    op.execute("""
        ALTER TABLE subtasks ADD CONSTRAINT subtasks_operation_class_check
        CHECK (operation_class IN ('C0', 'C1', 'C2', 'C3', 'C4', 'LAB', 'PROHIBITED'));
    """)
    op.execute("""
        ALTER TABLE policy_decisions ADD CONSTRAINT policy_decisions_op_class_check
        CHECK (op_class IN ('C0', 'C1', 'C2', 'C3', 'C4', 'LAB', 'PROHIBITED'));
    """)
    op.execute("""
        ALTER TABLE policy_decisions ADD CONSTRAINT policy_decisions_verdict_check
        CHECK (verdict IN ('allow', 'deny', 'approval_required'));
    """)


def downgrade() -> None:
    # Drop RLS policies
    for table in [
        "audit_logs",
        "reports",
        "finding_evidence",
        "findings",
        "artifacts",
        "approvals",
        "tool_invocations",
        "policy_decisions",
        "agent_runs",
        "subtasks",
        "tasks",
        "conversations",
        "scope_snapshots",
        "engagements",
        "users",
        "organizations",
    ]:
        op.execute(f"DROP POLICY IF EXISTS org_isolation ON {table}")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")

    # Drop tables in reverse order
    op.drop_table("audit_logs")
    op.drop_table("reports")
    op.drop_table("finding_evidence")
    op.drop_table("findings")
    op.drop_table("artifacts")
    op.drop_table("approval_token_use")
    op.drop_table("approval_decisions")
    op.drop_table("approvals")
    op.drop_table("tool_invocations")
    op.drop_table("policy_decisions")
    op.drop_table("agent_runs")
    op.drop_table("subtasks")
    op.drop_table("tasks")
    op.drop_table("conversations")
    op.drop_table("scope_snapshots")
    op.drop_table("engagements")
    op.drop_table("users")
    op.drop_table("organizations")

    # Drop custom types
    op.execute("DROP TYPE IF EXISTS verdict")
    op.execute("DROP TYPE IF EXISTS op_class")