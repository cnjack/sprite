import api from './index'
import type { Project, ProjectSummary, ProjectCreate, ProjectUpdate } from './types'

export const projectsApi = {
  list() {
    return api.get<ProjectSummary[]>('/projects')
  },

  get(id: string) {
    return api.get<Project>(`/projects/${id}`)
  },

  create(data: ProjectCreate) {
    return api.post<Project>('/projects', data)
  },

  update(id: string, data: ProjectUpdate) {
    return api.patch<Project>(`/projects/${id}`, data)
  },

  delete(id: string) {
    return api.delete(`/projects/${id}`)
  }
}
