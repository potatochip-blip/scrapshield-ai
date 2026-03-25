from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ScrapeShield AI"
    app_env: str = "development"
    app_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    # Core / Week 1
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_device: str = "cpu"
    max_content_chars: int = 50000
    duplicate_similarity_threshold: float = 0.92
    review_similarity_threshold: float = 0.80
    default_domain_reputation: float = 0.60
    text_ngram_size: int = 3

    vector_store_path: str = "data/vector_store.json"
    passport_store_path: str = "data/passports.jsonl"
    audit_log_path: str = "logs/audit.jsonl"
    domain_policy_path: str = "data/domain_policy.json"

    # License / policy
    secondary_license_resolver_enabled: bool = True

    policy_block_blocklisted_domain: bool = True
    policy_review_watchlisted_domain: bool = True
    policy_block_proprietary_license: bool = True
    policy_block_unknown_license: bool = False
    policy_max_block_duplicate_score: float = 0.92
    policy_max_review_duplicate_score: float = 0.80
    policy_min_provenance_confidence: float = 0.55

    # Week 2 persistence
    training_events_path: str = "data/training_events.jsonl"
    training_alerts_path: str = "data/training_alerts.jsonl"

    # Week 2 poison detector thresholds
    poison_repeat_token_review_threshold: float = 0.20
    poison_repeat_token_block_threshold: float = 0.35

    poison_top_token_concentration_review_threshold: float = 0.25
    poison_top_token_concentration_block_threshold: float = 0.40

    poison_low_entropy_review_threshold: float = 3.20
    poison_low_entropy_block_threshold: float = 2.60

    poison_control_char_review_threshold: float = 0.01
    poison_control_char_block_threshold: float = 0.03

    poison_base64_review_threshold: float = 0.55
    poison_base64_block_threshold: float = 0.80

    # Safe aliases
    poison_base64_like_review_threshold: float = 0.55
    poison_base64_like_block_threshold: float = 0.80

    # Week 2 gatekeeper thresholds
    training_guard_poison_review_threshold: float = 0.45
    training_guard_poison_block_threshold: float = 0.85
    training_guard_duplicate_review_threshold: float = 0.80
    training_guard_provenance_review_threshold: float = 0.55
    training_guard_provenance_block_threshold: float = 0.30
    training_guard_min_allow_trust_score: float = 75.0
    training_guard_review_threshold: float = 45.0
    training_guard_block_threshold: float = 75.0

    # Week 3 post-train thresholds
    posttrain_review_cosine_threshold: float = 0.88
    posttrain_partial_cosine_threshold: float = 0.96
    posttrain_verbatim_cosine_threshold: float = 0.985

    posttrain_review_ngram3_threshold: float = 0.35
    posttrain_partial_ngram5_threshold: float = 0.45
    posttrain_verbatim_ngram5_threshold: float = 0.85

    posttrain_review_span_threshold: float = 0.22
    posttrain_partial_span_threshold: float = 0.35
    posttrain_verbatim_span_threshold: float = 0.80

    posttrain_review_style_threshold: float = 0.88
    posttrain_high_style_threshold: float = 0.94

    # Week 3 Day 4 persistence
    posttrain_evaluations_path: str = "data/posttrain_evaluations.jsonl"
    posttrain_reports_path: str = "data/posttrain_reports.jsonl"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
