// Nuxt 4 Configuration
export default defineNuxtConfig({
  future: {
    compatibilityVersion: 4
  },
  css: ['~/assets/css/main.css'],
  nitro: {
    devProxy: {
      '/api': {
        target: 'http://localhost:8000/api',
        changeOrigin: true
      },
      '/webhooks': {
        target: 'http://localhost:8000/webhooks',
        changeOrigin: true
      }
    }
  },
  app: {
    head: {
      title: 'Multi-Channel Scheduled Agent Console (Nuxt 4)',
      link: [
        { rel: 'preconnect', href: 'https://fonts.googleapis.com' },
        { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' },
        { rel: 'stylesheet', href: 'https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap' }
      ]
    }
  }
})
