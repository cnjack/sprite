<script setup lang="ts">
defineProps<{
  variant?: 'success' | 'warning' | 'danger' | 'info'
}>()
</script>

<template>
  <span :class="['pixel-badge', variant ? `pixel-badge--${variant}` : 'pixel-badge--info']">
    <slot />
  </span>
</template>
