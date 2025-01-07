import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
// import http from 'http'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [
    vue(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server:{
    proxy:{
      // 字符串简写写法
      '/api': 'http://localhost:8000',
      '/share': 'http://localhost:8000',
	  '/static': 'http://localhost:8000',
      // 带选项写法
      // '/api': {
      //   target: 'http://127.0.0.1:8000',
      //   changeOrigin: true, // 表示开启代理, 允许跨域请求数据
      //   secure: false, // 如果是https接口，需要配置这个参数
      //   agent: new http.Agent(),
      //   // rewrite: (path) => path.replace(/^\/api/, ''),
      // },
    },
  }
})
