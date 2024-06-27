import axios from 'axios'

// 你可以在这里设置一些默认的 axios 配置
const instance = axios.create({
  baseURL: 'http://localhost:8080', // 设置默认的基础 URL
  timeout: 1000, // 设置请求超时时间
  // ... 其他配置
})

// 你可以在这里创建一些 API 方法
export function doListProject() {
  return instance.get('/project/list')
}

export function doUploadFile(projectId, filepath, data) {
  console.log('fake doUploadFile ->', projectId, filepath)
  return instance.post('/project/' + projectId + '/file/upload?filepath=' + filepath, data)
}

// ... 其他 API 方法
