"""Configuration management using environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="SPRITE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_version: str = "0.1.0"

    # Image Generation API Configuration (OpenAI-compatible)
    image_api_key: str = ""
    image_api_url: str = "https://api.siliconflow.cn/v1/images/generations"
    image_model: str = "Qwen/Qwen-Image"

    # Vision Language (VL) Model Configuration
    # VL Model uses /chat/completions endpoint for image understanding
    vl_api_url: str = "https://api.siliconflow.cn/v1/chat/completions"
    vl_model: str = "Pro/moonshotai/Kimi-K2.5"

    # Gitee AI API Configuration (for Qwen-Image-Edit-2511)
    # This is an asynchronous API for image-to-image sprite sheet generation
    gitee_ai_api_key: str = ""
    gitee_ai_image_api_url: str = "https://ai.gitee.com/v1/async/images/edits"
    gitee_ai_task_api_url: str = "https://ai.gitee.com/api/v1/task"
    gitee_ai_image_model: str = "Qwen-Image-Edit-2511"

    # Gitee AI polling configuration
    gitee_ai_poll_interval: float = 2.0  # Seconds between status polls
    gitee_ai_max_poll_time: float = 300.0  # Maximum wait time (5 minutes)

    # Storage Configuration
    storage_type: str = "local"  # "local" or "s3"
    storage_path: str = "./data/generated"
    asset_data_path: str = "./data/assets"  # Path for project/asset metadata storage

    # S3 Configuration (for storage_type = "s3")
    # Also supports S3-compatible services like MinIO, RustFS, etc.
    s3_endpoint_url: str | None = None  # e.g., "http://localhost:9000" for MinIO/RustFS
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    s3_bucket: str | None = None
    s3_region: str = "us-east-1"
    s3_public_url: str | None = None  # Public URL base for accessing files

    # Legacy AWS S3 config (kept for backward compatibility)
    aws_s3_bucket: str | None = None
    aws_region: str = "us-east-1"

    # URL Configuration for reverse proxy
    # Used to generate public URLs for locally stored files
    public_url_base: str | None = None  # e.g., "https://sprite.example.com"
    use_x_forwarded_headers: bool = True  # Use X-Forwarded-* headers for URL generation

    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_period: int = 60

    # Authentication
    auth_enabled: bool = False
    api_keys: str = ""  # Comma-separated list of valid API keys
    secret_key: str = ""  # Secret key for JWT token signing

    # Processing Limits
    max_sprite_count: int = 256
    max_image_size: int = 2048
    default_timeout: int = 300

    # Retry Configuration
    retry_max_attempts: int = 3
    retry_min_wait: float = 2.0
    retry_max_wait: float = 30.0

    # Image Generation Configuration
    image_response_format: str = "b64_json"  # "b64_json" or "url"
    image_default_size: str = "1024x1024"
    image_default_steps: int = 20
    image_default_guidance: float = 7.5

    # Seed Configuration for Consistent Generation
    use_fixed_seed: bool = True
    default_seed: int = 42

    # Image-to-Image Configuration
    image_to_image_strength: float = 0.75  # How much to transform the reference image

    # Gitee AI Image Generation Configuration
    gitee_ai_default_steps: int = 50
    gitee_ai_default_guidance: float = 1.0


# Global settings instance
settings = Settings()
