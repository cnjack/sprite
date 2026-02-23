<script setup lang="ts">
defineProps<{
  title?: string
}>()
</script>

<template>
  <div class="pixel-card">
    <div v-if="title || $slots.header" class="pixel-card__header">
      <slot name="header">
        <h3 class="text-sm">{{ title }}</h3>
      </slot>
    </div>
    <div class="pixel-card__body">
      <slot />
    </div>
    <div v-if="$slots.footer" class="pixel-card__footer">
      <slot name="footer" />
    </div>
  </div>
</template>

<style scoped>
.pixel-card__header h3 {
  margin: 0;
  color: var(--pixel-primary);
}
</style>
