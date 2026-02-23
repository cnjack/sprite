<script setup lang="ts">
defineProps<{
  variant?: 'primary' | 'secondary' | 'danger' | 'accent'
  loading?: boolean
  disabled?: boolean
}>()

defineEmits<{
  click: []
}>()
</script>

<template>
  <button
    :class="['pixel-btn', variant ? `pixel-btn--${variant}` : '']"
    :disabled="disabled || loading"
    @click="$emit('click')"
  >
    <span v-if="loading" class="pixel-loader inline-block w-4 h-4 mr-2"></span>
    <slot />
  </button>
</template>

<style scoped>
.pixel-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
</style>
