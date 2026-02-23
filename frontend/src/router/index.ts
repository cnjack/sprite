import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw, RouteMeta } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'landing',
    component: () => import('@/views/LandingView.vue'),
    meta: { title: 'Sprite - AI Sprite Generator' }
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { title: 'Sign In', requiresGuest: true }
  },
  {
    path: '/dashboard',
    name: 'dashboard',
    component: () => import('@/views/HomeView.vue'),
    meta: { title: 'Dashboard', requiresAuth: true }
  },
  {
    path: '/projects/:projectId/create',
    name: 'project-create',
    component: () => import('@/views/GeneratorView.vue'),
    meta: { title: 'Create Sprite', requiresAuth: true }
  },
  {
    path: '/projects',
    name: 'projects',
    component: () => import('@/views/ProjectsView.vue'),
    meta: { title: 'Projects', requiresAuth: true }
  },
  {
    path: '/projects/:id',
    name: 'project-detail',
    component: () => import('@/views/ProjectDetailView.vue'),
    meta: { title: 'Project Detail', requiresAuth: true }
  },
  {
    path: '/assets',
    name: 'assets',
    redirect: '/projects',
    meta: { title: 'Projects', requiresAuth: true }
  },
  {
    path: '/assets/:id',
    name: 'asset-detail',
    component: () => import('@/views/AssetDetailView.vue'),
    meta: { title: 'Asset Preview', requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'profile',
    component: () => import('@/views/ProfileView.vue'),
    meta: { title: 'My Profile', requiresAuth: true }
  },
  {
    path: '/settings',
    name: 'settings',
    component: () => import('@/views/SettingsView.vue'),
    meta: { title: 'Settings', requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, _from, next) => {
  // Set page title
  document.title = `${to.meta.title || 'Sprite'} - AI Sprite Generator`

  // Check authentication
  const authStore = useAuthStore()
  const requiresAuth = (to.meta as RouteMeta).requiresAuth
  const requiresGuest = (to.meta as RouteMeta).requiresGuest

  if (requiresAuth && !authStore.isAuthenticated) {
    // Redirect to login if not authenticated
    next({ name: 'login', query: { redirect: to.fullPath } })
  } else if (requiresGuest && authStore.isAuthenticated) {
    // Redirect to dashboard if already logged in
    next({ name: 'dashboard' })
  } else {
    next()
  }
})

export default router
