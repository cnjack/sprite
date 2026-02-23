import api from './index'
import type { Asset, AssetSummary, AssetCreate } from './types'

export const assetsApi = {
  list() {
    return api.get<AssetSummary[]>('/assets')
  },

  listByProject(projectId: string) {
    return api.get<AssetSummary[]>(`/projects/${projectId}/assets`)
  },

  get(id: string) {
    return api.get<Asset>(`/assets/${id}`)
  },

  create(projectId: string, data: AssetCreate) {
    return api.post<Asset>(`/projects/${projectId}/assets`, data)
  },

  delete(id: string) {
    return api.delete(`/assets/${id}`)
  },

  download(id: string) {
    return api.get(`/assets/${id}/download`, {
      responseType: 'blob'
    })
  }
}
