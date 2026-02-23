<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const isLoginMode = ref(true)
const isLoading = ref(false)
const error = ref('')

// Form data
const formData = ref({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  displayName: ''
})

async function handleSubmit() {
  error.value = ''
  isLoading.value = true

  try {
    if (isLoginMode.value) {
      // Login
      await authStore.login(formData.value.username, formData.value.password)
    } else {
      // Register
      // Validate passwords match
      if (formData.value.password !== formData.value.confirmPassword) {
        error.value = 'Passwords do not match'
        isLoading.value = false
        return
      }

      await authStore.register(
        formData.value.username,
        formData.value.email,
        formData.value.password,
        formData.value.displayName || undefined
      )
    }

    // Redirect to dashboard after successful login/register
    router.push('/dashboard')
  } catch (err: unknown) {
    if (err && typeof err === 'object' && 'response' in err) {
      const errorData = (err as { response?: { data?: { detail?: string } } }).response?.data
      error.value = errorData?.detail || 'Operation failed'
    } else if (err instanceof Error) {
      error.value = err.message
    } else {
      error.value = 'Operation failed'
    }
  } finally {
    isLoading.value = false
  }
}

function toggleMode() {
  isLoginMode.value = !isLoginMode.value
  error.value = ''
}
</script>

<template>
  <div class="auth-container">
    <div class="auth-card">
      <div class="auth-header">
        <h1 class="auth-title">
          {{ isLoginMode ? 'Welcome Back' : 'Create Account' }}
        </h1>
        <p class="auth-subtitle">
          {{ isLoginMode ? 'Sign in to your account' : 'Register a new account' }}
        </p>
      </div>

      <form @submit.prevent="handleSubmit" class="auth-form">
        <div class="form-group">
          <label class="form-label" for="username">Username</label>
          <input
            id="username"
            v-model="formData.username"
            type="text"
            class="pixel-input"
            placeholder="Enter your username"
            required
            minlength="3"
          />
        </div>

        <template v-if="!isLoginMode">
          <div class="form-group">
            <label class="form-label" for="email">Email</label>
            <input
              id="email"
              v-model="formData.email"
              type="email"
              class="pixel-input"
              placeholder="Enter your email"
              required
            />
          </div>

          <div class="form-group">
            <label class="form-label" for="displayName">Display Name (Optional)</label>
            <input
              id="displayName"
              v-model="formData.displayName"
              type="text"
              class="pixel-input"
              placeholder="How should we call you?"
            />
          </div>
        </template>

        <div class="form-group">
          <label class="form-label" for="password">Password</label>
          <input
            id="password"
            v-model="formData.password"
            type="password"
            class="pixel-input"
            placeholder="Enter your password"
            required
            minlength="8"
          />
        </div>

        <template v-if="!isLoginMode">
          <div class="form-group">
            <label class="form-label" for="confirmPassword">Confirm Password</label>
            <input
              id="confirmPassword"
              v-model="formData.confirmPassword"
              type="password"
              class="pixel-input"
              placeholder="Confirm your password"
              required
              minlength="8"
            />
          </div>
        </template>

        <div v-if="error" class="error-message">
          {{ error }}
        </div>

        <button
          type="submit"
          class="pixel-btn pixel-btn--primary pixel-btn--full"
          :disabled="isLoading"
        >
          {{ isLoading ? 'Processing...' : (isLoginMode ? 'Sign In' : 'Create Account') }}
        </button>
      </form>

      <div class="auth-footer">
        <p class="auth-switch">
          {{ isLoginMode ? "Don't have an account?" : "Already have an account?" }}
          <button class="auth-link" @click="toggleMode">
            {{ isLoginMode ? 'Sign Up' : 'Sign In' }}
          </button>
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-container {
  min-height: calc(100vh - 60px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  background: var(--pixel-bg);
}

.auth-card {
  width: 100%;
  max-width: 420px;
  padding: 40px;
  background: var(--pixel-bg-medium);
  border: 4px solid var(--pixel-border);
  box-shadow: 8px 8px 0 var(--pixel-border);
}

.auth-header {
  text-align: center;
  margin-bottom: 32px;
}

.auth-title {
  font-size: 18px;
  color: var(--pixel-primary);
  margin-bottom: 8px;
  letter-spacing: 1px;
}

.auth-subtitle {
  font-size: 10px;
  color: var(--pixel-text-muted);
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  font-size: 10px;
  color: var(--pixel-text-muted);
  text-transform: uppercase;
  letter-spacing: 1px;
}

.pixel-input {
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

.pixel-input:focus {
  border-color: var(--pixel-primary);
}

.pixel-input::placeholder {
  color: var(--pixel-text-muted);
  font-size: 8px;
}

.error-message {
  padding: 12px;
  background: var(--pixel-danger);
  color: var(--pixel-text);
  font-size: 8px;
  border: 2px solid var(--pixel-border);
}

.pixel-btn--primary {
  background: var(--pixel-primary);
  border-color: var(--pixel-primary);
  color: var(--pixel-text);
}

.pixel-btn--primary:hover:not(:disabled) {
  background: var(--pixel-primary-dark);
  border-color: var(--pixel-primary-dark);
}

.pixel-btn--full {
  width: 100%;
  padding: 14px;
}

.pixel-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.auth-footer {
  margin-top: 24px;
  text-align: center;
}

.auth-switch {
  font-size: 10px;
  color: var(--pixel-text-muted);
}

.auth-link {
  background: none;
  border: none;
  color: var(--pixel-primary);
  font-family: 'Press Start 2P', monospace;
  font-size: 10px;
  cursor: pointer;
  margin-left: 8px;
}

.auth-link:hover {
  color: var(--pixel-primary-dark);
  text-decoration: underline;
}

@media (max-width: 480px) {
  .auth-card {
    padding: 24px;
  }
}
</style>
