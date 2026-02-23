<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useProjectsStore } from '@/stores/projects'

const router = useRouter()
const store = useProjectsStore()

onMounted(() => {
  store.fetchAll()
})

const projects = computed(() => store.projects)

function viewProject(id: string) {
  router.push(`/projects/${id}`)
}

function createSprite(id: string, event: Event) {
  event.stopPropagation()
  router.push(`/projects/${id}/create`)
}
</script>

<template>
  <div class="assets-view">
    <h1 class="page-title">PROJECTS</h1>

    <div v-if="store.loading" class="loading-state">
      <span class="pixel-loading-text">Loading...</span>
    </div>

    <div v-else-if="projects.length === 0" class="empty-state">
      <p>No projects yet. Create your first project to organize your sprites!</p>
      <button class="pixel-btn" @click="router.push('/projects')">Go to Projects</button>
    </div>

    <div v-else class="assets-grid">
      <div
        v-for="project in projects"
        :key="project.id"
        class="pixel-card project-card"
        @click="viewProject(project.id)"
      >
        <div class="project-card__header">
          <h3>{{ project.name }}</h3>
          <span class="pixel-badge pixel-badge--info">{{ project.asset_count }} assets</span>
        </div>

        <p v-if="project.description" class="project-card__description">
          {{ project.description }}
        </p>

        <div class="project-card__footer">
          <span class="project-card__date">
            {{ new Date(project.created_at).toLocaleDateString() }}
          </span>
          <button
            class="pixel-btn pixel-btn--secondary"
            style="font-size: 8px; padding: 6px 10px;"
            @click="createSprite(project.id, $event)"
          >
            + SPRITE
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.assets-view {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  color: var(--pixel-primary);
  font-size: 16px;
  margin-bottom: 24px;
  letter-spacing: 2px;
}

.loading-state,
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: var(--pixel-text-muted);
}

.empty-state p {
  margin-bottom: 20px;
}

.assets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.project-card {
  cursor: pointer;
  transition: transform 0.2s ease;
}

.project-card:hover {
  transform: translate(-4px, -4px);
}

.project-card__header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.project-card__header h3 {
  margin: 0;
  font-size: 12px;
  color: var(--pixel-text);
}

.project-card__description {
  font-size: 10px;
  color: var(--pixel-text-muted);
  margin-bottom: 16px;
  line-height: 1.6;
}

.project-card__footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 2px solid var(--pixel-border);
}

.project-card__date {
  font-size: 8px;
  color: var(--pixel-text-muted);
}
</style>
