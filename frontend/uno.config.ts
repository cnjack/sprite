import { defineConfig, presetUno, presetAttributify, presetIcons } from 'unocss'

export default defineConfig({
  presets: [
    presetUno(),
    presetAttributify(),
    presetIcons({
      scale: 1.2,
      cdn: 'https://esm.sh/'
    })
  ],
  theme: {
    colors: {
      pixel: {
        'bg-dark': '#1a1c2c',
        'bg-medium': '#333c57',
        'bg-light': '#566c86',
        primary: '#29adff',
        secondary: '#00e436',
        accent: '#ffec27',
        danger: '#ff004d',
        warning: '#ffcc00',
        text: '#fff1e8',
        'text-muted': '#7e8b97',
        border: '#5f574f',
        shadow: '#000000'
      }
    }
  },
  shortcuts: {
    'pixel-btn': 'px-6 py-3 font-pixel border-4 border-pixel-border bg-pixel-primary text-pixel-text cursor-pointer transition-transform',
    'pixel-card': 'bg-pixel-bg-medium border-4 border-pixel-border p-4',
    'pixel-input': 'bg-pixel-bg-dark border-4 border-pixel-border px-3 py-2 text-pixel-text font-pixel focus:border-pixel-primary outline-none'
  },
  rules: [
    ['font-pixel', { 'font-family': '"Press Start 2P", "Courier New", monospace' }],
    ['pixelated', { 'image-rendering': 'pixelated' }]
  ]
})
