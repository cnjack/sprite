# ADR-002: API Design - RESTful Async Pattern

## Status

Accepted

## Context

The sprite sheet generation API needs to handle long-running AI image generation tasks while remaining responsive. Typical generation takes 10-60 seconds per request.

## Decision

We will implement an **asynchronous request-response pattern** with the following characteristics:

### Request Flow
1. Client submits generation request via `POST /v1/generate`
2. Server returns `202 Accepted` with `request_id`
3. Server processes request in background
4. Client polls `GET /v1/requests/{id}` for status
5. Client downloads result via `GET /v1/requests/{id}/download`

### Response Codes
- `202 Accepted`: Request accepted for async processing
- `200 OK`: Synchronous operations (status check, download)
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation errors
- `429 Too Many Requests`: Rate limit exceeded

### Status Values
```python
class RequestStatus(str, Enum):
    PROCESSING = "processing"
    GENERATING = "generating"
    PROCESSING_IMAGES = "processing_images"
    GENERATING_CODE = "generating_code"
    COMPLETED = "completed"
    FAILED = "failed"
```

## Rationale

### Why Async Pattern?
- AI generation is inherently slow (10-60 seconds)
- HTTP timeouts would be problematic
- Allows progress tracking
- Enables background scaling

### Why Polling over Webhooks (MVP)?
- Simpler client implementation
- No need for public endpoint
- Easier testing
- Webhooks planned for Phase 3

### Why Polling over WebSocket?
- Simpler implementation
- Works with any HTTP client
- Lower server resource usage
- WebSocket planned for Phase 3

## API Endpoints

### Generation
```
POST /v1/generate              # Create generation request
GET  /v1/requests/{id}         # Get request status
GET  /v1/requests/{id}/download # Download sprite sheet
GET  /v1/requests              # List recent requests
```

### Project & Asset Management
```
POST   /v1/projects            # Create project
GET    /v1/projects            # List projects
GET    /v1/projects/{id}       # Get project
PATCH  /v1/projects/{id}       # Update project
DELETE /v1/projects/{id}       # Delete project

POST   /v1/projects/{id}/assets  # Create asset
GET    /v1/projects/{id}/assets  # List project assets
GET    /v1/assets              # List all assets
GET    /v1/assets/{id}         # Get asset
DELETE /v1/assets/{id}         # Delete asset
GET    /v1/assets/{id}/download # Download asset sprite sheet
```

### Health
```
GET /v1/health                 # Health check
GET /                          # API info
```

## Consequences

### Positive
- Non-blocking API
- Clear status progression
- Easy to implement retries
- Works with standard HTTP clients

### Negative
- Polling creates extra requests
- No real-time updates
- Client must manage polling logic

### Mitigations
- Add exponential backoff guidance
- Document recommended polling intervals
- Add webhook support in Phase 3

## Related

- [ADR-001: Technology Stack](001-technology-stack.md)
- [API Overview](../api/overview.md)
