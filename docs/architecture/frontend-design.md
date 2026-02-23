# Frontend Design Document

## Document Information

| Property | Value |
|----------|-------|
| Version | 1.0 |
| Status | Draft |
| Last Updated | 2026-02-20 |

## 1. Overview

### 1.1 Purpose

This document outlines the design for a comprehensive frontend admin dashboard for the Sprite AI Sprite Sheet Generator. The application provides a web-based interface for sprite generation, asset management, and project management with a distinctive pixel-art inspired UI design.

### 1.2 Target Users

- Game developers using the Sprite API
- Asset managers organizing sprite collections
- Project leads tracking sprite generation progress

### 1.3 Key Features

- AI-powered sprite generation with real-time preview
- Project and asset management
- PixiJS-based sprite animation preview
- Pixel-art themed UI design

## 2. Technology Stack

| Category | Technology | Rationale |
|----------|------------|-----------|
| Framework | Vue 3.4+ | Composition API, TypeScript support |
| Build Tool | Vite 5.x | Fast HMR, modern bundling |
| Language | TypeScript 5.x | Type safety, better DX |
| State Management | Pinia | Vue 3 official recommendation |
| Routing | Vue Router 4 | Official router solution |
| HTTP Client | Axios | Interceptor support, wide adoption |
| CSS Framework | UnoCSS | Atomic CSS + custom pixel theme |
| Sprite Preview | PixiJS 7 | High-performance 2D rendering |
| Utilities | @vueuse/core, dayjs, prismjs | Practical utilities |

## 3. Project Structure

```
frontend/
├── src/
│   ├── api/                    # API Layer
│   │   ├── index.ts            # Axios configuration
│   │   ├── types.ts            # TypeScript types
│   │   ├── generate.ts         # Generation API
│   │   ├── assets.ts           # Assets API
│   │   └── projects.ts         # Projects API
│   │
│   ├── assets/styles/          # Styles
│   │   ├── pixel-theme.css     # Pixel theme variables
│   │   ├── pixel-components.css# Pixel component styles
│   │   └── animations.css      # Pixel animations
│   │
│   ├── components/
│   │   ├── common/             # Base components
│   │   │   ├── PixelButton.vue
│   │   │   ├── PixelCard.vue
│   │   │   ├── PixelInput.vue
│   │   │   ├── PixelSelect.vue
│   │   │   ├── PixelModal.vue
│   │   │   └── PixelLoader.vue
│   │   ├── layout/             # Layout components
│   │   ├── generator/          # Generator components
│   │   ├── preview/            # Preview components (PixiJS)
│   │   ├── assets/             # Asset components
│   │   └── projects/           # Project components
│   │
│   ├── composables/            # Composable functions
│   │   ├── usePolling.ts       # Status polling
│   │   └── useToast.ts         # Toast notifications
│   │
│   ├── stores/                 # Pinia stores
│   │   ├── auth.ts             # API Key management
│   │   ├── generator.ts        # Generator state
│   │   ├── assets.ts           # Assets state
│   │   └── projects.ts         # Projects state
│   │
│   ├── views/                  # Page views
│   │   ├── HomeView.vue        # Dashboard
│   │   ├── GeneratorView.vue   # Generator
│   │   ├── ProjectsView.vue    # Project list
│   │   ├── ProjectDetailView.vue
│   │   ├── AssetsView.vue      # Asset list
│   │   └── AssetDetailView.vue # Asset preview
│   │
│   └── router/index.ts         # Router configuration
│
└── vite.config.ts
```

## 4. Page Specifications

### 4.1 HomeView (Dashboard)

The main landing page providing an overview of the system.

**Components:**
- Statistics cards displaying: Project count, Asset count, Today's generations
- Recent assets list with quick preview
- Quick action buttons for common tasks

**Layout:**
```
┌─────────────────────────────────────────────────────────┐
│  Dashboard                                               │
├─────────────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ Projects │  │  Assets  │  │ Generated│              │
│  │    12    │  │    48    │  │   Today  │              │
│  └──────────┘  └──────────┘  └──────────┘              │
│                                                         │
│  Recent Assets                          Quick Actions   │
│  ┌─────────────────────────────┐       ┌─────────────┐ │
│  │ [thumb] asset_name.png      │       │ + New Sprite│ │
│  │ [thumb] character_walk.png  │       │ + New Project│ │
│  │ [thumb] enemy_idle.png      │       │ View All    │ │
│  └─────────────────────────────┘       └─────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### 4.2 GeneratorView (Sprite Generator)

The core feature page for creating new sprites.

**Components:**
- Prompt input with example suggestions
- Style selector (pixel-art/realistic/cartoon/isometric)
- Size configuration (16x16 to 2048x2048)
- Advanced options (seed, transparent background, image-to-image strength)
- Real-time preview with animation controls
- Generation progress display with status polling

**Layout:**
```
┌─────────────────────────────────────────────────────────┐
│  Sprite Generator                                        │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────────────┐  ┌───────────────────────┐ │
│  │ Prompt                  │  │ Preview               │ │
│  │ ┌─────────────────────┐ │  │                       │ │
│  │ │ A knight character  │ │  │   [PixiJS Canvas]     │ │
│  │ │ with sword...       │ │  │                       │ │
│  │ └─────────────────────┘ │  │   [▶] [⏸] [⏹] [🔄]   │ │
│  │                         │  │   Frame: 1/8  FPS: 12 │ │
│  │ Style: [Pixel Art ▼]   │  └───────────────────────┘ │
│  │ Size:  [64x64    ▼]    │                            │
│  │                         │  Progress                  │
│  │                         │  ████████░░░░ 65%         │
│  │ [Advanced Options...]   │  Status: Generating...    │
│  │                         │                            │
│  │ [    Generate Sprite  ] │                            │
│  └─────────────────────────┘                            │
└─────────────────────────────────────────────────────────┘
```

### 4.3 ProjectsView (Project List)

Displays all projects in a grid layout.

**Components:**
- Project card grid
- Create/Edit/Delete project actions
- Search and filter functionality

### 4.4 ProjectDetailView (Project Details)

Shows detailed information about a specific project.

**Components:**
- Project information display
- Project assets list
- Create new asset button

### 4.5 AssetsView (Asset List)

Lists all assets across projects.

**Components:**
- Asset grid with thumbnails
- Filter by project
- Sort options
- Batch actions

### 4.6 AssetDetailView (Asset Details/Preview)

Detailed view of a single asset with full preview capabilities.

**Components:**
- PixiJS animation preview with full controls
- Play/Pause/Frame navigation controls
- Asset metadata display
- Quality metrics visualization
- Download sprite sheet button

**Preview Controls:**
```
┌─────────────────────────────────────────────────────────┐
│  Asset: knight_idle.png                                  │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────┐│
│  │                                                      ││
│  │              [PixiJS Animation Canvas]               ││
│  │                                                      ││
│  └─────────────────────────────────────────────────────┘│
│                                                          │
│  Controls:  [◀◀] [▶/⏸] [▶▶]  |  Frame: 4/8  |  FPS: 12  │
│                                                          │
│  Metadata                                                  │
│  ┌──────────────────┐                                     │
│  │ Size: 256x256    │                                     │
│  │ Frames: 8        │                                     │
│  │ Quality: 0.92    │                                     │
│  │ Created: 2026... │                                     │
│  └──────────────────┘                                     │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## 5. Pixel Art Theme System

### 5.1 Color Palette

Based on PICO-8 inspired palette for authentic retro gaming feel.

```css
:root {
  /* Background Colors */
  --pixel-bg-dark: #1a1c2c;
  --pixel-bg-medium: #333c57;
  --pixel-bg-light: #566c86;

  /* Primary Colors */
  --pixel-primary: #29adff;
  --pixel-secondary: #00e436;
  --pixel-accent: #ffec27;

  /* Semantic Colors */
  --pixel-danger: #ff004d;
  --pixel-warning: #ffcc00;
  --pixel-success: #00e436;

  /* Text Colors */
  --pixel-text: #fff1e8;
  --pixel-text-muted: #c2c3c7;

  /* Border Colors */
  --pixel-border: #5f574f;
  --pixel-border-light: #7a756d;
}
```

### 5.2 Core Style Characteristics

| Feature | Implementation |
|---------|----------------|
| Pixel Borders | 4px solid borders + pixelated shadows |
| Pixel Fonts | "Press Start 2P" / Custom pixel fonts |
| Anti-aliasing | Disabled: `image-rendering: pixelated` |
| Retro Effects | Scanlines, pixel抖动 (dithering) animations |
| Interaction Feedback | Pixel offset effect on button press |

### 5.3 Component Styling Examples

**Pixel Button:**
```css
.pixel-button {
  border: 4px solid var(--pixel-border);
  background: var(--pixel-primary);
  color: var(--pixel-text);
  font-family: 'Press Start 2P', cursive;
  font-size: 12px;
  padding: 12px 24px;
  box-shadow:
    4px 4px 0 var(--pixel-border),
    inset -4px -4px 0 rgba(0, 0, 0, 0.2);
  transition: transform 0.1s;
}

.pixel-button:active {
  transform: translate(4px, 4px);
  box-shadow: none;
}
```

**Pixel Card:**
```css
.pixel-card {
  border: 4px solid var(--pixel-border);
  background: var(--pixel-bg-medium);
  box-shadow: 8px 8px 0 var(--pixel-bg-dark);
}
```

**Pixel Input:**
```css
.pixel-input {
  border: 4px solid var(--pixel-border);
  background: var(--pixel-bg-dark);
  color: var(--pixel-text);
  font-family: 'Press Start 2P', cursive;
}

.pixel-input:focus {
  border-color: var(--pixel-primary);
  box-shadow: 0 0 0 4px rgba(41, 173, 255, 0.3);
}
```

### 5.4 Animation Effects

```css
/* Pixel shimmer animation */
@keyframes pixel-shimmer {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

/* Scanline effect */
@keyframes scanline {
  0% { transform: translateY(-100%); }
  100% { transform: translateY(100vh); }
}

/* Pixel bounce */
@keyframes pixel-bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-4px); }
}
```

## 6. API Integration

### 6.1 Backend Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/generate` | POST | Create generation request |
| `/v1/requests/{id}` | GET | Query generation status |
| `/v1/requests/{id}/download` | GET | Download sprite sheet |
| `/v1/projects` | GET/POST | List/Create projects |
| `/v1/projects/{id}` | GET/PATCH/DELETE | Get/Update/Delete project |
| `/v1/projects/{id}/assets` | GET/POST | List/Create project assets |
| `/v1/assets` | GET | List all assets |
| `/v1/assets/{id}` | GET/DELETE | Get/Delete asset |
| `/v1/assets/{id}/download` | GET | Download asset |

### 6.2 Authentication

- **Method:** API Key via header
- **Header:** `X-API-Key: <your-api-key>`
- **Configuration:** User can set API Key in settings page
- **Storage:** Persisted in localStorage

### 6.3 Axios Configuration

```typescript
// api/index.ts
import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for auth
api.interceptors.request.use((config) => {
  const apiKey = localStorage.getItem('api_key');
  if (apiKey) {
    config.headers['X-API-Key'] = apiKey;
  }
  return config;
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized
    }
    return Promise.reject(error);
  }
);

export default api;
```

### 6.4 Status Polling

Generation requests are processed asynchronously. The frontend polls the status endpoint until completion.

```typescript
// composables/usePolling.ts
export function usePolling(requestId: Ref<string | null>) {
  const status = ref<GenerationStatus>('pending');
  const progress = ref(0);
  const result = ref<GenerationResult | null>(null);

  const startPolling = async () => {
    while (status.value !== 'completed' && status.value !== 'failed') {
      const response = await api.get(`/requests/${requestId.value}`);
      status.value = response.data.status;
      progress.value = response.data.progress || 0;

      if (status.value === 'completed') {
        result.value = response.data;
      }

      await new Promise(resolve => setTimeout(resolve, 1000));
    }
  };

  return { status, progress, result, startPolling };
}
```

### 6.5 TypeScript Types

Types must match backend models defined in:
- `src/sprite/models/requests.py` - Request/Response models
- `src/sprite/models/asset.py` - Asset/Project models

```typescript
// api/types.ts

export type SpriteStyle = 'pixel-art' | 'realistic' | 'cartoon' | 'isometric';

export type GenerationStatus = 'pending' | 'processing' | 'completed' | 'failed';

export interface GenerationRequest {
  prompt: string;
  style: SpriteStyle;
  width: number;
  height: number;
  num_frames: number;
  seed?: number;
  transparent_background?: boolean;
  image_to_image_strength?: number;
}

export interface GenerationResponse {
  id: string;
  status: GenerationStatus;
  progress: number;
  created_at: string;
  updated_at: string;
  result?: {
    sprite_sheet_url: string;
    frames: number;
    width: number;
    height: number;
  };
  error?: string;
}

export interface Project {
  id: string;
  name: string;
  description?: string;
  created_at: string;
  updated_at: string;
  asset_count: number;
}

export interface Asset {
  id: string;
  project_id: string;
  name: string;
  sprite_sheet_url: string;
  frames: number;
  width: number;
  height: number;
  fps: number;
  quality_score: number;
  created_at: string;
  metadata?: Record<string, unknown>;
}
```

## 7. State Management

### 7.1 Pinia Stores Structure

**Auth Store:**
```typescript
// stores/auth.ts
export const useAuthStore = defineStore('auth', {
  state: () => ({
    apiKey: localStorage.getItem('api_key') || '',
  }),
  actions: {
    setApiKey(key: string) {
      this.apiKey = key;
      localStorage.setItem('api_key', key);
    },
    clearApiKey() {
      this.apiKey = '';
      localStorage.removeItem('api_key');
    },
  },
});
```

**Generator Store:**
```typescript
// stores/generator.ts
export const useGeneratorStore = defineStore('generator', {
  state: () => ({
    currentRequest: null as GenerationRequest | null,
    status: 'idle' as GenerationStatus | 'idle',
    progress: 0,
    result: null as GenerationResponse | null,
  }),
  actions: {
    async generate(request: GenerationRequest) {
      this.status = 'pending';
      this.progress = 0;
      const response = await generateApi.create(request);
      return response.data;
    },
  },
});
```

### 7.2 State Persistence

Critical state persisted to localStorage:
- API Key (auth store)
- User preferences (theme, grid view settings)
- Draft generation requests

## 8. Routing Configuration

```typescript
// router/index.ts
import { createRouter, createWebHistory } from 'vue-router';

const routes = [
  {
    path: '/',
    name: 'home',
    component: () => import('@/views/HomeView.vue'),
  },
  {
    path: '/generator',
    name: 'generator',
    component: () => import('@/views/GeneratorView.vue'),
  },
  {
    path: '/projects',
    name: 'projects',
    component: () => import('@/views/ProjectsView.vue'),
  },
  {
    path: '/projects/:id',
    name: 'project-detail',
    component: () => import('@/views/ProjectDetailView.vue'),
  },
  {
    path: '/assets',
    name: 'assets',
    component: () => import('@/views/AssetsView.vue'),
  },
  {
    path: '/assets/:id',
    name: 'asset-detail',
    component: () => import('@/views/AssetDetailView.vue'),
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
```

## 9. PixiJS Preview Implementation

### 9.1 Sprite Preview Component

Based on the reference implementation in `demo/index.html`:

```typescript
// components/preview/SpritePreview.vue
import * as PIXI from 'pixi.js';

export function useSpritePreview(container: Ref<HTMLElement | null>) {
  let app: PIXI.Application | null = null;
  let sprite: PIXI.AnimatedSprite | null = null;

  const initPixi = async () => {
    if (!container.value) return;

    app = new PIXI.Application({
      width: 512,
      height: 512,
      backgroundColor: 0x1a1c2c,
      antialias: false, // Pixel art - no antialiasing
    });

    container.value.appendChild(app.view as HTMLCanvasElement);
  };

  const loadSprite = async (spriteSheetUrl: string) => {
    const sheet = await PIXI.Assets.load(spriteSheetUrl);
    const textures = Object.values(sheet.textures);
    sprite = new PIXI.AnimatedSprite(textures);
    sprite.animationSpeed = 0.1;
    sprite.play();
    app?.stage.addChild(sprite);
  };

  const play = () => sprite?.play();
  const stop = () => sprite?.stop();
  const gotoFrame = (frame: number) => {
    if (sprite) sprite.currentFrame = frame;
  };
  const setFps = (fps: number) => {
    if (sprite) sprite.animationSpeed = fps / 60;
  };

  return { initPixi, loadSprite, play, stop, gotoFrame, setFps };
}
```

## 10. Implementation Phases

### Phase 1: Project Initialization
- Create Vite + Vue 3 + TypeScript project
- Install dependencies (Pinia, Vue Router, Axios, PixiJS, UnoCSS)
- Configure Vite (aliases, proxy)
- Create directory structure

### Phase 2: Pixel Style System
- Define pixel theme CSS variables
- Implement base pixel components (Button, Card, Input, Modal)
- Add pixel animation effects
- Import pixel fonts

### Phase 3: API Layer
- Define TypeScript types (matching backend models)
- Configure Axios instance + interceptors
- Implement API modules
- Implement status polling hook

### Phase 4: State Management
- Create Pinia stores (auth, generator, assets, projects)
- Implement state persistence (localStorage)

### Phase 5: Page Development
- Layout components (Header, Sidebar)
- Dashboard page
- Generator page (form + preview + polling)
- Project management pages
- Asset management pages
- Asset preview page (PixiJS)

### Phase 6: Optimization
- Responsive design adaptation
- Error handling
- Loading states
- Search and filtering

## 11. Validation Plan

### 11.1 Local Development Validation

```bash
# Start backend
uv run uvicorn src.sprite.main:app --reload

# Start frontend
cd frontend && pnpm dev
```

### 11.2 Feature Testing

| Feature | Test Case |
|---------|-----------|
| Sprite Generation | Input prompt → Generate → View result |
| Project Management | Create → Add assets → Delete |
| Asset Preview | Animation playback → Code copy → Download |

### 11.3 API Integration Testing

- Verify request/response type matching
- Verify authentication flow
- Verify polling logic

## 12. Project Location

The frontend application should be placed in a `frontend/` subdirectory:

```
sprite/
├── src/           # Python backend
├── frontend/      # Vue frontend (new)
│   ├── src/
│   ├── public/
│   └── package.json
├── demo/
└── docs/
```

## 13. Key Reference Files

| File | Purpose |
|------|---------|
| `src/sprite/models/requests.py` | Backend request/response models |
| `src/sprite/models/asset.py` | Backend asset/project models |
| `src/sprite/api/routes/assets.py` | API endpoints |
| `demo/index.html` | PixiJS sprite preview implementation |
| `docs/api/assets-api.md` | Complete API documentation |

## 14. Related Documents

- [HLD: High Level Design](hld.md)
- [ADR-002: API Design](adr/002-api-design.md)
- [Assets API Documentation](../api/assets-api.md)
