# ADR-003: Storage Strategy - SQLite + Local Files

## Status

Accepted

## Context

The sprite sheet generation system needs to store:
1. Project and asset metadata
2. Generated sprite sheet images
3. Request status and history

Storage requirements include:
- ACID compliance for metadata
- Efficient binary file storage
- Simple deployment and backup
- Future scalability to cloud storage

## Decision

We will use a **hybrid storage strategy**:

### Metadata Storage: SQLite
- Projects, assets, request status
- Relational data with foreign keys
- JSON serialization for complex fields

### File Storage: Local Filesystem
- Generated sprite sheets (PNG)
- Organized by request ID
- Configurable storage path

```python
# Configuration
storage_type: str = "local"
storage_path: str = "./data/generated"
asset_data_path: str = "./data/assets"
```

### Database Schema

```sql
-- Projects
CREATE TABLE projects (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Assets
CREATE TABLE assets (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    name TEXT NOT NULL,
    prompt TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'processing',
    sprite_sheet_url TEXT,
    metadata TEXT,  -- JSON
    code TEXT,      -- JSON
    quality_metrics TEXT,  -- JSON
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);
```

## Rationale

### Why SQLite over PostgreSQL (MVP)?
- Zero configuration
- No separate server process
- Single file backup
- Sufficient for <100K requests/day
- Easy migration path when needed

### Why Local Files over S3 (MVP)?
- No cloud costs during development
- Simpler deployment
- Fast local access
- Easy CDN integration later

### Why Hybrid over All-in-Database?
- Images are large (100KB-5MB)
- Database bloat with binaries
- File system optimized for large files
- Easier CDN integration

## Storage Paths

```
data/
├── generated/           # Sprite sheets by request ID
│   ├── {request_id}.png
│   └── ...
├── assets/              # Asset metadata database
│   └── assets.db
```

## Migration Path

### To PostgreSQL (Phase 2)
```python
# Abstract storage interface
class AssetStorage(Protocol):
    def create_project(...) -> Project: ...
    def get_asset(...) -> Asset | None: ...

# SQLite implementation
class SQLiteAssetStorage(AssetStorage): ...

# PostgreSQL implementation (future)
class PostgreSQLAssetStorage(AssetStorage): ...
```

### To S3/Cloud Storage (Phase 2)
```python
# Abstract file storage
class FileStorage(Protocol):
    async def save(...) -> str: ...
    async def get(...) -> bytes: ...

# Local implementation
class LocalFileStorage(FileStorage): ...

# S3 implementation (future)
class S3FileStorage(FileStorage): ...
```

## Consequences

### Positive
- Simple deployment
- No external dependencies
- Easy backup (copy files)
- ACID transactions for metadata

### Negative
- Not horizontally scalable
- Single server bottleneck
- Manual backup required

### Mitigations
- Document migration procedures
- Design storage abstraction layer
- Plan for PostgreSQL migration when scale demands

## Related

- [ADR-001: Technology Stack](001-technology-stack.md)
- [HLD: Storage Architecture](../hld.md)
