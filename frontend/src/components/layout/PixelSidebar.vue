<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()

const menuItems = [
  { path: '/dashboard', label: 'Dashboard', icon: '[D]' },
  { path: '/projects', label: 'Projects', icon: '[P]' },
  { path: '/profile', label: 'Profile', icon: '[U]' },
  { path: '/settings', label: 'Settings', icon: '[S]' }
]

const isActive = (path: string) => {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}
</script>

<template>
  <aside class="pixel-sidebar">
    <nav class="pixel-sidebar__nav">
      <router-link
        v-for="item in menuItems"
        :key="item.path"
        :to="item.path"
        :class="['pixel-sidebar__item', { 'pixel-sidebar__item--active': isActive(item.path) }]"
      >
        <span class="pixel-sidebar__icon">{{ item.icon }}</span>
        <span class="pixel-sidebar__label">{{ item.label }}</span>
      </router-link>
    </nav>

    <div class="pixel-sidebar__footer">
      <p class="text-xs text-center" style="color: var(--pixel-text-muted);">
        v0.1.0
      </p>
    </div>
  </aside>
</template>

<style scoped>
.pixel-sidebar {
  width: 200px;
  background: var(--pixel-bg-medium);
  border-right: 4px solid var(--pixel-border);
  display: flex;
  flex-direction: column;
}

.pixel-sidebar__nav {
  flex: 1;
  padding: 16px 0;
}

.pixel-sidebar__item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  color: var(--pixel-text-muted);
  text-decoration: none;
  font-size: 10px;
  transition: all 0.2s ease;
  border-left: 4px solid transparent;
}

.pixel-sidebar__item:hover {
  color: var(--pixel-text);
  background: var(--pixel-bg-light);
}

.pixel-sidebar__item--active {
  color: var(--pixel-primary);
  background: var(--pixel-bg-dark);
  border-left-color: var(--pixel-primary);
}

.pixel-sidebar__icon {
  font-size: 10px;
  width: 32px;
}

.pixel-sidebar__footer {
  padding: 16px;
  border-top: 2px solid var(--pixel-border);
}
</style>
