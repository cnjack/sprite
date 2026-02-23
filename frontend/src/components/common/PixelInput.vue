<script setup lang="ts">
const modelValue = defineModel<string>()

defineProps<{
  type?: string
  placeholder?: string
  disabled?: boolean
}>()
</script>

<template>
  <input
    v-model="modelValue"
    :type="type || 'text'"
    :placeholder="placeholder"
    :disabled="disabled"
    class="pixel-input"
  />
</template>
