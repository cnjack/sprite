<script setup lang="ts">
import { ref, computed, onUnmounted, watch, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useGeneratorStore } from '@/stores/generator'
import { useProjectsStore } from '@/stores/projects'
import { assetsApi } from '@/api/assets'
import type { AssetCreate } from '@/api/types'

const router = useRouter()
const route = useRoute()
const generatorStore = useGeneratorStore()
const projectsStore = useProjectsStore()

// Get project ID from route
const projectId = computed(() => route.params.projectId as string)
const currentProject = ref<any>(null)
const isLoadingProject = ref(true)

// Save to project state
const saveToProjectInProgress = ref(false)
const savedAssetId = ref<string | null>(null)

// Character options
const genders = ['Female', 'Male', 'Non-binary']
const characters = [
  'Bard', 'Warrior', 'Mage', 'Rogue', 'Paladin', 'Ranger', 'Cleric', 'Wizard',
  'Knight', 'Archer', 'Thief', 'Healer', 'Druid', 'Necromancer', 'Monk', 'Hunter'
]
const hairstyles = [
  'wavy black hair', 'straight blonde hair', 'curly red hair', 'short brown hair',
  'long silver hair', 'braided hair', 'ponytail', 'bald', 'messy hair', 'tied hair'
]
const tops = [
  'red tunic with ruffled sleeves', 'blue leather armor', 'green robe with gold trim',
  'black chainmail', 'white silk shirt', 'purple vest with embroidery', 'brown doublet',
  'gray cloak with hood', 'golden breastplate', 'striped sailor shirt'
]
const bottoms = [
  'brown tights', 'black leather pants', 'blue jeans', 'flowing red skirt',
  'gray wool trousers', 'green linen shorts', 'plate armor leggings', 'white culottes'
]
const shoes = [
  'pointed black shoes', 'brown leather boots', 'white sneakers', 'golden sandals',
  'steel greaves', 'red silk slippers', 'hiking boots', 'ballet flats'
]

const showAdvanced = ref(false)
const pollingTimer = ref<ReturnType<typeof setInterval> | null>(null)
const showCharacterBuilder = ref(true)

// Sprite preview animation
const enableAnimation = ref(false)
const animationSpeed = ref(150)
const spriteSheetImage = ref<HTMLImageElement | null>(null)
const frameWidth = ref(0)
const frameHeight = ref(0)
const currentFrame = ref(0)
const animationInterval = ref<ReturnType<typeof setInterval> | null>(null)

const presetSizes = [
  { width: 16, height: 16, label: '16x16' },
  { width: 32, height: 32, label: '32x32' },
  { width: 64, height: 64, label: '64x64' },
  { width: 128, height: 128, label: '128x128' }
]

const isPolling = computed(() => pollingTimer.value !== null)

const spriteFrameStyle = computed(() => {
  if (!spriteSheetImage.value) {
    return {
      backgroundImage: 'none',
      width: '100px',
      height: '100px'
    }
  }

  return {
    backgroundImage: `url(${getSpriteSheetUrl()})`,
    backgroundPosition: `${-(currentFrame.value * frameWidth.value)}px 0`,
    backgroundSize: `${spriteSheetImage.value?.naturalWidth || 256}px auto`,
    width: `${frameWidth.value}px`,
    height: `${frameHeight.value}px`
  }
})

// Watch character builder changes and update prompt in real-time
watch([generatorStore.characterBuilder], () => {
  const prompt = generatorStore.buildPromptFromCharacter()
  generatorStore.setFormDataFromPrompt(prompt)
}, { deep: true, immediate: true })

// Load project info on mount
onMounted(async () => {
  if (!projectId.value) {
    // No project ID, redirect to projects page
    router.push('/projects')
    return
  }

  isLoadingProject.value = true
  currentProject.value = await projectsStore.fetchOne(projectId.value)
  isLoadingProject.value = false

  if (!currentProject.value) {
    // Project not found
    router.push('/projects')
  }
})

function selectPresetSize(size: { width: number; height: number }) {
  generatorStore.setSize(size.width, size.height)
}

async function handleGenerate() {
  // First generate the sprite using the legacy generate API
  const requestId = await generatorStore.generate()
  if (requestId) {
    startPolling(requestId)
  }
}

function startPolling(requestId: string) {
  stopPolling()
  pollingTimer.value = setInterval(async () => {
    const status = await generatorStore.checkStatus(requestId)
    if (status && (status.status === 'completed' || status.status === 'failed')) {
      stopPolling()
      // If completed, save to project
      if (status.status === 'completed' && projectId.value) {
        await saveToProject()
      }
    }
  }, 2000)
}

async function saveToProject() {
  if (!projectId.value || !generatorStore.currentRequest?.result) return

  saveToProjectInProgress.value = true
  try {
    // Create asset in the project
    const result = generatorStore.currentRequest.result
    const assetData: AssetCreate = {
      name: `Sprite ${new Date().toISOString().slice(0, 10)}`,
      prompt: generatorStore.formData.prompt || '',
      sprite_count: result.metadata.sprite_count,
      sprite_size: result.metadata.width,
      sprite_height: result.metadata.height,
      style: generatorStore.formData.style || 'pixel-art',
      background_color: generatorStore.formData.background_color || 'white',
      use_seed: generatorStore.formData.use_seed || false,
      seed: generatorStore.formData.seed,
      use_image_to_image: generatorStore.formData.use_image_to_image || false,
      image_to_image_strength: generatorStore.formData.image_to_image_strength
    }

    const assetResponse = await assetsApi.create(projectId.value, assetData)
    if (assetResponse.data) {
      savedAssetId.value = assetResponse.data.id
    }
  } catch (e) {
    console.error('Failed to save asset to project:', e)
  } finally {
    saveToProjectInProgress.value = false
  }
}

function stopPolling() {
  if (pollingTimer.value) {
    clearInterval(pollingTimer.value)
    pollingTimer.value = null
  }
}

function handleReset() {
  stopPolling()
  generatorStore.reset()
  savedAssetId.value = null
}

function handleViewResult() {
  if (savedAssetId.value) {
    router.push(`/assets/${savedAssetId.value}`)
  } else if (generatorStore.currentRequest?.result) {
    router.push('/assets')
  }
}

function handleBackToProject() {
  router.push(`/projects/${projectId.value}`)
}

// Sprite preview functions
function getSpriteSheetUrl(): string {
  if (generatorStore.currentRequest?.result?.sprite_sheet_url) {
    return generatorStore.currentRequest.result.sprite_sheet_url
  }
  return ''
}

function calculateGrid(spriteCount: number): { cols: number; rows: number } {
  const cols = 4
  const rows = Math.ceil(spriteCount / cols)
  return { cols, rows }
}

function onSpriteSheetLoad(event: Event) {
  const img = event.target as HTMLImageElement
  spriteSheetImage.value = img

  const result = generatorStore.currentRequest!.result!
  const { cols, rows } = calculateGrid(result.metadata.sprite_count)

  frameWidth.value = img.naturalWidth / cols
  frameHeight.value = img.naturalHeight / rows

  if (enableAnimation.value) {
    startAnimation()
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

onUnmounted(() => {
  stopPolling()
  stopAnimation()
})
</script>

<template>
  <div class="generator-view">
    <div class="page-header">
      <h1 class="page-title">SPRITE GENERATOR</h1>
      <button class="pixel-btn pixel-btn--secondary" @click="handleBackToProject">
        ← Back to Project
      </button>
    </div>

    <!-- Project Info Banner -->
    <div v-if="isLoadingProject" class="project-banner project-banner--loading">
      <span>Loading project...</span>
    </div>
    <div v-else-if="currentProject" class="project-banner">
      <span class="project-banner__label">Project:</span>
      <span class="project-banner__name">{{ currentProject.name }}</span>
      <span class="project-banner__divider">|</span>
      <span class="project-banner__status">
        <span :class="['pixel-badge', 'pixel-badge--success']">Will save here</span>
      </span>
    </div>

    <div class="generator-layout">
      <!-- Left: Form -->
      <div class="generator-form">
        <div class="pixel-card">
          <h2 class="card-title">CREATE SPRITE</h2>

          <!-- Character Builder -->
          <div class="form-group">
            <div class="character-builder-header">
              <label class="form-label">Character Builder</label>
              <button class="toggle-btn" @click="showCharacterBuilder = !showCharacterBuilder">
                {{ showCharacterBuilder ? '[Hide]' : '[Show]' }} Builder
              </button>
            </div>

            <div v-if="showCharacterBuilder" class="character-builder">
              <!-- Gender -->
              <div class="builder-row">
                <label class="builder-label">Gender</label>
                <select v-model="generatorStore.characterBuilder.gender" class="pixel-select">
                  <option v-for="g in genders" :key="g" :value="g">{{ g }}</option>
                </select>
              </div>

              <!-- Character Role -->
              <div class="builder-row">
                <label class="builder-label">Character</label>
                <select v-model="generatorStore.characterBuilder.character" class="pixel-select">
                  <option v-for="c in characters" :key="c" :value="c">{{ c }}</option>
                </select>
              </div>

              <!-- Hairstyle -->
              <div class="builder-row">
                <label class="builder-label">Hairstyle</label>
                <select v-model="generatorStore.characterBuilder.hairstyle" class="pixel-select">
                  <option v-for="h in hairstyles" :key="h" :value="h">{{ h }}</option>
                </select>
              </div>

              <!-- Top -->
              <div class="builder-row">
                <label class="builder-label">Top / Armor</label>
                <select v-model="generatorStore.characterBuilder.top" class="pixel-select">
                  <option v-for="t in tops" :key="t" :value="t">{{ t }}</option>
                </select>
              </div>

              <!-- Bottom -->
              <div class="builder-row">
                <label class="builder-label">Bottom</label>
                <select v-model="generatorStore.characterBuilder.bottom" class="pixel-select">
                  <option v-for="b in bottoms" :key="b" :value="b">{{ b }}</option>
                </select>
              </div>

              <!-- Shoes -->
              <div class="builder-row">
                <label class="builder-label">Shoes</label>
                <select v-model="generatorStore.characterBuilder.shoes" class="pixel-select">
                  <option v-for="s in shoes" :key="s" :value="s">{{ s }}</option>
                </select>
              </div>

              <!-- Generated Prompt Preview -->
              <div class="prompt-preview">
                <label class="builder-label">Generated Prompt</label>
                <textarea
                  v-model="generatorStore.formData.prompt"
                  class="pixel-textarea prompt-textarea"
                  rows="2"
                  placeholder="Prompt will appear here..."
                />
                <p class="form-hint">You can edit the prompt directly or use the builder above</p>
              </div>
            </div>

            <!-- Direct Prompt Input (when builder is hidden) -->
            <div v-else class="direct-prompt">
              <label class="form-label">Prompt</label>
              <textarea
                v-model="generatorStore.formData.prompt"
                class="pixel-textarea"
                placeholder="Describe your sprite..."
                rows="3"
              />
              <p class="form-hint">Be descriptive! Example: "A knight in shining armor with a red cape"</p>
            </div>
          </div>

          <!-- Style (Fixed to Pixel Art) -->
          <div class="form-group">
            <label class="form-label">Style</label>
            <div class="style-fixed">
              <span class="style-badge style-badge--active">Pixel Art</span>
              <span class="style-note">Style is fixed to Pixel Art for this generator</span>
            </div>
          </div>

          <!-- Size -->
          <div class="form-group">
            <label class="form-label">Size</label>
            <div class="size-grid">
              <button
                v-for="size in presetSizes"
                :key="size.label"
                :class="['size-option', {
                  'size-option--active':
                    generatorStore.formData.sprite_size?.width === size.width &&
                    generatorStore.formData.sprite_size?.height === size.height
                }]"
                @click="selectPresetSize(size)"
              >
                {{ size.label }}
              </button>
            </div>
            <div class="size-custom">
              <input
                v-model.number="generatorStore.formData.sprite_size!.width"
                type="number"
                class="pixel-input"
                min="16"
                max="2048"
              />
              <span>x</span>
              <input
                v-model.number="generatorStore.formData.sprite_size!.height"
                type="number"
                class="pixel-input"
                min="16"
                max="2048"
              />
            </div>
          </div>

          <!-- Sprite Count -->
          <div class="form-group">
            <label class="form-label">Frame Count</label>
            <input
              v-model.number="generatorStore.formData.sprite_count"
              type="number"
              class="pixel-input"
              min="1"
              max="256"
            />
          </div>

          <!-- Advanced Options -->
          <div class="form-group">
            <button class="advanced-toggle" @click="showAdvanced = !showAdvanced">
              {{ showAdvanced ? '[-]' : '[+]' }} Advanced Options
            </button>

            <div v-if="showAdvanced" class="advanced-options">
              <label class="checkbox-label">
                <input v-model="generatorStore.formData.use_seed" type="checkbox" />
                Use Seed (for consistency)
              </label>

              <div v-if="generatorStore.formData.use_seed" class="form-group">
                <label class="form-label">Seed Value</label>
                <input v-model.number="generatorStore.formData.seed" type="number" class="pixel-input" />
              </div>

              <label class="checkbox-label">
                <input v-model="generatorStore.formData.use_image_to_image" type="checkbox" />
                Image-to-Image (better consistency)
              </label>

              <div v-if="generatorStore.formData.use_image_to_image" class="form-group">
                <label class="form-label">Strength: {{ generatorStore.formData.image_to_image_strength }}</label>
                <input
                  v-model.number="generatorStore.formData.image_to_image_strength"
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  class="slider"
                />
              </div>
            </div>
          </div>

          <!-- Error -->
          <div v-if="generatorStore.error" class="error-message">
            {{ generatorStore.error }}
          </div>

          <!-- Actions -->
          <div class="form-actions">
            <button
              v-if="!generatorStore.isGenerating && !isPolling"
              class="pixel-btn pixel-btn--accent"
              @click="handleGenerate"
              :disabled="!generatorStore.formData.prompt"
            >
              GENERATE SPRITE
            </button>

            <button
              v-else
              class="pixel-btn pixel-btn--danger"
              @click="handleReset"
            >
              CANCEL
            </button>
          </div>
        </div>
      </div>

      <!-- Right: Status / Preview -->
      <div class="generator-status">
        <div class="pixel-card">
          <h2 class="card-title">STATUS</h2>

          <!-- Idle State -->
          <div v-if="!generatorStore.currentRequest" class="status-idle">
            <p>Configure your sprite and click Generate!</p>
          </div>

          <!-- Processing State -->
          <div v-else-if="generatorStore.isGenerating || isPolling" class="status-processing">
            <div class="pixel-progress">
              <div class="pixel-progress__bar" :style="{ width: `${generatorStore.progress}%` }"></div>
              <span class="pixel-progress__text">{{ generatorStore.progress }}%</span>
            </div>
            <p class="status-text pixel-loading-text">{{ generatorStore.currentRequest.status }}</p>
          </div>

          <!-- Completed State -->
          <div v-else-if="generatorStore.isCompleted" class="status-completed">
            <!-- Saving to Project -->
            <div v-if="saveToProjectInProgress" class="status-saving">
              <div class="success-icon">[OK]</div>
              <h3>Generation Complete!</h3>
              <p class="saving-text">Saving to project...</p>
              <span class="pixel-loading-text">Please wait</span>
            </div>

            <!-- Saved Successfully -->
            <div v-else-if="savedAssetId" class="status-saved">
              <div class="success-icon" style="color: var(--pixel-secondary);">[OK]</div>
              <h3>Saved to Project!</h3>
              <p class="success-text">Asset has been added to your project</p>
            </div>

            <div v-if="generatorStore.currentRequest.result && !saveToProjectInProgress" class="result-preview">
              <!-- Sprite Sheet Preview -->
              <div class="sprite-preview-container">
                <div class="sprite-preview-info">
                  <span>Sprite Sheet: {{ generatorStore.currentRequest.result.metadata.width }}x{{ generatorStore.currentRequest.result.metadata.height }}</span>
                </div>

                <!-- Animation Preview Mode -->
                <div v-if="enableAnimation" class="animation-preview-mode">
                  <div class="sprite-display-frame" :style="spriteFrameStyle"></div>
                  <p class="frame-indicator">Frame: {{ currentFrame + 1 }} / 4</p>
                </div>

                <!-- Full Sprite Sheet View -->
                <div v-else class="sprite-sheet-wrapper">
                  <img
                    :src="getSpriteSheetUrl()"
                    alt="Sprite Sheet"
                    class="sprite-sheet-image"
                    @load="onSpriteSheetLoad"
                  />
                </div>

                <div class="preview-controls">
                  <label class="checkbox-label">
                    <input type="checkbox" v-model="enableAnimation" />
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
                </div>
              </div>

              <div class="result-meta">
                <p><strong>Size:</strong> {{ generatorStore.currentRequest.result.metadata.width }}x{{ generatorStore.currentRequest.result.metadata.height }}</p>
                <p><strong>Frames:</strong> {{ generatorStore.currentRequest.result.metadata.sprite_count }}</p>
                <p v-if="generatorStore.currentRequest.result.quality_metrics">
                  <strong>Quality:</strong>
                  <span :class="['pixel-badge', `pixel-badge--${generatorStore.currentRequest.result.quality_metrics.overall_quality === 'excellent' ? 'success' : generatorStore.currentRequest.result.quality_metrics.overall_quality === 'good' ? 'info' : 'warning'}`]">
                    {{ generatorStore.currentRequest.result.quality_metrics.overall_quality }}
                  </span>
                </p>
              </div>

              <div class="result-actions">
                <button class="pixel-btn" @click="handleViewResult">View Asset</button>
                <button class="pixel-btn pixel-btn--secondary" @click="handleReset">Generate Another</button>
              </div>
            </div>
          </div>

          <!-- Failed State -->
          <div v-else-if="generatorStore.isFailed" class="status-failed">
            <div class="error-icon">[X]</div>
            <h3>Generation Failed</h3>
            <p class="error-text">{{ generatorStore.currentRequest.error || 'Unknown error occurred' }}</p>
            <button class="pixel-btn" @click="handleReset">Try Again</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.generator-view {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-title {
  color: var(--pixel-primary);
  font-size: 16px;
  margin-bottom: 24px;
  letter-spacing: 2px;
}

/* Project Banner */
.project-banner {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: var(--pixel-bg-medium);
  border: 2px solid var(--pixel-border);
  margin-bottom: 24px;
  font-size: 10px;
}

.project-banner--loading {
  color: var(--pixel-text-muted);
}

.project-banner__label {
  color: var(--pixel-text-muted);
  text-transform: uppercase;
}

.project-banner__name {
  color: var(--pixel-text);
  font-weight: bold;
}

.project-banner__divider {
  color: var(--pixel-border);
}

.project-banner__status {
  margin-left: auto;
}

.generator-layout {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: 24px;
}

@media (max-width: 1024px) {
  .generator-layout {
    grid-template-columns: 1fr;
  }
}

.card-title {
  font-size: 12px;
  color: var(--pixel-accent);
  margin-bottom: 20px;
  letter-spacing: 1px;
}

.form-group {
  margin-bottom: 20px;
}

.form-label {
  display: block;
  font-size: 10px;
  color: var(--pixel-text-muted);
  margin-bottom: 8px;
  text-transform: uppercase;
}

.form-hint {
  font-size: 8px;
  color: var(--pixel-text-muted);
  margin-top: 6px;
}

.size-grid,
.format-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.size-option,
.format-option {
  font-family: 'Press Start 2P', monospace;
  font-size: 8px;
  padding: 8px 12px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  color: var(--pixel-text-muted);
  cursor: pointer;
  transition: all 0.2s ease;
}

.size-option:hover,
.format-option:hover {
  border-color: var(--pixel-primary);
  color: var(--pixel-text);
}

.size-option--active,
.format-option--active {
  background: var(--pixel-primary);
  border-color: var(--pixel-primary);
  color: var(--pixel-text);
}

.size-custom {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
}

.size-custom .pixel-input {
  width: 80px;
}

.size-custom span {
  color: var(--pixel-text-muted);
}

.advanced-toggle {
  font-family: 'Press Start 2P', monospace;
  font-size: 8px;
  background: transparent;
  border: none;
  color: var(--pixel-primary);
  cursor: pointer;
  padding: 8px 0;
}

.advanced-options {
  margin-top: 16px;
  padding: 16px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 10px;
  color: var(--pixel-text);
  margin-bottom: 12px;
  cursor: pointer;
}

.checkbox-label input {
  width: 16px;
  height: 16px;
}

.slider {
  width: 100%;
  margin-top: 8px;
}

.error-message {
  background: var(--pixel-danger);
  color: var(--pixel-text);
  padding: 12px;
  font-size: 10px;
  margin-bottom: 16px;
}

.form-actions {
  margin-top: 24px;
}

/* Character Builder */
.character-builder-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.character-builder-header .form-label {
  margin-bottom: 0;
}

.toggle-btn {
  font-family: 'Press Start 2P', monospace;
  font-size: 8px;
  background: transparent;
  border: 1px solid var(--pixel-border);
  color: var(--pixel-primary);
  cursor: pointer;
  padding: 4px 8px;
}

.toggle-btn:hover {
  border-color: var(--pixel-primary);
}

.character-builder {
  display: grid;
  gap: 12px;
  padding: 12px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
}

.builder-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.builder-label {
  font-size: 9px;
  color: var(--pixel-text);
  min-width: 80px;
  text-transform: uppercase;
}

.pixel-select {
  flex: 1;
  font-family: 'Press Start 2P', monospace;
  font-size: 8px;
  padding: 8px 10px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  color: var(--pixel-text);
  cursor: pointer;
  outline: none;
}

.pixel-select:hover {
  border-color: var(--pixel-primary);
}

.pixel-select:focus {
  border-color: var(--pixel-primary);
  box-shadow: 0 0 0 2px rgba(0, 255, 255, 0.2);
}

.prompt-preview {
  margin-top: 8px;
  padding-top: 12px;
  border-top: 1px dashed var(--pixel-border);
}

.prompt-textarea {
  width: 100%;
  font-family: 'Press Start 2P', monospace;
  font-size: 8px;
  padding: 10px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  color: var(--pixel-text);
  resize: vertical;
  min-height: 60px;
}

.prompt-textarea:focus {
  border-color: var(--pixel-primary);
  outline: none;
}

.direct-prompt {
  margin-top: 8px;
}

/* Style Fixed */
.style-fixed {
  display: flex;
  align-items: center;
  gap: 12px;
}

.style-badge {
  font-family: 'Press Start 2P', monospace;
  font-size: 8px;
  padding: 8px 16px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  color: var(--pixel-text-muted);
}

.style-badge--active {
  background: var(--pixel-primary);
  border-color: var(--pixel-primary);
  color: var(--pixel-text);
}

.style-note {
  font-size: 8px;
  color: var(--pixel-text-muted);
}

/* Status Panel */
.status-idle,
.status-processing,
.status-completed,
.status-failed {
  text-align: center;
  padding: 40px 20px;
}

.status-idle p {
  color: var(--pixel-text-muted);
  font-size: 10px;
}

.status-text {
  margin-top: 16px;
  font-size: 10px;
  color: var(--pixel-primary);
  text-transform: uppercase;
}

/* Saving State */
.status-saving {
  padding: 20px;
  margin-top: 20px;
}

.saving-text {
  color: var(--pixel-primary);
  font-size: 12px;
  margin-bottom: 8px;
}

/* Saved State */
.status-saved {
  padding: 20px;
  margin-top: 20px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-secondary);
  border-radius: 8px;
}

.success-text {
  color: var(--pixel-secondary);
  font-size: 10px;
  margin-top: 8px;
}

.success-icon {
  font-size: 32px;
  margin-bottom: 16px;
  color: var(--pixel-secondary);
}

.error-icon {
  font-size: 32px;
  margin-bottom: 16px;
  color: var(--pixel-danger);
}

.status-completed h3,
.status-failed h3 {
  font-size: 12px;
  margin-bottom: 16px;
}

.error-text {
  color: var(--pixel-danger);
  font-size: 10px;
  margin-bottom: 16px;
}

.result-preview {
  margin-top: 20px;
}

.sprite-preview-container {
  margin-bottom: 16px;
}

.sprite-preview-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 8px;
  color: var(--pixel-text-muted);
  text-transform: uppercase;
}

.sprite-sheet-wrapper {
  width: 100%;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 8px;
  margin-bottom: 12px;
  overflow: hidden;
}

.sprite-sheet-image {
  max-width: 100%;
  max-height: 200px;
  image-rendering: pixelated;
  object-fit: contain;
}

/* Animation Preview Mode */
.animation-preview-mode {
  width: 100%;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
  margin-bottom: 12px;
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
  padding: 12px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  font-size: 8px;
}

.preview-controls .checkbox-label {
  margin-bottom: 8px;
  cursor: pointer;
}

.animation-controls {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 8px;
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

.result-meta {
  text-align: left;
  font-size: 10px;
  color: var(--pixel-text-muted);
  margin-bottom: 16px;
}

.result-meta p {
  margin-bottom: 8px;
}

.result-meta strong {
  color: var(--pixel-text);
}

.result-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
</style>
