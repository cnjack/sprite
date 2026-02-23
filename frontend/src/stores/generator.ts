import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { generateApi } from '@/api/generate'
import type { GenerationRequest, RequestStatusResponse, Style } from '@/api/types'

export const useGeneratorStore = defineStore('generator', () => {
  const currentRequest = ref<RequestStatusResponse | null>(null)
  const isGenerating = ref(false)
  const error = ref<string | null>(null)

  // Character builder fields
  const characterBuilder = ref({
    gender: 'Female',
    character: 'Bard',
    hairstyle: 'wavy black hair',
    top: 'red tunic with ruffled sleeves',
    bottom: 'brown tights',
    shoes: 'pointed black shoes'
  })

  // Build initial prompt from character builder
  const initialPrompt = `Pixel art, sprite sheet, 4x4 grid walking animation: ${characterBuilder.value.gender} ${characterBuilder.value.character}, ${characterBuilder.value.hairstyle}, ${characterBuilder.value.top}, ${characterBuilder.value.bottom}, and ${characterBuilder.value.shoes}, white background, high quality pixel art.`

  const formData = ref<Partial<GenerationRequest>>({
    prompt: initialPrompt,
    sprite_count: 4,
    sprite_size: { width: 64, height: 64 },
    style: 'pixel-art',
    background_color: 'white',
    use_seed: true,
    use_image_to_image: true,
    image_to_image_strength: 1.0  // Gitee AI requires guidance_scale between 1 and 10
  })

  const progress = computed(() => {
    if (!currentRequest.value) return 0
    const statusMap: Record<string, number> = {
      'processing': 10,
      'generating': 30,
      'processing_images': 60,
      'completed': 100,
      'failed': 0
    }
    return statusMap[currentRequest.value.status] || 0
  })

  const isCompleted = computed(() => currentRequest.value?.status === 'completed')
  const isFailed = computed(() => currentRequest.value?.status === 'failed')

  async function generate() {
    if (!formData.value.prompt) {
      error.value = 'Please enter a prompt'
      return null
    }

    isGenerating.value = true
    error.value = null

    try {
      const response = await generateApi.create(formData.value as GenerationRequest)
      currentRequest.value = {
        ...response.data,
        created_at: response.data.created_at
      }
      return response.data.request_id
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Generation failed'
      return null
    } finally {
      isGenerating.value = false
    }
  }

  async function checkStatus(requestId: string) {
    try {
      const response = await generateApi.getStatus(requestId)
      currentRequest.value = response.data
      return response.data
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to check status'
      return null
    }
  }

  function reset() {
    currentRequest.value = null
    isGenerating.value = false
    error.value = null
  }

  function setPrompt(prompt: string) {
    formData.value.prompt = prompt
  }

  function setStyle(style: Style) {
    formData.value.style = style
  }

  function setSize(width: number, height: number) {
    formData.value.sprite_size = { width, height }
  }

  // Character builder functions
  function setCharacterBuilder(builder: Partial<typeof characterBuilder.value>) {
    characterBuilder.value = { ...characterBuilder.value, ...builder }
  }

  function buildPromptFromCharacter(): string {
    const { gender, character, hairstyle, top, bottom, shoes } = characterBuilder.value
    return `Pixel art, sprite sheet, 4x4 grid walking animation: ${gender} ${character}, ${hairstyle}, ${top}, ${bottom}, and ${shoes}, white background, high quality pixel art.`
  }

  function setFormDataFromPrompt(prompt: string) {
    formData.value.prompt = prompt
  }

  return {
    currentRequest,
    isGenerating,
    error,
    formData,
    characterBuilder,
    progress,
    isCompleted,
    isFailed,
    generate,
    checkStatus,
    reset,
    setPrompt,
    setStyle,
    setSize,
    setCharacterBuilder,
    buildPromptFromCharacter,
    setFormDataFromPrompt
  }
})
