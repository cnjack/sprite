<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

const apiKeyInput = ref('')
const saved = ref(false)

onMounted(() => {
  apiKeyInput.value = authStore.apiKey
})

function saveApiKey() {
  authStore.setApiKey(apiKeyInput.value)
  saved.value = true
  setTimeout(() => {
    saved.value = false
  }, 2000)
}

function clearApiKey() {
  authStore.clearApiKey()
  apiKeyInput.value = ''
}
</script>

<template>
  <div class="settings-view">
    <h1 class="page-title">SETTINGS</h1>

    <div class="pixel-card settings-section">
      <h2 class="section-title">API CONFIGURATION</h2>

      <div class="form-group">
        <label class="form-label">API Key</label>
        <input
          v-model="apiKeyInput"
          type="password"
          class="pixel-input"
          placeholder="Enter your API key..."
        />
        <p class="form-hint">
          Your API key is stored locally in your browser and never sent to third parties.
        </p>
      </div>

      <div class="form-actions">
        <button class="pixel-btn pixel-btn--accent" @click="saveApiKey">
          SAVE API KEY
        </button>
        <button class="pixel-btn pixel-btn--danger" @click="clearApiKey">
          CLEAR
        </button>
      </div>

      <div v-if="saved" class="success-message pixel-fade-in">
        API Key saved successfully!
      </div>

      <div v-if="authStore.isAuthenticated" class="status-info">
        <span class="pixel-badge pixel-badge--success">API Connected</span>
      </div>
    </div>

    <div class="pixel-card settings-section">
      <h2 class="section-title">ABOUT</h2>

      <div class="about-info">
        <p><strong>Sprite Generator</strong></p>
        <p>AI-powered sprite sheet generation for game developers.</p>
        <p class="version">Version: 0.1.0</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.settings-view {
  max-width: 600px;
  margin: 0 auto;
}

.page-title {
  color: var(--pixel-primary);
  font-size: 16px;
  margin-bottom: 24px;
  letter-spacing: 2px;
}

.settings-section {
  margin-bottom: 24px;
}

.section-title {
  font-size: 12px;
  color: var(--pixel-accent);
  margin-bottom: 20px;
}

.form-group {
  margin-bottom: 20px;
}

.form-label {
  display: block;
  font-size: 10px;
  color: var(--pixel-text-muted);
  margin-bottom: 8px;
  text-transform: uppercase;
}

.form-hint {
  font-size: 8px;
  color: var(--pixel-text-muted);
  margin-top: 8px;
}

.form-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.success-message {
  background: var(--pixel-secondary);
  color: var(--pixel-text);
  padding: 12px;
  font-size: 10px;
  margin-bottom: 16px;
}

.status-info {
  padding-top: 12px;
  border-top: 2px solid var(--pixel-border);
}

.about-info {
  font-size: 10px;
  color: var(--pixel-text-muted);
  line-height: 1.8;
}

.about-info strong {
  color: var(--pixel-text);
}

.version {
  margin-top: 12px;
  color: var(--pixel-text-muted);
}
</style>
