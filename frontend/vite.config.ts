import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import UnoCSS from 'unocss/vite'
import { resolve } from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    UnoCSS()
  ],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 5173,
    host: true, // Listen on all addresses for Docker/PM2
    proxy: {
      '/v1': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
        // Configure WebSocket support for hot reload
        ws: true,
        // Rewrite paths if needed
        // rewrite: (path) => path.replace(/^\/v1/, '/v1')
      }
    }
  },
  // Build configuration for production
  build: {
    outDir: 'dist',
    sourcemap: false,
    minify: 'esbuild',
    // Chunk splitting for better caching
    rollupOptions: {
      output: {
        manualChunks: {
          'vendor': ['vue', 'vue-router', 'pinia'],
          'pixi': ['pixi.js']
        }
      }
    }
  },
  // Preview server for testing production build
  preview: {
    port: 3000,
    host: true
  }
})
