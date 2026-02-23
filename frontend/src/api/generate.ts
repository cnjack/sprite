import api from './index'
import type { GenerationRequest, GenerationResponse, RequestStatusResponse } from './types'

export const generateApi = {
  create(data: GenerationRequest) {
    return api.post<GenerationResponse>('/generate', data)
  },

  getStatus(requestId: string) {
    return api.get<RequestStatusResponse>(`/requests/${requestId}`)
  },

  downloadSpriteSheet(requestId: string) {
    return api.get(`/requests/${requestId}/download`, {
      responseType: 'blob'
    })
  }
}
