<script setup lang="ts">
import { computed, onMounted, ref, watch, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAssetsStore } from '@/stores/assets'
import api from '@/api/index'

const route = useRoute()
const router = useRouter()
const store = useAssetsStore()

const assetId = computed(() => route.params.id as string)

onMounted(() => {
  store.fetchOne(assetId.value)
})

const asset = computed(() => store.currentAsset)

// Sprite sheet image blob URL
const spriteSheetBlobUrl = ref<string | null>(null)

// Animation preview state
const enableAnimation = ref(false)
const animationSpeed = ref(150)
const spriteSheetImage = ref<HTMLImageElement | null>(null)
const frameWidth = ref(0)
const frameHeight = ref(0)
const currentFrame = ref(0)
const animationInterval = ref<ReturnType<typeof setInterval> | null>(null)

const spriteFrameStyle = computed(() => {
  if (!spriteSheetImage.value || !spriteSheetBlobUrl.value) {
    return {
      backgroundImage: 'none',
      width: '100px',
      height: '100px'
    }
  }

  return {
    backgroundImage: `url(${spriteSheetBlobUrl.value})`,
    backgroundPosition: `${-(currentFrame.value * frameWidth.value)}px 0`,
    backgroundSize: `${spriteSheetImage.value?.naturalWidth || 256}px auto`,
    width: `${frameWidth.value}px`,
    height: `${frameHeight.value}px`
  }
})

// Load sprite sheet image with authentication
async function loadSpriteSheet() {
  if (!asset.value?.id) return

  try {
    const response = await api.get(`/assets/${asset.value.id}/download`, {
      responseType: 'blob'
    })
    const blob = response.data
    const url = URL.createObjectURL(blob)
    spriteSheetBlobUrl.value = url

    // Load image to get dimensions
    const img = new Image()
    img.onload = (e) => {
      spriteSheetImage.value = e.target as HTMLImageElement
      const metadata = asset.value?.metadata
      if (metadata && metadata.width && metadata.height) {
        frameWidth.value = metadata.width
        frameHeight.value = metadata.height
      }
      if (enableAnimation.value) {
        startAnimation()
      }
    }
    img.src = url
  } catch (error) {
    console.error('Failed to load sprite sheet:', error)
  }
}

function startAnimation() {
  stopAnimation()
  const interval = animationSpeed.value

  animationInterval.value = setInterval(() => {
    currentFrame.value = (currentFrame.value + 1) % 4
    updateSpriteDisplay()
  }, interval)
}

function stopAnimation() {
  if (animationInterval.value) {
    clearInterval(animationInterval.value)
    animationInterval.value = null
  }
}

function updateSpriteDisplay() {
  const spriteElement = document.querySelector('.sprite-display-frame') as HTMLElement
  if (spriteElement && spriteSheetImage.value) {
    const backgroundX = -(currentFrame.value * frameWidth.value)
    const backgroundY = 0
    spriteElement.style.backgroundPosition = `${backgroundX}px ${backgroundY}px`
  }
}

watch(animationSpeed, () => {
  if (enableAnimation.value) {
    startAnimation()
  }
})

watch(enableAnimation, (newVal) => {
  if (newVal) {
    startAnimation()
  } else {
    stopAnimation()
    currentFrame.value = 0
    updateSpriteDisplay()
  }
})

// Watch for asset changes to load sprite sheet
watch(asset, (newAsset) => {
  if (newAsset?.id && newAsset.status === 'completed') {
    loadSpriteSheet()
  }
}, { immediate: true })

onUnmounted(() => {
  stopAnimation()
  // Clean up blob URL
  if (spriteSheetBlobUrl.value) {
    URL.revokeObjectURL(spriteSheetBlobUrl.value)
  }
})

function goBack() {
  router.back()
}

async function downloadAsset() {
  if (asset.value) {
    await store.download(asset.value.id)
  }
}

async function deleteAsset() {
  if (asset.value && confirm('Delete this asset?')) {
    await store.remove(asset.value.id)
    router.push('/assets')
  }
}
</script>

<template>
  <div class="asset-detail-view">
    <button class="back-btn" @click="goBack">&lt; BACK</button>

    <div v-if="store.loading" class="loading-state">
      <span class="pixel-loading-text">Loading...</span>
    </div>

    <template v-else-if="asset">
      <div class="asset-header">
        <div>
          <h1 class="page-title">{{ asset.name }}</h1>
          <p class="asset-prompt">{{ asset.prompt }}</p>
        </div>
        <div class="asset-actions">
          <button
            v-if="asset.status === 'completed'"
            class="pixel-btn pixel-btn--secondary"
            @click="downloadAsset"
          >
            DOWNLOAD
          </button>
          <button class="pixel-btn pixel-btn--danger" @click="deleteAsset">DELETE</button>
        </div>
      </div>

      <div class="content-grid">
        <!-- Preview Panel -->
        <div class="pixel-card preview-panel">
          <h2 class="card-title">PREVIEW</h2>
          <div class="preview-container">
            <template v-if="spriteSheetBlobUrl && asset?.metadata">
              <!-- Animation Preview Mode -->
              <div v-if="enableAnimation" class="animation-preview-mode">
                <div class="sprite-display-frame" :style="spriteFrameStyle"></div>
                <p class="frame-indicator">Frame: {{ currentFrame + 1 }} / {{ asset.metadata.sprite_count || 4 }}</p>
              </div>

              <!-- Full Sprite Sheet View -->
              <div v-else class="sprite-sheet-wrapper">
                <img
                  :src="spriteSheetBlobUrl"
                  alt="Sprite Sheet"
                  class="sprite-sheet-image"
                />
              </div>
            </template>
            <div v-else class="preview-placeholder">
              <span v-if="store.loading">Loading...</span>
              <span v-else>No Preview Available</span>
              <p v-if="asset?.metadata">
                {{ asset.metadata.width }}x{{ asset.metadata.height }} -
                {{ asset.metadata.sprite_count }} frames
              </p>
            </div>
          </div>
          <div class="preview-controls">
            <label class="checkbox-label">
              <input type="checkbox" v-model="enableAnimation" :disabled="!spriteSheetBlobUrl" />
              Enable Animation Preview
            </label>
            <div v-if="enableAnimation" class="animation-controls">
              <span class="control-label">Speed:</span>
              <input
                type="range"
                v-model="animationSpeed"
                min="50"
                max="500"
                step="50"
                class="slider"
              />
              <span class="speed-value">{{ animationSpeed }}ms</span>
            </div>
            <span class="frame-info" v-if="asset?.metadata">Frame: 1/{{ asset.metadata.sprite_count }}</span>
          </div>
        </div>

        <!-- Info Panel -->
        <div class="pixel-card info-panel">
          <h2 class="card-title">ASSET INFO</h2>

          <div class="info-item">
            <span class="info-label">Status</span>
            <span :class="['pixel-badge', `pixel-badge--${asset.status === 'completed' ? 'success' : asset.status === 'failed' ? 'danger' : 'warning'}`]">
              {{ asset.status }}
            </span>
          </div>

          <div v-if="asset.metadata">
            <div class="info-item">
              <span class="info-label">Size</span>
              <span class="info-value">{{ asset.metadata.width }}x{{ asset.metadata.height }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Frames</span>
              <span class="info-value">{{ asset.metadata.sprite_count }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Format</span>
              <span class="info-value">{{ asset.metadata.format }}</span>
            </div>
          </div>

          <div v-if="asset.quality_metrics" class="quality-section">
            <h3 class="subsection-title">Quality Metrics</h3>
            <div class="info-item">
              <span class="info-label">Overall</span>
              <span :class="['pixel-badge', `pixel-badge--${asset.quality_metrics.overall_quality === 'excellent' ? 'success' : asset.quality_metrics.overall_quality === 'good' ? 'info' : 'warning'}`]">
                {{ asset.quality_metrics.overall_quality }}
              </span>
            </div>
            <div v-if="asset.quality_metrics.issues.length > 0" class="issues-list">
              <p class="issues-title">Issues:</p>
              <ul>
                <li v-for="(issue, i) in asset.quality_metrics.issues" :key="i">{{ issue }}</li>
              </ul>
            </div>
          </div>

          <div class="info-item">
            <span class="info-label">Created</span>
            <span class="info-value">{{ new Date(asset.created_at).toLocaleString() }}</span>
          </div>

          <div v-if="asset.error" class="error-box">
            <p>Error: {{ asset.error }}</p>
          </div>
        </div>
      </div>
    </template>

    <div v-else class="error-state">
      <p>Asset not found</p>
      <button class="pixel-btn" @click="router.push('/assets')">Go to Assets</button>
    </div>
  </div>
</template>

<style scoped>
.asset-detail-view {
  max-width: 1200px;
  margin: 0 auto;
}

.back-btn {
  font-family: 'Press Start 2P', monospace;
  font-size: 10px;
  background: transparent;
  border: none;
  color: var(--pixel-text-muted);
  cursor: pointer;
  margin-bottom: 20px;
}

.back-btn:hover {
  color: var(--pixel-primary);
}

.loading-state,
.error-state {
  text-align: center;
  padding: 60px 20px;
  color: var(--pixel-text-muted);
}

.error-state p {
  margin-bottom: 16px;
}

.asset-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.page-title {
  color: var(--pixel-primary);
  font-size: 16px;
  margin-bottom: 8px;
}

.asset-prompt {
  color: var(--pixel-text-muted);
  font-size: 10px;
  max-width: 600px;
}

.asset-actions {
  display: flex;
  gap: 12px;
}

.card-title {
  font-size: 12px;
  color: var(--pixel-accent);
  margin-bottom: 16px;
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 24px;
  margin-bottom: 24px;
}

@media (max-width: 768px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}

.preview-panel {
  min-height: 300px;
}

.preview-container {
  height: 200px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
  overflow: hidden;
}

.preview-placeholder {
  text-align: center;
  color: var(--pixel-text-muted);
}

.preview-placeholder span {
  font-size: 12px;
}

.preview-placeholder p {
  font-size: 8px;
  margin-top: 8px;
}

/* Sprite Sheet View */
.sprite-sheet-wrapper {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 8px;
}

.sprite-sheet-image {
  max-width: 100%;
  max-height: 100%;
  image-rendering: pixelated;
  object-fit: contain;
}

/* Animation Preview Mode */
.animation-preview-mode {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.sprite-display-frame {
  background-repeat: no-repeat;
  image-rendering: pixelated;
  border: 2px solid var(--pixel-primary);
  margin-bottom: 12px;
}

.frame-indicator {
  font-size: 8px;
  color: var(--pixel-primary);
  font-family: 'Press Start 2P', monospace;
  text-transform: uppercase;
}

.preview-controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  font-size: 8px;
}

.preview-controls .checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 0;
  cursor: pointer;
}

.preview-controls .checkbox-label input {
  width: 16px;
  height: 16px;
}

.preview-controls .checkbox-label input:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.animation-controls {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
}

.control-label {
  color: var(--pixel-text);
  text-transform: uppercase;
  white-space: nowrap;
}

.animation-controls .slider {
  flex: 1;
  margin-top: 0;
}

.speed-value {
  color: var(--pixel-primary);
  font-family: 'Press Start 2P', monospace;
  font-size: 8px;
  white-space: nowrap;
  min-width: 50px;
}

.frame-info {
  font-size: 8px;
  color: var(--pixel-text-muted);
  width: 100%;
}

.info-panel {
  height: fit-content;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid var(--pixel-border);
}

.info-label {
  font-size: 10px;
  color: var(--pixel-text-muted);
}

.info-value {
  font-size: 10px;
  color: var(--pixel-text);
}

.quality-section {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 2px solid var(--pixel-border);
}

.subsection-title {
  font-size: 10px;
  color: var(--pixel-text);
  margin-bottom: 12px;
}

.issues-list {
  margin-top: 12px;
  padding: 12px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-warning);
}

.issues-title {
  font-size: 8px;
  color: var(--pixel-warning);
  margin-bottom: 8px;
}

.issues-list ul {
  margin: 0;
  padding-left: 16px;
}

.issues-list li {
  font-size: 8px;
  color: var(--pixel-text-muted);
  margin-bottom: 4px;
}

.error-box {
  margin-top: 16px;
  padding: 12px;
  background: var(--pixel-danger);
  color: var(--pixel-text);
  font-size: 10px;
}
</style>
