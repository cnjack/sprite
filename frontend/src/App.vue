<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'

const route = useRoute()

// LandingView 不使用 AppLayout，因为它有自己的 header
const isLandingView = computed(() => route.name === 'landing')
</script>

<template>
  <div v-if="isLandingView">
    <router-view />
  </div>
  <AppLayout v-else>
    <RouterView />
  </AppLayout>
</template>

<style>
/* 全局样式已在 pixel-theme.css 中定义 */
</style>
