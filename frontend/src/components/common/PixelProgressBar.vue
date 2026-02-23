<script setup lang="ts">
defineProps<{
  value: number
  max?: number
  showText?: boolean
  indeterminate?: boolean
}>()
</script>

<template>
  <div :class="['pixel-progress', { 'pixel-progress--indeterminate': indeterminate }]">
    <div
      class="pixel-progress__bar"
      :style="{ width: indeterminate ? '' : `${(value / (max || 100)) * 100}%` }"
    />
    <span v-if="showText && !indeterminate" class="pixel-progress__text">
      {{ Math.round((value / (max || 100)) * 100) }}%
    </span>
  </div>
</template>
