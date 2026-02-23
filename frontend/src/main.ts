import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { pinia } from './stores'

// 样式
import 'virtual:uno.css'
import './assets/styles/pixel-theme.css'
import './assets/styles/pixel-components.css'
import './assets/styles/animations.css'

const app = createApp(App)

app.use(pinia)
app.use(router)

app.mount('#app')
