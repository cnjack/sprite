# Software Requirements Specification (SRS)

## Document Information

| Property | Value |
|----------|-------|
| Version | 1.0 |
| Status | Approved |
| Last Updated | 2026-02-19 |

## 1. Introduction

### 1.1 Purpose

This document specifies the requirements for **Sprite**, an AI-powered RESTful API for generating 2D game engine sprite sheets.

### 1.2 Scope

Sprite provides:
- AI image generation from text prompts
- Automatic background removal and transparency
- Sprite sheet compilation
- Quality assessment metrics
- Project and asset management

### 1.3 Definitions

| Term | Definition |
|------|------------|
| Sprite | A 2D bitmap image used in games |
| Sprite Sheet | A collection of sprites arranged in a grid |
| Asset | A generated sprite sheet with associated metadata |
| Project | A container for organizing related assets |

### 1.4 References

- [SiliconFlow API Documentation](https://docs.siliconflow.cn/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## 2. Functional Requirements

### 2.1 Sprite Generation

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-001 | System shall accept text prompts for sprite generation | HIGH | Implemented |
| FR-002 | System shall generate 1-256 sprites per request | HIGH | Implemented |
| FR-003 | System shall support sprite sizes from 16x16 to 2048x2048 | HIGH | Implemented |
| FR-004 | System shall support multiple art styles (pixel-art, realistic, cartoon, isometric) | HIGH | Implemented |
| FR-005 | System shall remove background and add transparency | HIGH | Implemented |
| FR-006 | System shall use seed for reproducible generation | MEDIUM | Implemented |
| FR-007 | System shall use image-to-image for frame consistency | MEDIUM | Implemented |

### 2.2 Sprite Sheet Creation

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-010 | System shall arrange sprites in optimal grid layout | HIGH | Implemented |
| FR-011 | System shall output PNG format with RGBA | HIGH | Implemented |
| FR-012 | System shall provide metadata (dimensions, columns, rows) | HIGH | Implemented |

### 2.3 Quality Assessment

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-030 | System shall measure frame consistency (SSIM/PSNR) | MEDIUM | Implemented |
| FR-031 | System shall measure alpha channel quality | MEDIUM | Implemented |
| FR-032 | System shall measure color consistency | MEDIUM | Implemented |
| FR-033 | System shall provide overall quality level | MEDIUM | Implemented |

### 2.5 Project & Asset Management

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-040 | System shall allow creating projects | HIGH | Implemented |
| FR-041 | System shall allow listing projects | HIGH | Implemented |
| FR-042 | System shall allow updating projects | HIGH | Implemented |
| FR-043 | System shall allow deleting projects | HIGH | Implemented |
| FR-044 | System shall allow creating assets within projects | HIGH | Implemented |
| FR-045 | System shall allow listing assets | HIGH | Implemented |
| FR-046 | System shall allow deleting assets | HIGH | Implemented |
| FR-047 | System shall track asset generation status | HIGH | Implemented |
| FR-048 | System shall allow downloading asset sprite sheets | HIGH | Implemented |

### 2.6 API Interface

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-050 | System shall provide RESTful API | HIGH | Implemented |
| FR-051 | System shall return 202 for async operations | HIGH | Implemented |
| FR-052 | System shall provide status polling | HIGH | Implemented |
| FR-053 | System shall provide OpenAPI documentation | HIGH | Implemented |
| FR-054 | System shall provide health check endpoint | HIGH | Implemented |

## 3. Non-Functional Requirements

### 3.1 Performance

| ID | Requirement | Target |
|----|-------------|--------|
| NFR-001 | API response time (non-generation) | < 100ms |
| NFR-002 | Sprite generation time (1 sprite) | < 30s |
| NFR-003 | Sprite generation time (16 sprites) | < 120s |
| NFR-004 | Concurrent requests supported | 100 |

### 3.2 Scalability

| ID | Requirement | Target |
|----|-------------|--------|
| NFR-010 | Projects supported | 10,000+ |
| NFR-011 | Assets per project | 1,000+ |
| NFR-012 | Horizontal scaling | Stateless design |

### 3.3 Reliability

| ID | Requirement | Target |
|----|-------------|--------|
| NFR-020 | API availability | 99.5% |
| NFR-021 | Request retry support | 3 retries |
| NFR-022 | Graceful degradation | Continue on non-critical failures |

### 3.4 Security

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| NFR-030 | API key authentication | MEDIUM | Implemented |
| NFR-031 | Rate limiting | HIGH | Implemented |
| NFR-032 | Input validation | HIGH | Implemented |
| NFR-033 | Error message sanitization | HIGH | Implemented |

### 3.5 Maintainability

| ID | Requirement | Target |
|----|-------------|--------|
| NFR-040 | Code coverage | > 80% |
| NFR-041 | Type checking | mypy strict |
| NFR-042 | Code style | ruff formatted |
| NFR-043 | Documentation coverage | All public APIs |

## 4. Interface Requirements

### 4.1 API Endpoints

#### Generation
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /v1/generate | Create generation request |
| GET | /v1/requests/{id} | Get request status |
| GET | /v1/requests/{id}/download | Download sprite sheet |
| GET | /v1/requests | List requests |

#### Projects
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /v1/projects | Create project |
| GET | /v1/projects | List projects |
| GET | /v1/projects/{id} | Get project |
| PATCH | /v1/projects/{id} | Update project |
| DELETE | /v1/projects/{id} | Delete project |

#### Assets
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /v1/projects/{id}/assets | Create asset |
| GET | /v1/projects/{id}/assets | List project assets |
| GET | /v1/assets | List all assets |
| GET | /v1/assets/{id} | Get asset |
| DELETE | /v1/assets/{id} | Delete asset |
| GET | /v1/assets/{id}/download | Download asset |

#### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /v1/health | Health check |
| GET | / | API info |

### 4.2 Request/Response Formats

All requests and responses use JSON format with UTF-8 encoding.

### 4.3 Error Response Format

```json
{
    "error": {
        "code": "ERROR_CODE",
        "message": "Description",
        "details": {}
    }
}
```

## 5. Constraints

### 5.1 Technical Constraints

| ID | Constraint |
|----|------------|
| TC-001 | Python 3.11+ required |
| TC-002 | SiliconFlow API key required for image generation |
| TC-003 | SQLite for metadata storage (MVP) |
| TC-004 | Local filesystem for sprite storage (MVP) |

### 5.2 Business Constraints

| ID | Constraint |
|----|------------|
| BC-001 | Rate limiting enforced per API key |
| BC-002 | Maximum 256 sprites per request |
| BC-003 | Maximum sprite size 2048x2048 |

## 6. Assumptions and Dependencies

### 6.1 Assumptions

- Clients can poll for request status
- SiliconFlow API is available and stable
- Local storage is sufficient for MVP scale

### 6.2 Dependencies

| Dependency | Type | Purpose |
|------------|------|---------|
| SiliconFlow API | External | AI image generation |
| FastAPI | Library | Web framework |
| Pillow | Library | Image processing |
| SQLite | Database | Metadata storage |

## 7. Acceptance Criteria

### 7.1 Sprint 1 (MVP)

- [x] Basic FastAPI application
- [x] SiliconFlow API integration
- [x] Image processing (background removal)
- [x] Request status tracking
- [x] Health check endpoint

### 7.2 Sprint 2 (Production Ready)

- [x] Rate limiting
- [x] API key authentication
- [x] Quality assessment integration
- [x] Project and asset management
- [x] SQLite storage

### 7.3 Sprint 3 (Advanced Features)

- [ ] Webhook notifications
- [ ] WebSocket real-time updates
- [ ] PostgreSQL migration
- [ ] S3 storage integration

## 8. Related Documents

- [HLD: High Level Design](hld.md)
- [LLD: Low Level Design](lld.md)
- [API Overview](../api/overview.md)
