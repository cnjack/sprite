<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useProjectsStore } from '@/stores/projects'
import { useAssetsStore } from '@/stores/assets'

const route = useRoute()
const router = useRouter()
const projectsStore = useProjectsStore()
const assetsStore = useAssetsStore()

const projectId = computed(() => route.params.id as string)

onMounted(async () => {
  await projectsStore.fetchOne(projectId.value)
  await assetsStore.fetchByProject(projectId.value)
})

const project = computed(() => projectsStore.currentProject)
const assets = computed(() => assetsStore.assets)

function goBack() {
  router.push('/projects')
}

function viewAsset(assetId: string) {
  router.push(`/assets/${assetId}`)
}

async function deleteAsset(assetId: string) {
  if (confirm('Delete this asset?')) {
    await assetsStore.remove(assetId)
  }
}

function createSprite() {
  router.push(`/projects/${projectId.value}/create`)
}
</script>

<template>
  <div class="project-detail-view">
    <button class="back-btn" @click="goBack">&lt; BACK TO PROJECTS</button>

    <div v-if="projectsStore.loading" class="loading-state">
      <span class="pixel-loading-text">Loading...</span>
    </div>

    <template v-else-if="project">
      <div class="project-header">
        <div>
          <h1 class="page-title">{{ project.name }}</h1>
          <p v-if="project.description" class="project-description">{{ project.description }}</p>
        </div>
        <button class="pixel-btn pixel-btn--accent" @click="createSprite">
          + NEW SPRITE
        </button>
      </div>

      <section class="section">
        <h2 class="section-title">ASSETS ({{ assets.length }})</h2>

        <div v-if="assetsStore.loading" class="loading-state">
          <span class="pixel-loading-text">Loading assets...</span>
        </div>

        <div v-else-if="assets.length === 0" class="empty-state">
          <p>No assets in this project yet.</p>
          <button class="pixel-btn" @click="createSprite">Generate First Sprite</button>
        </div>

        <div v-else class="assets-grid">
          <div v-for="asset in assets" :key="asset.id" class="pixel-card asset-card">
            <div class="asset-card__preview">
              <span>[SPRITE]</span>
            </div>
            <div class="asset-card__info">
              <h4>{{ asset.name }}</h4>
              <span :class="['pixel-badge', `pixel-badge--${asset.status === 'completed' ? 'success' : asset.status === 'failed' ? 'danger' : 'warning'}`]">
                {{ asset.status }}
              </span>
            </div>
            <p class="asset-card__prompt">{{ asset.prompt_summary }}</p>
            <div class="asset-card__actions">
              <button class="pixel-btn" style="font-size: 8px;" @click="viewAsset(asset.id)">VIEW</button>
              <button class="pixel-btn pixel-btn--danger" style="font-size: 8px;" @click="deleteAsset(asset.id)">DELETE</button>
            </div>
          </div>
        </div>
      </section>
    </template>

    <div v-else class="error-state">
      <p>Project not found</p>
      <button class="pixel-btn" @click="goBack">Go Back</button>
    </div>
  </div>
</template>

<style scoped>
.project-detail-view {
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
.empty-state,
.error-state {
  text-align: center;
  padding: 40px 20px;
  color: var(--pixel-text-muted);
}

.empty-state p,
.error-state p {
  margin-bottom: 16px;
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 32px;
}

.page-title {
  color: var(--pixel-primary);
  font-size: 16px;
  margin-bottom: 8px;
}

.project-description {
  color: var(--pixel-text-muted);
  font-size: 10px;
}

.section {
  margin-bottom: 32px;
}

.section-title {
  font-size: 12px;
  color: var(--pixel-text);
  margin-bottom: 16px;
}

.assets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
}

.asset-card {
  display: flex;
  flex-direction: column;
}

.asset-card__preview {
  height: 100px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--pixel-text-muted);
  font-size: 10px;
  margin-bottom: 12px;
}

.asset-card__info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.asset-card__info h4 {
  margin: 0;
  font-size: 10px;
  color: var(--pixel-text);
}

.asset-card__prompt {
  font-size: 8px;
  color: var(--pixel-text-muted);
  margin-bottom: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.asset-card__actions {
  display: flex;
  gap: 8px;
}
</style>
