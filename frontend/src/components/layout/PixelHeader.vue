<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const router = useRouter()
const authStore = useAuthStore()
const showUserMenu = ref(false)

function handleLogout() {
  authStore.logout()
  showUserMenu.value = false
  router.push('/login')
}
</script>

<template>
  <header class="pixel-header">
    <div class="pixel-header__brand">
      <router-link to="/" class="pixel-header__logo-link">
        <span class="pixel-header__logo">*&#42;</span>
        <span class="pixel-header__title">SPRITE</span>
      </router-link>
    </div>

    <nav class="pixel-header__nav">
      <router-link to="/dashboard" class="pixel-header__link">Dashboard</router-link>
      <router-link to="/projects" class="pixel-header__link">Projects</router-link>
    </nav>

    <div class="pixel-header__actions">
      <template v-if="authStore.isAuthenticated">
        <!-- User Menu -->
        <div class="user-menu" :class="{ 'user-menu--open': showUserMenu }">
          <button class="user-menu__trigger" @click="showUserMenu = !showUserMenu">
            <div class="user-menu__avatar">
              <img
                v-if="authStore.currentUser?.avatar_url"
                :src="authStore.currentUser.avatar_url"
                :alt="authStore.currentUser.display_name || authStore.currentUser.username"
              />
              <span v-else>
                {{ (authStore.currentUser?.display_name?.[0] || authStore.currentUser?.username?.[0] || 'U').toUpperCase() }}
              </span>
            </div>
            <span class="user-menu__username">{{ authStore.currentUser?.display_name || authStore.currentUser?.username }}</span>
            <span class="user-menu__arrow">{{ showUserMenu ? '▲' : '▼' }}</span>
          </button>

          <div class="user-menu__dropdown">
            <router-link to="/profile" class="user-menu__item" @click="showUserMenu = false">
              <span class="user-menu__item-icon">👤</span>
              Profile
            </router-link>
            <router-link to="/settings" class="user-menu__item" @click="showUserMenu = false">
              <span class="user-menu__item-icon">⚙️</span>
              Settings
            </router-link>
            <hr class="user-menu__separator" />
            <button class="user-menu__item user-menu__item--danger" @click="handleLogout">
              <span class="user-menu__item-icon">🚪</span>
              Sign Out
            </button>
          </div>
        </div>
      </template>
      <template v-else>
        <router-link to="/login" class="pixel-btn pixel-btn--primary pixel-btn--small">
          Sign In
        </router-link>
      </template>
    </div>
  </header>
</template>

<style scoped>
.pixel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  background: var(--pixel-bg-medium);
  border-bottom: 4px solid var(--pixel-border);
}

.pixel-header__brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.pixel-header__logo-link {
  display: flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
}

.pixel-header__logo {
  font-size: 24px;
  color: var(--pixel-accent);
}

.pixel-header__title {
  font-size: 14px;
  color: var(--pixel-primary);
  letter-spacing: 2px;
}

.pixel-header__nav {
  display: flex;
  gap: 8px;
}

.pixel-header__link {
  color: var(--pixel-text-muted);
  text-decoration: none;
  padding: 8px 16px;
  font-size: 10px;
  transition: color 0.2s ease, background 0.2s ease;
}

.pixel-header__link:hover {
  color: var(--pixel-text);
  background: var(--pixel-bg-light);
}

.pixel-header__link.router-link-active {
  color: var(--pixel-primary);
  background: var(--pixel-bg-dark);
}

.pixel-header__actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

/* User Menu */
.user-menu {
  position: relative;
}

.user-menu--open .user-menu__dropdown {
  display: block;
}

.user-menu__trigger {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  cursor: pointer;
  transition: border-color 0.2s;
}

.user-menu__trigger:hover {
  border-color: var(--pixel-primary);
}

.user-menu__avatar {
  width: 24px;
  height: 24px;
  border-radius: 4px;
  border: 2px solid var(--pixel-border);
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--pixel-bg);
}

.user-menu__avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.user-menu__avatar span {
  font-size: 10px;
  font-weight: bold;
  color: var(--pixel-primary);
}

.user-menu__username {
  font-size: 8px;
  color: var(--pixel-text);
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-menu__arrow {
  font-size: 6px;
  color: var(--pixel-text-muted);
}

.user-menu__dropdown {
  display: none;
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 8px;
  min-width: 180px;
  background: var(--pixel-bg-medium);
  border: 4px solid var(--pixel-border);
  box-shadow: 4px 4px 0 var(--pixel-border);
  z-index: 1000;
}

.user-menu__item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  color: var(--pixel-text);
  text-decoration: none;
  font-size: 10px;
  transition: background 0.2s;
}

.user-menu__item:hover {
  background: var(--pixel-bg-dark);
}

.user-menu__item--danger {
  color: var(--pixel-danger);
}

.user-menu__item--danger:hover {
  background: var(--pixel-danger);
  color: var(--pixel-text);
}

.user-menu__item-icon {
  font-size: 12px;
}

.user-menu__separator {
  margin: 0;
  border: none;
  border-top: 2px solid var(--pixel-border);
}

/* Small Button */
.pixel-btn--small {
  padding: 8px 16px;
  font-size: 10px;
}

.pixel-btn--primary {
  background: var(--pixel-primary);
  border-color: var(--pixel-primary);
  color: var(--pixel-text);
}

.pixel-btn--primary:hover {
  background: var(--pixel-primary-dark);
  border-color: var(--pixel-primary-dark);
}

@media (max-width: 768px) {
  .pixel-header {
    flex-wrap: wrap;
    gap: 12px;
  }

  .pixel-header__brand {
    flex: 1;
  }

  .pixel-header__nav {
    order: 3;
    width: 100%;
    justify-content: center;
    flex-wrap: wrap;
  }

  .pixel-header__link {
    padding: 6px 10px;
    font-size: 8px;
  }

  .user-menu__username {
    display: none;
  }
}
</style>
