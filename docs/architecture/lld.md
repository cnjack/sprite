# Low Level Design (LLD)

## Document Information

| Property | Value |
|----------|-------|
| Version | 1.0 |
| Status | Approved |
| Last Updated | 2026-02-19 |

## 1. Project Structure

```
sprite/
├── src/sprite/                    # Main package
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   │
│   ├── api/                       # API Layer
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── generate.py        # POST /v1/generate
│   │       ├── requests.py        # GET /v1/requests/{id}
│   │       ├── health.py          # GET /v1/health
│   │       └── assets.py          # Project & Asset management
│   │
│   ├── models/                    # Pydantic Models
│   │   ├── __init__.py
│   │   ├── requests.py            # Generation request/response
│   │   ├── quality.py             # Quality metrics
│   │   └── asset.py               # Project/Asset models
│   │
│   ├── services/                  # Business Logic
│   │   ├── __init__.py
│   │   ├── generation_service.py  # Orchestration
│   │   ├── image_client.py        # SiliconFlow integration
│   │   ├── image_processor.py     # Image processing
│   │   ├── code_generator.py      # Code generation
│   │   ├── quality_assessment_service.py
│   │   ├── asset_service.py       # Asset management
│   │   └── asset_storage.py       # SQLite storage
│   │
│   ├── core/                      # Core Configuration
│   │   ├── __init__.py
│   │   ├── config.py              # Settings
│   │   └── exceptions.py          # Custom exceptions
│   │
│   ├── auth/                      # Authentication
│   │   ├── __init__.py
│   │   └── api_key.py             # API key validation
│   │
│   └── utils/                     # Utilities
│       ├── __init__.py
│       └── image_helpers.py       # Image utilities
│
├── tests/                         # Test Suite
│   ├── conftest.py                # Fixtures
│   ├── test_api.py
│   ├── test_asset_storage.py
│   ├── test_asset_api.py
│   └── e2e/                       # End-to-end tests
│
├── docs/                          # Documentation
├── poc/                           # Proof of concepts
└── pyproject.toml                 # Project configuration
```

## 2. Module Specifications

### 2.1 API Routes

#### generate.py
```python
"""POST /v1/generate endpoint."""

@router.post("/generate", response_model=GenerationResponse, status_code=202)
@limiter.limit(f"{settings.rate_limit_requests}/{settings.rate_limit_period}seconds")
async def create_generation_request(
    request: Request,
    generation_request: GenerationRequest,
    background_tasks: BackgroundTasks,
    service: GenerationService = Depends(get_generation_service),
    _api_key: APIKeyDep = "",
) -> GenerationResponse:
    """Create sprite generation request."""
    ...
```

#### assets.py
```python
"""Project and Asset management endpoints."""

# Project endpoints
@router.post("/projects", response_model=Project, status_code=201)
async def create_project(...) -> Project: ...

@router.get("/projects", response_model=list[ProjectSummary])
async def list_projects(...) -> list[ProjectSummary]: ...

@router.get("/projects/{project_id}", response_model=Project)
async def get_project(...) -> Project: ...

@router.patch("/projects/{project_id}", response_model=Project)
async def update_project(...) -> Project: ...

@router.delete("/projects/{project_id}", status_code=204)
async def delete_project(...) -> None: ...

# Asset endpoints
@router.post("/projects/{project_id}/assets", response_model=Asset, status_code=202)
async def create_asset(...) -> Asset: ...

@router.get("/assets", response_model=list[AssetSummary])
async def list_all_assets(...) -> list[AssetSummary]: ...

@router.get("/assets/{asset_id}", response_model=Asset)
async def get_asset(...) -> Asset: ...

@router.delete("/assets/{asset_id}", status_code=204)
async def delete_asset(...) -> None: ...

@router.get("/assets/{asset_id}/download")
async def download_asset_sprite_sheet(...) -> Response: ...
```

### 2.2 Services

#### GenerationService
```python
class GenerationService:
    """Orchestrates sprite sheet generation workflow."""

    def __init__(
        self,
        image_client: ImageGenerationClient | None = None,
        image_processor: ImageProcessor | None = None,
        code_generator: CodeGenerator | None = None,
        quality_service: QualityAssessmentService | None = None,
    ) -> None: ...

    async def create_request(self, request: GenerationRequest) -> GenerationResponse:
        """Create new generation request."""
        ...

    async def get_status(self, request_id: str) -> RequestStatusResponse:
        """Get request status."""
        ...

    async def process_generation(
        self, request_id: str, request: GenerationRequest
    ) -> GenerationResult:
        """Process generation workflow (background task)."""
        # 1. Generate images using ImageClient
        # 2. Process images (background removal)
        # 3. Create sprite sheet
        # 4. Generate code
        # 5. Run quality assessment (optional)
        # 6. Save to storage
        ...

    async def get_sprite_sheet(self, request_id: str) -> bytes:
        """Retrieve sprite sheet image."""
        ...
```

#### AssetStorage
```python
class AssetStorage:
    """SQLite-based storage for projects and assets."""

    def __init__(self, db_path: str | None = None) -> None: ...

    # Project operations
    def create_project(self, name: str, description: str | None = None) -> Project: ...
    def get_project(self, project_id: str) -> Project | None: ...
    def update_project(self, project_id: str, name: str | None, description: str | None) -> Project | None: ...
    def delete_project(self, project_id: str) -> bool: ...
    def list_projects(self) -> list[ProjectSummary]: ...

    # Asset operations
    def create_asset(self, project_id: str, name: str, prompt: str) -> Asset: ...
    def get_asset(self, asset_id: str) -> Asset | None: ...
    def update_asset(self, asset: Asset) -> Asset: ...
    def delete_asset(self, asset_id: str) -> bool: ...
    def list_assets(self, project_id: str | None = None) -> list[AssetSummary]: ...
    def get_full_assets(self, project_id: str) -> list[Asset]: ...
```

#### ImageGenerationClient
```python
class ImageGenerationClient:
    """SiliconFlow API integration for image generation."""

    def __init__(self) -> None:
        self.client = httpx.AsyncClient(timeout=settings.default_timeout)

    async def generate_images(
        self,
        prompt: str,
        style: str,
        count: int,
        use_seed: bool = True,
        seed: int | None = None,
        use_image_to_image: bool = True,
    ) -> list[bytes]:
        """Generate images using SiliconFlow API."""
        ...

    async def _generate_single_image(
        self, prompt: str, style: str, seed: int | None = None
    ) -> bytes:
        """Generate a single image."""
        ...

    async def _generate_with_reference(
        self, prompt: str, style: str, reference_image: bytes, strength: float
    ) -> bytes:
        """Generate image using image-to-image."""
        ...
```

#### ImageProcessor
```python
class ImageProcessor:
    """Image processing operations."""

    async def make_background_transparent(
        self, image_bytes: bytes, background_color: str = "white"
    ) -> bytes:
        """Remove background and make transparent."""
        ...

    async def create_sprite_sheet(
        self,
        images: list[bytes],
        sprite_width: int,
        sprite_height: int,
    ) -> tuple[bytes, dict]:
        """Create sprite sheet from individual images."""
        ...

    def _calculate_layout(
        self, count: int, width: int, height: int
    ) -> tuple[int, int, int, int]:
        """Calculate optimal grid layout."""
        ...
```

#### CodeGenerator
```python
class CodeGenerator:
    """Generate code for multiple game engines."""

    async def generate_json_metadata(
        self, metadata: SpriteMetadata, frames: list[dict]
    ) -> dict:
        """Generate TexturePacker-compatible JSON."""
        ...

    async def generate_go_code(self, metadata: SpriteMetadata) -> str:
        """Generate Go constants for sprite dimensions."""
        ...

    async def generate_cpp_code(self, metadata: SpriteMetadata) -> str:
        """Generate C++ header with sprite definitions."""
        ...

    async def generate_godot_code(self, metadata: SpriteMetadata) -> str:
        """Generate Godot GDScript."""
        ...

    async def generate_unity_code(self, metadata: SpriteMetadata) -> str:
        """Generate Unity C# script."""
        ...
```

### 2.3 Models

#### GenerationRequest
```python
class GenerationRequest(BaseModel):
    """Request to generate a sprite sheet."""

    prompt: str = Field(min_length=1, max_length=1000)
    sprite_count: int = Field(ge=1, le=256, default=1)
    sprite_size: SpriteSize
    style: Style
    background_color: str = "white"
    transparent_background: bool = True
    output_formats: list[OutputFormat]
    quality_check: QualityCheckOptions | None = None
    use_seed: bool = True
    seed: int | None = None
    use_image_to_image: bool = True
    image_to_image_strength: float | None = None
```

#### Asset
```python
class Asset(BaseModel):
    """A sprite sheet asset belonging to a project."""

    id: str
    project_id: str
    name: str
    prompt: str
    status: AssetStatus
    sprite_sheet_url: str | None
    metadata: SpriteMetadata | None
    code: GeneratedCode | None
    quality_metrics: QualityMetrics | None
    error: str | None
    created_at: datetime
    updated_at: datetime
```

## 3. Database Schema

### 3.1 SQLite Tables

```sql
-- Projects table
CREATE TABLE projects (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Assets table
CREATE TABLE assets (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    name TEXT NOT NULL,
    prompt TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'processing',
    sprite_sheet_url TEXT,
    metadata TEXT,           -- JSON serialized SpriteMetadata
    code TEXT,               -- JSON serialized GeneratedCode
    quality_metrics TEXT,    -- JSON serialized QualityMetrics
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_assets_project_id ON assets(project_id);
CREATE INDEX idx_assets_status ON assets(status);
```

## 4. Configuration

### 4.1 Environment Variables

```bash
# API Configuration
SPRITE_API_HOST=0.0.0.0
SPRITE_API_PORT=8000
SPRITE_API_VERSION=0.1.0

# Image Generation API
SPRITE_IMAGE_API_KEY=your_key
SPRITE_IMAGE_API_URL=https://api.siliconflow.cn/v1/images/generations
SPRITE_IMAGE_MODEL=Qwen/Qwen-Image

# Vision Language Model
SPRITE_VL_API_URL=https://api.siliconflow.cn/v1/chat/completions
SPRITE_VL_MODEL=Pro/moonshotai/Kimi-K2.5

# Storage
SPRITE_STORAGE_TYPE=local
SPRITE_STORAGE_PATH=./data/generated
SPRITE_ASSET_DATA_PATH=./data/assets

# Rate Limiting
SPRITE_RATE_LIMIT_REQUESTS=100
SPRITE_RATE_LIMIT_PERIOD=60

# Authentication
SPRITE_AUTH_ENABLED=false
SPRITE_API_KEYS=

# Processing Limits
SPRITE_MAX_SPRITE_COUNT=256
SPRITE_MAX_IMAGE_SIZE=2048
SPRITE_DEFAULT_TIMEOUT=300

# Retry Configuration
SPRITE_RETRY_MAX_ATTEMPTS=3
SPRITE_RETRY_MIN_WAIT=2.0
SPRITE_RETRY_MAX_WAIT=30.0
```

### 4.2 Settings Class

```python
class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="SPRITE_",
        env_file=".env",
        extra="ignore",
    )

    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_version: str = "0.1.0"

    image_api_key: str = ""
    image_api_url: str = "https://api.siliconflow.cn/v1/images/generations"
    image_model: str = "Qwen/Qwen-Image"

    storage_type: str = "local"
    storage_path: str = "./data/generated"
    asset_data_path: str = "./data/assets"

    rate_limit_requests: int = 100
    rate_limit_period: int = 60

    auth_enabled: bool = False
    api_keys: str = ""

    max_sprite_count: int = 256
    max_image_size: int = 2048
    default_timeout: int = 300
```

## 5. Error Handling

### 5.1 Exception Classes

```python
class SpriteAPIException(Exception):
    """Base exception for sprite API."""
    def __init__(self, code: str, message: str, details: dict | None = None):
        self.code = code
        self.message = message
        self.details = details

class RequestNotFoundException(SpriteAPIException):
    """Request ID not found."""
    def __init__(self, request_id: str):
        super().__init__(
            code="REQUEST_NOT_FOUND",
            message=f"Request {request_id} not found",
        )

class ImageGenerationException(SpriteAPIException):
    """Image generation failed."""
    pass

class ImageProcessingException(SpriteAPIException):
    """Image processing failed."""
    pass
```

### 5.2 Error Response Format

```json
{
    "error": {
        "code": "ERROR_CODE",
        "message": "Human-readable error message",
        "details": {
            "field": "prompt",
            "constraint": "min_length=1"
        }
    }
}
```

## 6. Testing Strategy

### 6.1 Unit Tests
- Test each service in isolation
- Mock external dependencies
- Target: 80%+ coverage

### 6.2 Integration Tests
- Test API endpoints
- Test database operations
- Test with mock SiliconFlow API

### 6.3 E2E Tests
- Full workflow testing
- Mark with `@pytest.mark.e2e`
- Optional real API tests

## 7. Related Documents

- [HLD: High Level Design](hld.md)
- [ADR-001: Technology Stack](adr/001-technology-stack.md)
- [API Overview](../api/overview.md)
