# Asset Management API

The Asset Management API provides endpoints for organizing sprite sheets into projects and assets.

## Overview

### Concepts

- **Project**: A container for organizing related sprite sheet assets
- **Asset**: A generated sprite sheet with associated metadata, code, and quality metrics

### Base URL

```
/v1/projects
/v1/assets
```

## Projects

### Create Project

**POST** `/v1/projects`

Create a new project to organize assets.

**Request Body:**
```json
{
    "name": "My Game Characters",
    "description": "Character sprites for my platformer game"
}
```

**Response:** `201 Created`
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "My Game Characters",
    "description": "Character sprites for my platformer game",
    "created_at": "2026-02-19T10:30:00Z",
    "updated_at": "2026-02-19T10:30:00Z"
}
```

### List Projects

**GET** `/v1/projects`

List all projects with asset counts.

**Response:** `200 OK`
```json
[
    {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "My Game Characters",
        "description": "Character sprites for my platformer game",
        "asset_count": 5,
        "created_at": "2026-02-19T10:30:00Z"
    }
]
```

### Get Project

**GET** `/v1/projects/{project_id}`

Get a specific project by ID.

**Response:** `200 OK`
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "My Game Characters",
    "description": "Character sprites for my platformer game",
    "created_at": "2026-02-19T10:30:00Z",
    "updated_at": "2026-02-19T10:30:00Z"
}
```

### Update Project

**PATCH** `/v1/projects/{project_id}`

Update project name or description.

**Request Body:**
```json
{
    "name": "Updated Name",
    "description": "Updated description"
}
```

**Response:** `200 OK`

### Delete Project

**DELETE** `/v1/projects/{project_id}`

Delete a project and all its assets.

**Response:** `204 No Content`

## Assets

### Create Asset

**POST** `/v1/projects/{project_id}/assets`

Create a new asset and start generation.

**Request Body:**
```json
{
    "name": "Wizard Character",
    "prompt": "A pixel art wizard with magic staff, 4-frame walk animation",
    "sprite_count": 4,
    "sprite_width": 32,
    "sprite_height": 32,
    "style": "pixel-art",
    "transparent_background": true,
    "output_formats": ["json", "go"]
}
```

**Response:** `202 Accepted`
```json
{
    "id": "asset-uuid-here",
    "project_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Wizard Character",
    "prompt": "A pixel art wizard with magic staff, 4-frame walk animation",
    "status": "processing",
    "created_at": "2026-02-19T10:35:00Z",
    "updated_at": "2026-02-19T10:35:00Z"
}
```

### List Project Assets

**GET** `/v1/projects/{project_id}/assets`

List all assets in a project.

**Response:** `200 OK`
```json
[
    {
        "id": "asset-uuid-here",
        "project_id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "Wizard Character",
        "status": "completed",
        "prompt_summary": "A pixel art wizard with magic staff...",
        "created_at": "2026-02-19T10:35:00Z"
    }
]
```

### List All Assets

**GET** `/v1/assets`

List all assets across all projects.

**Response:** `200 OK`

### Get Asset

**GET** `/v1/assets/{asset_id}`

Get full asset details including metadata and code.

**Response:** `200 OK`
```json
{
    "id": "asset-uuid-here",
    "project_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Wizard Character",
    "prompt": "A pixel art wizard with magic staff, 4-frame walk animation",
    "status": "completed",
    "sprite_sheet_url": "/v1/assets/asset-uuid-here/download",
    "metadata": {
        "format": "RGBA8888",
        "width": 128,
        "height": 32,
        "sprite_count": 4
    },
    "code": {
        "json": {"frames": [...]},
        "go": "package sprites\n\nconst ..."
    },
    "quality_metrics": {
        "overall_quality": "good",
        "passed": true
    },
    "created_at": "2026-02-19T10:35:00Z",
    "updated_at": "2026-02-19T10:36:00Z"
}
```

### Delete Asset

**DELETE** `/v1/assets/{asset_id}`

Delete an asset.

**Response:** `204 No Content`

### Download Asset

**GET** `/v1/assets/{asset_id}/download`

Download the sprite sheet PNG.

**Response:** `200 OK`
- Content-Type: `image/png`
- Body: Binary PNG data

## Asset Status

| Status | Description |
|--------|-------------|
| `processing` | Generation in progress |
| `completed` | Successfully generated |
| `failed` | Generation failed (check `error` field) |

## Request Parameters

### AssetCreate Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `name` | string | Yes | - | Asset name (1-100 chars) |
| `prompt` | string | Yes | - | Generation prompt (1-1000 chars) |
| `sprite_count` | int | No | 1 | Number of sprites (1-256) |
| `sprite_width` | int | No | 64 | Sprite width in pixels (16-2048) |
| `sprite_height` | int | No | 64 | Sprite height in pixels (16-2048) |
| `style` | string | No | "pixel-art" | Art style |
| `transparent_background` | bool | No | true | Remove background |
| `background_color` | string | No | "white" | Background color to remove |
| `output_formats` | [string] | No | ["json"] | Code formats to generate |
| `use_seed` | bool | No | true | Use seed for reproducibility |
| `seed` | int | No | random | Seed value |
| `use_image_to_image` | bool | No | true | Use I2I for consistency |

### Available Styles

- `pixel-art` - Pixel art style
- `realistic` - Realistic style
- `cartoon` - Cartoon style
- `isometric` - Isometric view

### Available Output Formats

- `json` - TexturePacker-compatible JSON
- `go` - Go constants
- `cpp` - C++ header
- `godot` - Godot GDScript
- `unity` - Unity C# script

## Error Responses

### Project Not Found
```json
{
    "detail": "Project {project_id} not found"
}
```

### Asset Not Found
```json
{
    "detail": "Asset {asset_id} not found"
}
```

### Asset Not Completed
```json
{
    "detail": "Asset {asset_id} is not completed (status: processing)"
}
```

## Example Workflow

```python
import httpx
import asyncio

async def create_game_assets():
    async with httpx.AsyncClient() as client:
        # 1. Create a project
        project = await client.post(
            "http://localhost:8000/v1/projects",
            json={"name": "Platformer Game"}
        ).json()
        project_id = project["id"]

        # 2. Create an asset
        asset = await client.post(
            f"http://localhost:8000/v1/projects/{project_id}/assets",
            json={
                "name": "Player Walk",
                "prompt": "Pixel art character walking animation, 4 frames",
                "sprite_count": 4,
                "sprite_width": 32,
                "sprite_height": 32,
                "style": "pixel-art",
                "output_formats": ["json", "go"]
            }
        ).json()
        asset_id = asset["id"]

        # 3. Poll for completion
        while True:
            asset = await client.get(
                f"http://localhost:8000/v1/assets/{asset_id}"
            ).json()
            if asset["status"] in ["completed", "failed"]:
                break
            await asyncio.sleep(2)

        # 4. Download sprite sheet
        if asset["status"] == "completed":
            sprite_sheet = await client.get(
                f"http://localhost:8000/v1/assets/{asset_id}/download"
            )
            with open("player_walk.png", "wb") as f:
                f.write(sprite_sheet.content)

            print("Downloaded sprite sheet!")
            print(f"Code: {asset['code']['go']}")

asyncio.run(create_game_assets())
```
