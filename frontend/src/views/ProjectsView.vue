<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useProjectsStore } from '@/stores/projects'

const router = useRouter()
const store = useProjectsStore()

const showModal = ref(false)
const newProjectName = ref('')
const newProjectDescription = ref('')

onMounted(() => {
  store.fetchAll()
})

function openCreateModal() {
  newProjectName.value = ''
  newProjectDescription.value = ''
  showModal.value = true
}

async function handleCreate() {
  if (!newProjectName.value) return

  const project = await store.create({
    name: newProjectName.value,
    description: newProjectDescription.value || undefined
  })

  if (project) {
    showModal.value = false
    router.push(`/projects/${project.id}`)
  }
}

function viewProject(id: string) {
  router.push(`/projects/${id}`)
}

function createSprite(id: string, event: Event) {
  event.stopPropagation()
  router.push(`/projects/${id}/create`)
}

async function deleteProject(id: string, event: Event) {
  event.stopPropagation()
  if (confirm('Delete this project and all its assets?')) {
    await store.remove(id)
  }
}
</script>

<template>
  <div class="projects-view">
    <div class="page-header">
      <h1 class="page-title">PROJECTS</h1>
      <button class="pixel-btn pixel-btn--accent" @click="openCreateModal">
        + NEW PROJECT
      </button>
    </div>

    <div v-if="store.loading" class="loading-state">
      <span class="pixel-loading-text">Loading...</span>
    </div>

    <div v-else-if="store.projects.length === 0" class="empty-state">
      <p>No projects yet. Create your first project to organize your sprites!</p>
      <button class="pixel-btn" @click="openCreateModal">Create Project</button>
    </div>

    <div v-else class="projects-grid">
      <div
        v-for="project in store.projects"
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
          <div class="project-card__actions">
            <button
              class="pixel-btn pixel-btn--secondary"
              style="font-size: 8px; padding: 6px 10px; margin-right: 8px;"
              @click="createSprite(project.id, $event)"
            >
              + SPRITE
            </button>
            <button
              class="pixel-btn pixel-btn--danger"
              style="font-size: 8px; padding: 6px 10px;"
              @click="deleteProject(project.id, $event)"
            >
              DELETE
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Create Modal -->
    <div v-if="showModal" class="pixel-modal-overlay" @click.self="showModal = false">
      <div class="pixel-modal">
        <div class="pixel-modal__header">
          <h3>CREATE PROJECT</h3>
          <button class="pixel-modal__close" @click="showModal = false">&times;</button>
        </div>

        <div class="pixel-modal__body">
          <div class="form-group">
            <label class="form-label">Project Name</label>
            <input
              v-model="newProjectName"
              class="pixel-input"
              placeholder="My Game Characters"
            />
          </div>

          <div class="form-group">
            <label class="form-label">Description (Optional)</label>
            <textarea
              v-model="newProjectDescription"
              class="pixel-textarea"
              placeholder="Describe your project..."
              rows="3"
            />
          </div>
        </div>

        <div class="pixel-modal__footer">
          <button class="pixel-btn" @click="showModal = false">CANCEL</button>
          <button class="pixel-btn pixel-btn--accent" @click="handleCreate" :disabled="!newProjectName">
            CREATE
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.projects-view {
  max-width: 1200px;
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

.projects-grid {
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

.project-card__actions {
  display: flex;
  gap: 8px;
}

.project-card__date {
  font-size: 8px;
  color: var(--pixel-text-muted);
}

.form-group {
  margin-bottom: 16px;
}

.form-label {
  display: block;
  font-size: 10px;
  color: var(--pixel-text-muted);
  margin-bottom: 8px;
  text-transform: uppercase;
}
</style>
