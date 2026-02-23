<script setup lang="ts">
const modelValue = defineModel<string>()

defineProps<{
  placeholder?: string
  rows?: number
  disabled?: boolean
}>()
</script>

<template>
  <textarea
    v-model="modelValue"
    :placeholder="placeholder"
    :rows="rows || 4"
    :disabled="disabled"
    class="pixel-textarea"
  />
</template>
