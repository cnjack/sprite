import { defineStore } from 'pinia'
import { ref } from 'vue'
import { assetsApi } from '@/api/assets'
import type { Asset, AssetSummary } from '@/api/types'

export const useAssetsStore = defineStore('assets', () => {
  const assets = ref<AssetSummary[]>([])
  const currentAsset = ref<Asset | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchAll() {
    loading.value = true
    error.value = null
    try {
      const response = await assetsApi.list()
      assets.value = response.data
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to fetch assets'
    } finally {
      loading.value = false
    }
  }

  async function fetchByProject(projectId: string) {
    loading.value = true
    error.value = null
    try {
      const response = await assetsApi.listByProject(projectId)
      assets.value = response.data
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to fetch project assets'
    } finally {
      loading.value = false
    }
  }

  async function fetchOne(id: string) {
    loading.value = true
    error.value = null
    try {
      const response = await assetsApi.get(id)
      currentAsset.value = response.data
      return response.data
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to fetch asset'
      return null
    } finally {
      loading.value = false
    }
  }

  async function remove(id: string) {
    try {
      await assetsApi.delete(id)
      assets.value = assets.value.filter(a => a.id !== id)
      if (currentAsset.value?.id === id) {
        currentAsset.value = null
      }
      return true
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to delete asset'
      return false
    }
  }

  async function download(id: string) {
    try {
      const response = await assetsApi.download(id)
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `sprite-${id}.png`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to download asset'
    }
  }

  return {
    assets,
    currentAsset,
    loading,
    error,
    fetchAll,
    fetchByProject,
    fetchOne,
    remove,
    download
  }
})
