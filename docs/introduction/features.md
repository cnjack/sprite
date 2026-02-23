# Features

## AI Image Generation

### Text-to-Image
Generate sprites from natural language descriptions:

```json
{
  "prompt": "A pixel art wizard with magic staff",
  "style": "pixel-art",
  "sprite_count": 4
}
```

### Supported Styles
| Style | Description |
|-------|-------------|
| pixel-art | 8-bit/16-bit retro style |
| realistic | Photorealistic rendering |
| cartoon | Animated cartoon style |
| isometric | 2.5D perspective |

### Seed-Based Reproducibility
Use seeds for consistent results:
```json
{
  "use_seed": true,
  "seed": 42
}
```

### Image-to-Image Consistency
Generate subsequent frames using reference images:
```json
{
  "use_image_to_image": true,
  "image_to_image_strength": 0.75
}
```

## Image Processing

### Background Removal
- Automatic white background removal
- RGBA transparency output
- AI-based edge detection

### Sprite Sheet Layout
- Automatic optimal grid calculation
- Column/row optimization
- Metadata generation

### Output Format
- PNG with RGBA
- Configurable dimensions
- 16x16 to 2048x2048 pixels

## Quality Assessment

### Frame Consistency
- **SSIM** (Structural Similarity Index)
- **PSNR** (Peak Signal-to-Noise Ratio)
- Thresholds: SSIM > 0.8, PSNR > 25dB

### Alpha Quality
- Consistency score
- Edge quality
- Halo artifact detection

### Color Consistency
- Histogram similarity
- Brightness variance
- Palette consistency

### Quality Levels
| Level | Criteria |
|-------|----------|
| excellent | All metrics pass with high scores |
| good | All metrics pass |
| acceptable | Minor issues detected |
| poor | Significant issues |

## Project & Asset Management

### Projects
Organize related sprites:
```bash
POST /v1/projects
{"name": "My Game", "description": "Character sprites"}
```

### Assets
Individual sprite sheets within projects:
```bash
POST /v1/projects/{id}/assets
{"name": "Knight Walk", "prompt": "knight walking animation"}
```

### Status Tracking
| Status | Description |
|--------|-------------|
| processing | Generation started |
| generating | AI creating images |
| processing_images | Post-processing |
| generating_code | Creating code output |
| completed | Ready for download |
| failed | Error occurred |

## Rate Limiting

Default limits:
- 100 requests per 60 seconds
- Configurable via environment

## Authentication

Optional API key authentication:
```bash
SPRITE_AUTH_ENABLED=true
SPRITE_API_KEYS=key1,key2,key3
```

Request header:
```
X-API-Key: your_api_key
```

## Storage

### SQLite Database
- Project metadata
- Asset metadata
- Generation status

### File Storage
- Generated sprite sheets
- Organized by request ID
- PNG format
