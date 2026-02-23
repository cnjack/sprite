<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useProjectsStore } from '@/stores/projects'

const router = useRouter()
const projectsStore = useProjectsStore()

const stats = computed(() => ({
  projects: projectsStore.projects.length,
}))

onMounted(() => {
  projectsStore.fetchAll()
})

function goToCreate() {
  // Redirect to projects page to select/create a project first
  router.push('/projects')
}

function goToProjects() {
  router.push('/projects')
}
</script>

<template>
  <div class="home-view">
    <h1 class="page-title">DASHBOARD</h1>

    <!-- Stats Cards -->
    <div class="stats-grid">
      <div class="pixel-card stat-card">
        <div class="stat-card__icon">[P]</div>
        <div class="stat-card__value">{{ stats.projects }}</div>
        <div class="stat-card__label">Projects</div>
      </div>
    </div>

    <!-- Quick Actions -->
    <section class="section">
      <h2 class="section-title">QUICK ACTIONS</h2>
      <div class="actions-grid">
        <button class="pixel-btn" @click="goToCreate">
          + New Sprite
        </button>
        <button class="pixel-btn pixel-btn--secondary" @click="goToProjects">
          + New Project
        </button>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home-view {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  color: var(--pixel-primary);
  font-size: 16px;
  margin-bottom: 24px;
  letter-spacing: 2px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.stat-card {
  text-align: center;
  padding: 24px;
}

.stat-card__icon {
  font-size: 24px;
  margin-bottom: 12px;
  color: var(--pixel-accent);
}

.stat-card__value {
  font-size: 32px;
  color: var(--pixel-primary);
  margin-bottom: 8px;
}

.stat-card__label {
  font-size: 10px;
  color: var(--pixel-text-muted);
  text-transform: uppercase;
}

.section {
  margin-bottom: 32px;
}

.section-title {
  font-size: 12px;
  color: var(--pixel-text);
  margin-bottom: 16px;
  letter-spacing: 1px;
}

.actions-grid {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.loading-state,
.empty-state {
  text-align: center;
  padding: 40px;
  color: var(--pixel-text-muted);
}

.empty-state p {
  margin-bottom: 16px;
}

.assets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
}

.asset-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.asset-card__preview {
  height: 100px;
  background: var(--pixel-bg-dark);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid var(--pixel-border);
}

.asset-card__icon {
  font-size: 10px;
  color: var(--pixel-text-muted);
}

.asset-card__info {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.asset-card__info h4 {
  margin: 0;
  font-size: 10px;
  color: var(--pixel-text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
