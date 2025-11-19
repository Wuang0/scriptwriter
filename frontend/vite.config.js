import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite';
import path from 'path';
import { fileURLToPath } from 'url';
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
// https://vite.dev/config/
export default defineConfig({
  plugins: [
    react(), 
    tailwindcss()],
  // 🚨 配置模块解析 (Module Resolution)
  resolve: {
    alias: {
      // 1. 设置别名：'@' 映射到 'src' 目录的绝对路径
      '@': path.resolve(__dirname, './src'), 
    },
  },
  server: {
    // 配置代理：将 API 请求代理到后端服务器
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
