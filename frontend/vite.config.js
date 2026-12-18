import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

// 开发：前端 5173，/api 代理到本地 Spring Boot 8080
// 构建：产物直接输出到 backend-springboot/src/main/resources/static，由 Spring Boot 同源托管
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8080',
        changeOrigin: true
      }
    }
  },
  build: {
    outDir: fileURLToPath(new URL('../backend-springboot/src/main/resources/static', import.meta.url)),
    emptyOutDir: true
  }
})