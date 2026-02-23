import { defineStore } from 'pinia'
import { ref } from 'vue'
import { projectsApi } from '@/api/projects'
import type { Project, ProjectSummary, ProjectCreate, ProjectUpdate } from '@/api/types'

export const useProjectsStore = defineStore('projects', () => {
  const projects = ref<ProjectSummary[]>([])
  const currentProject = ref<Project | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchAll() {
    loading.value = true
    error.value = null
    try {
      const response = await projectsApi.list()
      projects.value = response.data
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to fetch projects'
    } finally {
      loading.value = false
    }
  }

  async function fetchOne(id: string) {
    loading.value = true
    error.value = null
    try {
      const response = await projectsApi.get(id)
      currentProject.value = response.data
      return response.data
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to fetch project'
      return null
    } finally {
      loading.value = false
    }
  }

  async function create(data: ProjectCreate) {
    loading.value = true
    error.value = null
    try {
      const response = await projectsApi.create(data)
      await fetchAll()
      return response.data
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to create project'
      return null
    } finally {
      loading.value = false
    }
  }

  async function update(id: string, data: ProjectUpdate) {
    loading.value = true
    error.value = null
    try {
      const response = await projectsApi.update(id, data)
      if (currentProject.value?.id === id) {
        currentProject.value = response.data
      }
      await fetchAll()
      return response.data
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to update project'
      return null
    } finally {
      loading.value = false
    }
  }

  async function remove(id: string) {
    try {
      await projectsApi.delete(id)
      projects.value = projects.value.filter(p => p.id !== id)
      if (currentProject.value?.id === id) {
        currentProject.value = null
      }
      return true
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to delete project'
      return false
    }
  }

  return {
    projects,
    currentProject,
    loading,
    error,
    fetchAll,
    fetchOne,
    create,
    update,
    remove
  }
})
