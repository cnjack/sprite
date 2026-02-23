<script setup lang="ts">
import PixelHeader from './PixelHeader.vue'
import PixelSidebar from './PixelSidebar.vue'
</script>

<template>
  <div class="app-layout">
    <PixelHeader />
    <div class="app-layout__main">
      <PixelSidebar />
      <main class="app-layout__content">
        <slot />
      </main>
    </div>
  </div>
</template>

<style scoped>
.app-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-layout__main {
  display: flex;
  flex: 1;
}

.app-layout__content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: var(--pixel-bg-dark);
}
</style>
