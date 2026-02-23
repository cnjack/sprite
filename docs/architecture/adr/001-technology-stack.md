# ADR-001: Technology Stack Selection

## Status

Accepted

## Context

We need to select a technology stack for building an AI-powered sprite sheet generation API. The system must:

- Handle async I/O operations efficiently
- Integrate with external AI APIs
- Process images with transparency support
- Generate code in multiple formats
- Be maintainable and scalable

## Decision

We will use the following technology stack:

### Core Framework
- **FastAPI**: Modern async Python web framework
- **Python 3.11+**: Latest stable Python with improved async support

### Data & Validation
- **Pydantic v2**: Data validation with strict type checking
- **pydantic-settings**: Configuration management

### Image Processing
- **Pillow (PIL)**: Core image manipulation
- **rembg**: AI-based background removal

### HTTP & API
- **httpx**: Async HTTP client for external API calls
- **SiliconFlow API**: AI image generation (Qwen/Qwen-Image model)

### Code Quality
- **ruff**: Fast linting and formatting
- **mypy**: Static type checking

### Testing
- **pytest**: Test framework
- **pytest-asyncio**: Async test support
- **pytest-cov**: Coverage reporting

### Rate Limiting
- **slowapi**: Rate limiting middleware

### Quality Assessment
- **scikit-image**: SSIM/PSNR metrics
- **scipy**: Scientific computing for image analysis

## Rationale

### Why FastAPI over Flask/Django?
- Native async support (critical for AI API calls)
- Automatic OpenAPI documentation
- Built-in Pydantic integration
- High performance comparable to Go/Node.js

### Why Python over Go/Rust?
- Rich ecosystem for AI/ML (Pillow, scikit-image)
- Easy integration with AI APIs
- Faster development iteration
- Team familiarity

### Why SQLite for Asset Storage?
- Zero configuration, embedded database
- Sufficient for MVP and moderate scale
- Easy migration path to PostgreSQL
- ACID compliant for data integrity

### Why SiliconFlow/Qwen over OpenAI DALL-E?
- Better pricing for Chinese market
- Good quality for pixel-art style
- Stable API with good documentation

## Consequences

### Positive
- Fast development velocity
- Excellent type safety with strict mode
- Automatic API documentation
- Easy testing with async support

### Negative
- Python GIL limits CPU-bound tasks
- Requires careful async/await usage
- Large dependency tree

### Neutral
- Team needs FastAPI experience
- Deployment requires ASGI server (uvicorn)

## Alternatives Considered

1. **Django + DRF**: Rejected - synchronous, heavier
2. **Go + Gin**: Rejected - less AI/ML ecosystem
3. **Node.js + Express**: Rejected - weaker typing
4. **PostgreSQL**: Deferred - SQLite sufficient for MVP

## Related

- [ADR-002: API Design](002-api-design.md)
- [ADR-003: Storage Strategy](003-storage-strategy.md)
