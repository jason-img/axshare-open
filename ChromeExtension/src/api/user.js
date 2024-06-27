import axios from 'axios';

// 你可以在这里设置一些默认的 axios 配置
const instance = axios.create({
  baseURL: 'https://api.example.com', // 设置默认的基础 URL
  timeout: 1000, // 设置请求超时时间
  // ... 其他配置
});

// 你可以在这里创建一些 API 方法
export function doAuth() {
  return instance.get('/user/auth');
}

// ... 其他 API 方法
