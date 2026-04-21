import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  // Añade este bloque para fijar la IP y el puerto
  server: {
    host: '138.4.23.5',
    port: 5173,         // Fija el puerto para el orquestador (puedes cambiarlo)
    strictPort: true,   // Si el puerto está ocupado, da error en vez de saltar al 5174
  }
})