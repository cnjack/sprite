# High Level Design (HLD)

## Document Information

| Property | Value |
|----------|-------|
| Version | 1.0 |
| Status | Approved |
| Last Updated | 2026-02-19 |

## 1. System Overview

### 1.1 Purpose

Sprite is an AI-powered RESTful API for generating 2D sprite sheets. It provides:

- AI image generation from text prompts
- Background removal and transparency conversion
- Sprite sheet compilation from individual sprites
- Quality assessment with metrics
- Project and asset management

### 1.2 Scope

**In Scope:**
- RESTful API for sprite generation
- SiliconFlow AI API integration
- Image processing pipeline
- Quality assessment metrics
- Project/asset management with SQLite storage

**Out of Scope:**
- User authentication (Phase 2)
- Webhook notifications (Phase 3)
- Real-time WebSocket updates (Phase 3)
- Mobile SDKs

### 1.3 Key Stakeholders

| Role | Responsibility |
|------|----------------|
| Game Developers | API consumers |
| DevOps | Deployment and monitoring |
| QA | Testing and validation |

## 2. System Architecture

### 2.1 High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ Game Engine │  │  Web App    │  │  CLI / SDK              │  │
│  └──────┬──────┘  └──────┬──────┘  └───────────┬─────────────┘  │
└─────────┼────────────────┼─────────────────────┼────────────────┘
          │                │                     │
          └────────────────┼─────────────────────┘
                           │ HTTP/REST
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                       API Layer (FastAPI)                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ Generation  │  │   Assets    │  │      Health             │  │
│  │  Endpoints  │  │  Endpoints  │  │    Endpoints            │  │
│  └──────┬──────┘  └──────┬──────┘  └───────────┬─────────────┘  │
│         │                │                     │                 │
│  ┌──────▼────────────────▼─────────────────────▼──────────────┐ │
│  │              Middleware (Auth, Rate Limiting, Logging)      │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Business Logic Layer                          │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐  │
│  │ GenerationService│  │   AssetService   │  │QualityService │  │
│  └────────┬─────────┘  └────────┬─────────┘  └───────┬───────┘  │
└───────────┼─────────────────────┼────────────────────┼──────────┘
            │                     │                    │
            ▼                     ▼                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Integration Layer                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐   │
│  │ ImageClient  │  │ImageProcessor│  │   CodeGenerator      │   │
│  │ (SiliconFlow)│  │ (PIL/rembg)  │  │ (Go, C++, Godot...)  │   │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬───────────┘   │
└─────────┼─────────────────┼─────────────────────┼───────────────┘
          │                 │                     │
          ▼                 ▼                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Data Layer                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐   │
│  │AssetStorage  │  │  File Storage│  │   Configuration      │   │
│  │  (SQLite)    │  │   (Local)    │  │   (pydantic-settings)│   │
│  └──────────────┘  └──────────────┘  └──────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    External Services                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              SiliconFlow API                              │   │
│  │  • Image Generation (Qwen/Qwen-Image)                     │   │
│  │  • Vision Language Model (Kimi-K2.5)                      │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 Component Overview

| Component | Technology | Purpose |
|-----------|------------|---------|
| API Layer | FastAPI | HTTP endpoint handling |
| Generation Service | Python | Orchestrates generation workflow |
| Asset Service | Python | Manages projects and assets |
| Image Client | httpx | SiliconFlow API integration |
| Image Processor | Pillow, rembg | Image manipulation |
| Quality Service | scikit-image | Quality assessment metrics |
| Asset Storage | SQLite | Metadata persistence |
| File Storage | Local FS | Sprite sheet storage |

## 3. Data Flow

### 3.1 Sprite Generation Flow

```
┌────────┐     ┌────────┐     ┌────────┐     ┌────────┐     ┌────────┐
│ Client │     │  API   │     │ Service│     │ImageGen│     │ Process│
└───┬────┘     └───┬────┘     └───┬────┘     └───┬────┘     └───┬────┘
    │              │              │              │              │
    │ POST /generate             │              │              │
    ├─────────────▶│              │              │              │
    │              │ create_request              │              │
    │              ├─────────────▶│              │              │
    │              │              │              │              │
    │ 202 Accepted │              │              │              │
    │◀─────────────┤              │              │              │
    │              │              │ async task   │              │
    │              │              ├──────────────┼─────────────▶│
    │              │              │              │              │
    │              │              │ generate_images             │
    │              │              │─────────────▶│              │
    │              │              │              │              │
    │              │              │ images[]     │              │
    │              │              │◀─────────────┤              │
    │              │              │              │              │
    │              │              │ process_images              │
    │              │              │─────────────────────────────▶│
    │              │              │              │              │
    │              │              │ sprite_sheet │              │
    │              │              │◀─────────────────────────────┤
    │              │              │              │              │
    │ GET /requests/{id}          │              │              │
    ├─────────────▶│              │              │              │
    │              │ get_status   │              │              │
    │              ├─────────────▶│              │              │
    │ 200 + status │              │              │              │
    │◀─────────────┤              │              │              │
    │              │              │              │              │
```

### 3.2 Asset Management Flow

```
┌────────┐     ┌────────┐     ┌────────┐     ┌────────┐
│ Client │     │  API   │     │ Service│     │Storage │
└───┬────┘     └───┬────┘     └───┬────┘     └───┬────┘
    │              │              │              │
    │ POST /projects              │              │
    ├─────────────▶│              │              │
    │              │ create_project              │
    │              ├─────────────▶│              │
    │              │              │ INSERT       │
    │              │              ├─────────────▶│
    │              │              │              │
    │ 201 + project│              │              │
    │◀─────────────┤              │              │
    │              │              │              │
    │ POST /projects/{id}/assets  │              │
    ├─────────────▶│              │              │
    │              │ create_asset │              │
    │              ├─────────────▶│              │
    │              │              │ INSERT       │
    │              │              ├─────────────▶│
    │              │              │              │
    │              │              │ async gen    │
    │              │              ├──────────────┤
    │              │              │              │
    │ 202 + asset  │              │              │
    │◀─────────────┤              │              │
```

## 4. Deployment Architecture

### 4.1 Development Environment

```
┌─────────────────────────────────────┐
│         Developer Machine            │
│  ┌─────────────────────────────────┐│
│  │  uvicorn (localhost:8000)       ││
│  │  - FastAPI Application          ││
│  │  - SQLite Database              ││
│  │  - Local File Storage           ││
│  └─────────────────────────────────┘│
│  ┌─────────────────────────────────┐│
│  │  External: SiliconFlow API      ││
│  └─────────────────────────────────┘│
└─────────────────────────────────────┘
```

### 4.2 Production Environment (Future)

```
┌─────────────────────────────────────────────────────────────┐
│                        Load Balancer                         │
└────────────────────────────┬────────────────────────────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   API Server 1  │ │   API Server 2  │ │   API Server N  │
│   (FastAPI)     │ │   (FastAPI)     │ │   (FastAPI)     │
└────────┬────────┘ └────────┬────────┘ └────────┬────────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   PostgreSQL    │ │   Redis Cache   │ │   S3 Storage    │
│   (Metadata)    │ │   (Sessions)    │ │   (Files)       │
└─────────────────┘ └─────────────────┘ └─────────────────┘
```

## 5. Security Architecture

### 5.1 Current Security (Phase 1)

| Aspect | Implementation |
|--------|----------------|
| API Key | Optional via environment variable |
| Rate Limiting | slowapi middleware |
| Input Validation | Pydantic strict mode |
| Error Messages | Sanitized, no internal details |

### 5.2 Planned Security (Phase 2+)

| Aspect | Implementation |
|--------|----------------|
| Authentication | API Key header required |
| Authorization | Per-project permissions |
| HTTPS | TLS 1.3 required |
| Audit Logging | Request/response logging |

## 6. Scalability Considerations

### 6.1 Current Limits (Phase 1)

| Resource | Limit |
|----------|-------|
| Concurrent Requests | Limited by uvicorn workers |
| Storage | Local filesystem size |
| Database | SQLite (single writer) |
| API Calls | Rate limited by SiliconFlow |

### 6.2 Scaling Path

1. **Horizontal**: Add uvicorn workers, load balancer
2. **Database**: Migrate to PostgreSQL
3. **Storage**: Move to S3-compatible storage
4. **Caching**: Add Redis for request status

## 7. Related Documents

- [ADR-001: Technology Stack](adr/001-technology-stack.md)
- [ADR-002: API Design](adr/002-api-design.md)
- [ADR-003: Storage Strategy](adr/003-storage-strategy.md)
- [LLD: Low Level Design](lld.md)
