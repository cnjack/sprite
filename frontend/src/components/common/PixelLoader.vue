<script setup lang="ts">
defineProps<{
  size?: 'sm' | 'md' | 'lg'
}>()
</script>

<template>
  <div :class="['pixel-loader', size && `pixel-loader--${size}`]">
    <div class="pixel-loader__dot"></div>
  </div>
</template>

<style scoped>
.pixel-loader {
  display: inline-block;
  position: relative;
}

.pixel-loader--sm {
  width: 16px;
  height: 16px;
}

.pixel-loader--md {
  width: 32px;
  height: 32px;
}

.pixel-loader--lg {
  width: 48px;
  height: 48px;
}

.pixel-loader__dot {
  width: 25%;
  height: 25%;
  background: var(--pixel-primary);
  position: absolute;
  animation: pixel-loader 1s infinite;
}

@keyframes pixel-loader {
  0%, 100% {
    top: 0;
    left: 0;
  }
  25% {
    top: 0;
    left: 75%;
  }
  50% {
    top: 75%;
    left: 75%;
  }
  75% {
    top: 75%;
    left: 0;
  }
}
</style>
