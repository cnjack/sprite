# AI Agent Guidelines for Sprite Frontend

This document provides guidelines for AI agents (Claude Code, GitHub Copilot, etc.) working on this frontend codebase.

## Project Overview

**Sprite Frontend** is a Vue 3 web application for generating 2D game sprite sheets using AI.

### Key Facts
- **Package Manager**: `pnpm`
- **Node Version**: 20+
- **Framework**: Vue 3 + TypeScript
- **Build Tool**: Vite
- **Styling**: UnoCSS
- **State Management**: Pinia
- **Game Engine**: Pixi.js

## Quick Start

```bash
# Install dependencies
pnpm install

# Start development server (with API proxy to backend)
pnpm dev

# Build for production
pnpm build

# Preview production build
pnpm preview
```

The development server runs at `http://localhost:5173` with API proxy configured to `http://localhost:8000`.

## Project Structure

```
frontend/
├── src/
│   ├── main.ts              # Vue application entry
│   ├── App.vue              # Root component
│   ├── api/                 # API client modules
│   │   ├── index.ts         # Axios configuration
│   │   ├── generate.ts      # Generation API
│   │   ├── assets.ts        # Assets API
│   │   └── projects.ts      # Projects API
│   ├── components/          # Reusable components
│   │   └── common/          # Common UI components
│   ├── composables/         # Vue composables
│   ├── router/              # Vue Router configuration
│   ├── stores/              # Pinia stores
│   │   ├── auth.ts          # Authentication state
│   │   ├── assets.ts        # Assets state
│   │   ├── generator.ts     # Generator state
│   │   └── projects.ts      # Projects state
│   ├── utils/               # Utility functions
│   └── views/               # Page components
│       ├── HomeView.vue
│       ├── GeneratorView.vue
│       ├── ProjectsView.vue
│       └── ...
├── index.html               # HTML entry
├── vite.config.ts           # Vite configuration
├── tsconfig.json            # TypeScript configuration
├── uno.config.ts            # UnoCSS configuration
└── package.json             # Dependencies
```

## Development Workflow

### Running Commands

```bash
# Development server with hot reload
pnpm dev

# Type checking
pnpm type-check

# Lint and fix
pnpm lint

# Build for production
pnpm build

# Preview production build
pnpm preview
```

### API Proxy Configuration

The Vite dev server proxies `/v1/*` requests to the backend:

```typescript
// vite.config.ts
server: {
  proxy: {
    '/v1': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

### PM2 Test Environment

For testing frontend changes in the PM2 environment:

```bash
# From project root directory

# Build frontend first
pnpm build

# Restart frontend only (from project root)
cd .. && pm2 restart sprite-frontend

# View frontend logs
pm2 logs sprite-frontend

# Check status
pm2 status sprite-frontend
```

**After making code changes:**
1. Run type check: `pnpm type-check`
2. Run linter: `pnpm lint`
3. Build: `pnpm build`
4. Restart PM2: `pm2 restart sprite-frontend` (from project root)
5. Test at http://localhost:3000

## Code Style

- **TypeScript**: Strict mode enabled
- **Vue**: Composition API with `<script setup>`
- **Styling**: UnoCSS atomic classes
- **Imports**: Use `@/` alias for src imports

### Example Component

```vue
<script setup lang="ts">
import { ref, computed } from 'vue'
import { useAssetsStore } from '@/stores/assets'

const store = useAssetsStore()
const searchQuery = ref('')

const filteredAssets = computed(() =>
  store.assets.filter(a =>
    a.name.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
)
</script>

<template>
  <div class="p-4">
    <input
      v-model="searchQuery"
      type="text"
      placeholder="Search assets..."
      class="w-full px-4 py-2 border rounded"
    />
    <ul class="mt-4 space-y-2">
      <li
        v-for="asset in filteredAssets"
        :key="asset.id"
        class="p-2 hover:bg-gray-100 rounded"
      >
        {{ asset.name }}
      </li>
    </ul>
  </div>
</template>
```

## Key Components

### API Client (`src/api/`)

Centralized Axios configuration with:
- Base URL from environment
- Request/response interceptors
- Error handling
- TypeScript types

### Pinia Stores (`src/stores/`)

State management pattern:
```typescript
export const useGeneratorStore = defineStore('generator', () => {
  const isGenerating = ref(false)
  const currentRequest = ref<GenerationRequest | null>(null)

  async function startGeneration(prompt: string) {
    isGenerating.value = true
    try {
      const result = await generateApi.create({ prompt })
      currentRequest.value = result
    } finally {
      isGenerating.value = false
    }
  }

  return { isGenerating, currentRequest, startGeneration }
})
```

### Views (`src/views/`)

Page components using Vue Router:
- `HomeView.vue` - Landing page
- `GeneratorView.vue` - Sprite generation interface
- `ProjectsView.vue` - Project list
- `AssetsView.vue` - Asset gallery

## Important Notes for AI Agents

1. **Use pnpm** - Never use npm or yarn
2. **Composition API** - Always use `<script setup>` syntax
3. **TypeScript** - All code must be typed
4. **UnoCSS** - Use atomic CSS classes, avoid custom CSS
5. **Pinia** - Use stores for global state
6. **API Proxy** - Development uses `/v1` proxy to backend
7. **PM2 Restart** - After changes, rebuild and restart: `pnpm build && pm2 restart sprite-frontend`

## Common Tasks

### Adding a New View

1. Create component in `src/views/`
2. Add route in `src/router/index.ts`
3. Add navigation link if needed
4. Create store if state management needed

### Adding a New API Endpoint

1. Add function in appropriate `src/api/*.ts` file
2. Define TypeScript interfaces
3. Use in component or store

### Adding a New Component

1. Create in `src/components/`
2. Use TypeScript props with `defineProps<T>()`
3. Emit events with `defineEmits<T>()`
4. Add to parent component

## Related Documents

- [Global AGENTS.md](../AGENTS.md) - Project-wide guidelines
- [Backend AGENTS.md](../backend/AGENTS.md) - Backend guidelines
- [API Documentation](../docs/api/overview.md)
