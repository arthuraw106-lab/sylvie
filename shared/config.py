"""Shared configuration"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    VERSION: str = "0.1.0-dev"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:***@localhost:5432/sylvie"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Vault
    VAULT_ADDR: str = "http://localhost:8200"
    VAULT_TOKEN: str = "dev-root-token"

    # MinIO
    MINIO_ENDPOINT: str = "http://16.192.57.145:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "sylvie-artifacts"

    # Hermes
    HERMES_BASE_URL: str = "http://16.192.57.145:20128/v1"
    HERMES_API_KEY: str = ""
    HERMES_VERSION: str = "0.23.2"

    # Auth
    JWT_SECRET: str = "dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_MINUTES: int = 60
    OIDC_ISSUER: str = "http://localhost:8200/auth/realms/sylvie"
    OIDC_CLIENT_ID: str = "sylvie"
    OIDC_CLIENT_SECRET: str = ""

    # CORS
    CORS_ORIGINS: list[str] = ["*"]

    # Rate limiting
    RATE_LIMIT_RPS: int = 100
    RATE_LIMIT_BURST: int = 200

    # NLU
    GLOSSARY_PATH: str = "glossary/security_terms.yaml"
    NLU_CONFIDENCE_THRESHOLD_HIGH: float = 0.85
    NLU_CONFIDENCE_THRESHOLD_LOW: float = 0.60
    MAX_CLARIFICATION_QUESTIONS: int = 3

    # Approval
    APPROVAL_DEFAULT_QUORUM: int = 1
    APPROVAL_TOKEN_EXPIRY_MINUTES: int = 30
    APPROVAL_ACTION_CARD_TTL_HOURS: int = 24

    # Audit
    AUDIT_CHECKPOINT_INTERVAL_HOURS: int = 24
    AUDIT_WORM_STORAGE_PATH: str = "/mnt/worm/audit-checkpoints"

    # Report
    REPORT_DEFAULT_LANGUAGE: str = "fa"
    REPORT_FONT_FAMILY: str = "Vazirmatn"
    REPORT_TEMPLATE_VERSION: int = 1

    # Scope Guard
    SCOPE_MAX_CIDR_IPV4: int = 16
    SCOPE_MAX_CIDR_IPV6: int = 48
    SCOPE_ALLOW_LOOPBACK_IN_LAB: bool = False

    # Executor
    EXECUTOR_CPU_LIMIT: int = 2
    EXECUTOR_MEMORY_LIMIT: int = 4096
    EXECUTOR_DISK_LIMIT: int = 10240
    EXECUTOR_TIMEOUT_SECONDS: int = 3600
    EXECUTOR_OUTPUT_SIZE_LIMIT_MB: int = 100

    # Lab
    LAB_NETWORK_CIDR: str = "10.200.0.0/16"
    LAB_RANGE_LIFETIME_HOURS: int = 4


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
