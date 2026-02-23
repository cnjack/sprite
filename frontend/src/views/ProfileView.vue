<script setup lang="ts">
import { ref, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

const isEditing = ref(false)
const isSaving = ref(false)
const error = ref('')
const success = ref('')

const editForm = ref({
  display_name: '',
  bio: '',
  avatar_url: ''
})

// Initialize form with current user data
if (authStore.currentUser) {
  editForm.value.display_name = authStore.currentUser.display_name || ''
  editForm.value.bio = authStore.currentUser.bio || ''
  editForm.value.avatar_url = authStore.currentUser.avatar_url || ''
}

const isSavingDisabled = computed(() => {
  return isSaving.value || (
    editForm.value.display_name === authStore.currentUser?.display_name &&
    editForm.value.bio === authStore.currentUser?.bio &&
    editForm.value.avatar_url === authStore.currentUser?.avatar_url
  )
})

function startEditing() {
  if (authStore.currentUser) {
    editForm.value.display_name = authStore.currentUser.display_name || ''
    editForm.value.bio = authStore.currentUser.bio || ''
    editForm.value.avatar_url = authStore.currentUser.avatar_url || ''
  }
  isEditing.value = true
  error.value = ''
  success.value = ''
}

function cancelEditing() {
  isEditing.value = false
  error.value = ''
  success.value = ''
}

async function saveProfile() {
  isSaving.value = true
  error.value = ''
  success.value = ''

  try {
    await authStore.updateProfile(editForm.value)
    success.value = 'Profile updated successfully!'
    isEditing.value = false
  } catch (err: unknown) {
    if (err instanceof Error) {
      error.value = err.message
    } else {
      error.value = 'Failed to update profile'
    }
  } finally {
    isSaving.value = false
  }
}

function handleLogout() {
  authStore.logout()
  window.location.href = '/login'
}

const memberSince = computed(() => {
  if (!authStore.currentUser?.created_at) return ''
  const date = new Date(authStore.currentUser.created_at)
  return date.toLocaleDateString('en-US', { year: 'numeric', month: 'long' })
})
</script>

<template>
  <div class="profile-container">
    <div class="profile-card">
      <!-- Profile Header -->
      <div class="profile-header">
        <div class="profile-avatar-section">
          <div class="profile-avatar">
            <img
              v-if="authStore.currentUser?.avatar_url"
              :src="authStore.currentUser.avatar_url"
              :alt="authStore.currentUser?.display_name || authStore.currentUser?.username"
              class="avatar-image"
            />
            <span v-else class="avatar-placeholder">
              {{ (authStore.currentUser?.display_name?.[0] || authStore.currentUser?.username?.[0] || 'U').toUpperCase() }}
            </span>
          </div>
          <div class="profile-info">
            <h1 class="profile-name">
              {{ authStore.currentUser?.display_name || authStore.currentUser?.username }}
            </h1>
            <p class="profile-username">@{{ authStore.currentUser?.username }}</p>
            <p class="profile-member-since">Member since {{ memberSince }}</p>
          </div>
        </div>

        <div class="profile-actions">
          <button
            v-if="!isEditing"
            class="pixel-btn pixel-btn--secondary"
            @click="startEditing"
          >
            Edit Profile
          </button>
          <template v-else>
            <button
              class="pixel-btn pixel-btn--secondary"
              @click="cancelEditing"
              :disabled="isSaving"
            >
              Cancel
            </button>
            <button
              class="pixel-btn pixel-btn--primary"
              @click="saveProfile"
              :disabled="isSavingDisabled"
            >
              {{ isSaving ? 'Saving...' : 'Save Changes' }}
            </button>
          </template>
        </div>
      </div>

      <!-- Messages -->
      <div v-if="error" class="error-message">
        {{ error }}
      </div>
      <div v-if="success" class="success-message">
        {{ success }}
      </div>

      <!-- Profile Content -->
      <div class="profile-content">
        <!-- Email (Read-only) -->
        <div class="profile-field">
          <label class="field-label">Email</label>
          <div class="field-value field-value--readonly">
            {{ authStore.currentUser?.email }}
            <span class="readonly-badge">Read-only</span>
          </div>
        </div>

        <!-- Display Name -->
        <div class="profile-field">
          <label class="field-label" for="displayName">Display Name</label>
          <input
            v-if="isEditing"
            id="displayName"
            v-model="editForm.display_name"
            type="text"
            class="pixel-input"
            placeholder="Your display name"
            maxlength="100"
          />
          <div v-else class="field-value">
            {{ authStore.currentUser?.display_name || 'Not set' }}
          </div>
        </div>

        <!-- Bio -->
        <div class="profile-field">
          <label class="field-label" for="bio">Bio</label>
          <textarea
            v-if="isEditing"
            id="bio"
            v-model="editForm.bio"
            class="pixel-textarea"
            placeholder="Tell us about yourself"
            rows="4"
            maxlength="500"
          />
          <div v-else class="field-value field-value--multiline">
            {{ authStore.currentUser?.bio || 'No bio yet' }}
          </div>
        </div>

        <!-- Avatar URL -->
        <div class="profile-field">
          <label class="field-label" for="avatarUrl">Avatar URL</label>
          <input
            v-if="isEditing"
            id="avatarUrl"
            v-model="editForm.avatar_url"
            type="url"
            class="pixel-input"
            placeholder="https://example.com/avatar.png"
          />
          <div v-else class="field-value">
            {{ authStore.currentUser?.avatar_url || 'No avatar' }}
          </div>
        </div>
      </div>

      <!-- Logout Section -->
      <div class="profile-logout-section">
        <button
          class="pixel-btn pixel-btn--danger pixel-btn--full"
          @click="handleLogout"
        >
          Sign Out
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.profile-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 40px 20px;
}

.profile-card {
  background: var(--pixel-bg-medium);
  border: 4px solid var(--pixel-border);
  box-shadow: 8px 8px 0 var(--pixel-border);
}

.profile-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 32px;
  border-bottom: 4px solid var(--pixel-border);
  background: var(--pixel-bg-dark);
}

.profile-avatar-section {
  display: flex;
  align-items: center;
  gap: 24px;
}

.profile-avatar {
  width: 80px;
  height: 80px;
  border-radius: 8px;
  border: 4px solid var(--pixel-border);
  overflow: hidden;
  background: var(--pixel-bg);
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-placeholder {
  font-size: 32px;
  font-weight: bold;
  color: var(--pixel-primary);
}

.profile-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.profile-name {
  font-size: 18px;
  color: var(--pixel-primary);
  margin: 0;
  letter-spacing: 1px;
}

.profile-username {
  font-size: 10px;
  color: var(--pixel-text-muted);
  margin: 0;
}

.profile-member-since {
  font-size: 8px;
  color: var(--pixel-text-muted);
  margin: 0;
}

.profile-actions {
  display: flex;
  gap: 12px;
}

.profile-content {
  padding: 32px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.profile-field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.field-label {
  font-size: 10px;
  color: var(--pixel-text-muted);
  text-transform: uppercase;
  letter-spacing: 1px;
}

.field-value {
  font-size: 12px;
  color: var(--pixel-text);
  padding: 12px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  min-height: 20px;
}

.field-value--readonly {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.readonly-badge {
  font-size: 8px;
  color: var(--pixel-text-muted);
  text-transform: uppercase;
}

.field-value--multiline {
  white-space: pre-wrap;
  line-height: 1.6;
}

.pixel-input,
.pixel-textarea {
  width: 100%;
  padding: 12px;
  font-family: 'Press Start 2P', monospace;
  font-size: 10px;
  background: var(--pixel-bg-dark);
  border: 2px solid var(--pixel-border);
  color: var(--pixel-text);
  outline: none;
  transition: border-color 0.2s;
}

.pixel-input:focus,
.pixel-textarea:focus {
  border-color: var(--pixel-primary);
}

.pixel-input::placeholder,
.pixel-textarea::placeholder {
  color: var(--pixel-text-muted);
  font-size: 8px;
}

.pixel-textarea {
  resize: vertical;
  min-height: 80px;
}

.error-message {
  margin: 0 32px;
  padding: 12px;
  background: var(--pixel-danger);
  color: var(--pixel-text);
  font-size: 8px;
  border: 2px solid var(--pixel-border);
}

.success-message {
  margin: 0 32px;
  padding: 12px;
  background: var(--pixel-success);
  color: var(--pixel-text);
  font-size: 8px;
  border: 2px solid var(--pixel-border);
}

.profile-logout-section {
  padding: 32px;
  border-top: 4px solid var(--pixel-border);
  background: var(--pixel-bg-dark);
}

.pixel-btn--full {
  width: 100%;
}

.pixel-btn--danger {
  background: var(--pixel-danger);
  border-color: var(--pixel-danger);
  color: var(--pixel-text);
}

.pixel-btn--danger:hover {
  background: #c53030;
  border-color: #c53030;
}

@media (max-width: 640px) {
  .profile-header {
    flex-direction: column;
    text-align: center;
    gap: 20px;
  }

  .profile-avatar-section {
    flex-direction: column;
  }

  .profile-actions {
    width: 100%;
  }

  .profile-content,
  .profile-logout-section {
    padding: 20px;
  }
}
</style>
