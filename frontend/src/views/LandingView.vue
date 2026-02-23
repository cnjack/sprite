<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const isMenuOpen = ref(false)

const isLoggedIn = computed(() => authStore.isAuthenticated)

const features = [
  {
    icon: '🎨',
    title: 'AI-Powered Generation',
    description: 'Generate high-quality 2D sprite sheets from text prompts using advanced AI models like Qwen-Image.'
  },
  {
    icon: '🎮',
    title: 'JSON Metadata Export',
    description: 'Export sprite sheet metadata in standard JSON format. Ready to use in your games.'
  },
  {
    icon: '✨',
    title: 'Smart Processing',
    description: 'Automatic background removal, transparency handling, and frame consistency optimization.'
  },
  {
    icon: '📊',
    title: 'Quality Assessment',
    description: 'Built-in metrics for frame consistency and color quality to ensure professional results.'
  },
  {
    icon: '📁',
    title: 'Asset Management',
    description: 'Organize your sprites into projects. Track, manage, and reuse your generated assets.'
  },
  {
    icon: '🚀',
    title: 'Fast & Modern',
    description: 'Built with FastAPI and Vue 3. RESTful API with real-time generation status updates.'
  }
]

const codeExample = `// Generate a sprite with API
const response = await fetch('/v1/generate', {
  method: 'POST',
  body: JSON.stringify({
    prompt: "A pixel art wizard with magic staff",
    sprite_count: 4,
    sprite_size: { width: 32, height: 32 },
    style: "pixel-art"
  })
})`

function goToCreate() {
  // Redirect to projects page to select/create a project first
  router.push('/projects')
}

function goToDashboard() {
  router.push('/dashboard')
}

function goToProjects() {
  router.push('/projects')
}

function goToLogin() {
  router.push('/login')
}

function openApiDocs() {
  window.open('/docs', '_blank')
}
</script>

<template>
  <div class="landing">
    <!-- Header -->
    <header class="header">
      <div class="header__content">
        <div class="logo">
          <span class="logo__icon">🎮</span>
          <span class="logo__text">Sprite</span>
        </div>

        <button class="menu-toggle" @click="isMenuOpen = !isMenuOpen">
          <span>{{ isMenuOpen ? '✕' : '☰' }}</span>
        </button>

        <nav :class="['nav', { 'nav--open': isMenuOpen }]">
          <a href="#features" class="nav__link" @click="isMenuOpen = false">Features</a>
          <a href="#api" class="nav__link" @click="isMenuOpen = false">API</a>
          <a href="#" class="nav__link" @click.prevent="goToProjects">Projects</a>
          <template v-if="isLoggedIn">
            <button class="nav__btn nav__btn--ghost" @click="goToDashboard">Dashboard</button>
          </template>
          <template v-else>
            <button class="nav__btn nav__btn--ghost" @click="goToLogin">Sign In</button>
          </template>
          <button class="nav__btn" @click="goToCreate">Get Started</button>
        </nav>
      </div>
    </header>

    <!-- Hero Section -->
    <section class="hero">
      <div class="hero__content">
        <div class="hero__badge">AI-Powered Sprite Generation</div>
        <h1 class="hero__title">
          Create <span class="gradient-text">Game Sprites</span><br>
          with AI Magic
        </h1>
        <p class="hero__subtitle">
          Generate professional 2D sprite sheets for your games using AI.
          From text prompts to game-ready assets in seconds.
        </p>
        <div class="hero__actions">
          <button class="btn btn--primary" @click="goToCreate">
            <span>Start Creating</span>
            <span class="btn__arrow">→</span>
          </button>
          <button class="btn btn--secondary" @click="goToDashboard">
            <span>View Dashboard</span>
          </button>
        </div>
        <div class="hero__stats">
          <div class="stat">
            <span class="stat__value">JSON</span>
            <span class="stat__label">Metadata Export</span>
          </div>
          <div class="stat">
            <span class="stat__value">AI</span>
            <span class="stat__label">Powered</span>
          </div>
          <div class="stat">
            <span class="stat__value">∞</span>
            <span class="stat__label">Possibilities</span>
          </div>
        </div>
      </div>
      <div class="hero__visual">
        <div class="sprite-preview">
          <div class="sprite-frame sprite-frame--1">🧙</div>
          <div class="sprite-frame sprite-frame--2">🧙‍♂️</div>
          <div class="sprite-frame sprite-frame--3">⚔️</div>
          <div class="sprite-frame sprite-frame--4">🗡️</div>
        </div>
        <div class="floating-elements">
          <span class="float-item float-item--1">✨</span>
          <span class="float-item float-item--2">🎨</span>
          <span class="float-item float-item--3">👾</span>
          <span class="float-item float-item--4">🎮</span>
        </div>
      </div>
    </section>

    <!-- Features Section -->
    <section id="features" class="features">
      <div class="section-header">
        <h2 class="section-title">Powerful Features</h2>
        <p class="section-subtitle">Everything you need to create stunning game sprites</p>
      </div>
      <div class="features__grid">
        <div v-for="feature in features" :key="feature.title" class="feature-card">
          <span class="feature-card__icon">{{ feature.icon }}</span>
          <h3 class="feature-card__title">{{ feature.title }}</h3>
          <p class="feature-card__desc">{{ feature.description }}</p>
        </div>
      </div>
    </section>

    <!-- API Section -->
    <section id="api" class="api-section">
      <div class="api-section__content">
        <div class="api-section__info">
          <h2 class="section-title">Simple API</h2>
          <p class="api-section__desc">
            Integrate sprite generation into your workflow with our RESTful API.
            Generate sprites programmatically for automation and batch processing.
          </p>
          <ul class="api-features">
            <li>✓ RESTful API with OpenAPI docs</li>
            <li>✓ Async generation with status tracking</li>
            <li>✓ JSON metadata export</li>
            <li>✓ Project & asset management</li>
          </ul>
          <button class="btn btn--primary" @click="openApiDocs">
            View API Docs
          </button>
        </div>
        <div class="api-section__code">
          <div class="code-block">
            <div class="code-block__header">
              <span class="code-block__dots">
                <i></i><i></i><i></i>
              </span>
              <span class="code-block__title">generate-sprite.js</span>
            </div>
            <pre class="code-block__content"><code>{{ codeExample }}</code></pre>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="cta">
      <div class="cta__content">
        <h2 class="cta__title">Ready to Create?</h2>
        <p class="cta__desc">Start generating amazing game sprites today. No setup required.</p>
        <button class="btn btn--primary btn--large" @click="goToCreate">
          Generate Your First Sprite
          <span class="btn__arrow">→</span>
        </button>
      </div>
    </section>

    <!-- Footer -->
    <footer class="footer">
      <div class="footer__content">
        <div class="footer__brand">
          <span class="logo__icon">🎮</span>
          <span class="logo__text">Sprite</span>
        </div>
        <p class="footer__text">
          AI-powered sprite sheet generator for game developers.
        </p>
        <div class="footer__links">
          <a href="#features">Features</a>
          <a href="#api">API</a>
          <a href="https://github.com" target="_blank">GitHub</a>
        </div>
        <p class="footer__copyright">
          © 2024 Sprite. Built with ❤️ for game developers.
        </p>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.landing {
  min-height: 100vh;
  background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%);
  color: #fff;
}

/* Header */
.header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  background: rgba(15, 15, 26, 0.9);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.header__content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 16px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
}

.logo__icon {
  font-size: 24px;
}

.logo__text {
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.menu-toggle {
  display: none;
  background: none;
  border: none;
  color: #fff;
  font-size: 24px;
  cursor: pointer;
}

.nav {
  display: flex;
  align-items: center;
  gap: 32px;
}

.nav__link {
  color: rgba(255, 255, 255, 0.7);
  text-decoration: none;
  font-size: 14px;
  transition: color 0.2s;
}

.nav__link:hover {
  color: #fff;
}

.nav__btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
  padding: 10px 24px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.nav__btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.4);
}

.nav__btn--ghost {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.3);
  margin-right: 8px;
}

.nav__btn--ghost:hover {
  border-color: rgba(255, 255, 255, 0.6);
  box-shadow: none;
  transform: none;
}

/* Hero Section */
.hero {
  padding: 140px 24px 80px;
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
  min-height: 100vh;
}

.hero__badge {
  display: inline-block;
  background: rgba(102, 126, 234, 0.2);
  color: #667eea;
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 24px;
  border: 1px solid rgba(102, 126, 234, 0.3);
}

.hero__title {
  font-size: 56px;
  font-weight: 800;
  line-height: 1.1;
  margin-bottom: 24px;
}

.gradient-text {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.hero__subtitle {
  font-size: 18px;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.6;
  margin-bottom: 32px;
}

.hero__actions {
  display: flex;
  gap: 16px;
  margin-bottom: 48px;
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 14px 28px;
  border-radius: 10px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  border: none;
}

.btn--primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.btn--primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(102, 126, 234, 0.4);
}

.btn--secondary {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.btn--secondary:hover {
  background: rgba(255, 255, 255, 0.15);
}

.btn--large {
  padding: 18px 36px;
  font-size: 16px;
}

.btn__arrow {
  transition: transform 0.2s;
}

.btn:hover .btn__arrow {
  transform: translateX(4px);
}

.hero__stats {
  display: flex;
  gap: 40px;
}

.stat {
  display: flex;
  flex-direction: column;
}

.stat__value {
  font-size: 28px;
  font-weight: 700;
  color: #667eea;
}

.stat__label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
  text-transform: uppercase;
}

/* Hero Visual */
.hero__visual {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
}

.sprite-preview {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  padding: 40px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.sprite-frame {
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40px;
  background: rgba(102, 126, 234, 0.2);
  border-radius: 12px;
  border: 2px solid rgba(102, 126, 234, 0.3);
}

.sprite-frame--1 { animation: bounce 2s infinite; }
.sprite-frame--2 { animation: bounce 2s infinite 0.2s; }
.sprite-frame--3 { animation: bounce 2s infinite 0.4s; }
.sprite-frame--4 { animation: bounce 2s infinite 0.6s; }

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.floating-elements {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.float-item {
  position: absolute;
  font-size: 24px;
  animation: float 4s ease-in-out infinite;
}

.float-item--1 { top: 0; left: 0; animation-delay: 0s; }
.float-item--2 { top: 20%; right: 0; animation-delay: 1s; }
.float-item--3 { bottom: 20%; left: 10%; animation-delay: 2s; }
.float-item--4 { bottom: 0; right: 10%; animation-delay: 3s; }

@keyframes float {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(10deg); }
}

/* Features Section */
.features {
  padding: 80px 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.section-header {
  text-align: center;
  margin-bottom: 60px;
}

.section-title {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 16px;
}

.section-subtitle {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.6);
}

.features__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}

.feature-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 32px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3);
}

.feature-card__icon {
  font-size: 36px;
  margin-bottom: 16px;
  display: block;
}

.feature-card__title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 12px;
}

.feature-card__desc {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.6);
  line-height: 1.6;
}

/* API Section */
.api-section {
  padding: 80px 24px;
  background: rgba(0, 0, 0, 0.2);
}

.api-section__content {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
}

.api-section__desc {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.6;
  margin-bottom: 24px;
}

.api-features {
  list-style: none;
  padding: 0;
  margin-bottom: 32px;
}

.api-features li {
  padding: 8px 0;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
}

.code-block {
  background: #1a1a2e;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.code-block__header {
  background: rgba(255, 255, 255, 0.05);
  padding: 12px 16px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.code-block__dots {
  display: flex;
  gap: 6px;
}

.code-block__dots i {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #ff5f56;
}

.code-block__dots i:nth-child(2) { background: #ffbd2e; }
.code-block__dots i:nth-child(3) { background: #27ca40; }

.code-block__title {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
}

.code-block__content {
  padding: 20px;
  margin: 0;
  overflow-x: auto;
}

.code-block__content code {
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
  color: #a5d6ff;
  line-height: 1.6;
}

/* CTA Section */
.cta {
  padding: 100px 24px;
  text-align: center;
  background: linear-gradient(180deg, transparent 0%, rgba(102, 126, 234, 0.1) 100%);
}

.cta__content {
  max-width: 600px;
  margin: 0 auto;
}

.cta__title {
  font-size: 42px;
  font-weight: 700;
  margin-bottom: 16px;
}

.cta__desc {
  font-size: 18px;
  color: rgba(255, 255, 255, 0.7);
  margin-bottom: 32px;
}

/* Footer */
.footer {
  padding: 60px 24px;
  background: rgba(0, 0, 0, 0.3);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.footer__content {
  max-width: 1200px;
  margin: 0 auto;
  text-align: center;
}

.footer__brand {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.footer__text {
  color: rgba(255, 255, 255, 0.5);
  font-size: 14px;
  margin-bottom: 24px;
}

.footer__links {
  display: flex;
  justify-content: center;
  gap: 32px;
  margin-bottom: 24px;
}

.footer__links a {
  color: rgba(255, 255, 255, 0.7);
  text-decoration: none;
  font-size: 14px;
  transition: color 0.2s;
}

.footer__links a:hover {
  color: #667eea;
}

.footer__copyright {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
}

/* Responsive */
@media (max-width: 968px) {
  .hero {
    grid-template-columns: 1fr;
    text-align: center;
    padding-top: 120px;
  }

  .hero__actions {
    justify-content: center;
  }

  .hero__stats {
    justify-content: center;
  }

  .hero__visual {
    order: -1;
  }

  .features__grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .api-section__content {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .menu-toggle {
    display: block;
  }

  .nav {
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    background: rgba(15, 15, 26, 0.98);
    flex-direction: column;
    padding: 24px;
    gap: 20px;
    display: none;
  }

  .nav--open {
    display: flex;
  }

  .hero__title {
    font-size: 36px;
  }

  .hero__actions {
    flex-direction: column;
    align-items: center;
  }

  .features__grid {
    grid-template-columns: 1fr;
  }

  .section-title {
    font-size: 28px;
  }
}
</style>
