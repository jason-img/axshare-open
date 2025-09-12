import axios from 'axios'
import { Message } from 'element-ui'
import store from '@/store'
import { getToken, getTokenType } from '@/utils/auth'

// 创建 Axios 实例
const service = axios.create({
  baseURL: process.env.VUE_APP_BASE_API, // url = base url + request url
  // withCredentials: true, // 跨域请求时发送 Cookie
  timeout: 5000 // 请求超时时间ms
})

// 请求拦截器
service.interceptors.request.use(
  config => {
    if (store.getters.token) {
      // 如果本地有token，在请求头中添加
      config.headers['authorization'] = getTokenType() + ' ' + getToken()
    }
    return config
  },
  error => {
    // 请求错误
    console.log(error) // for debug
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  /**
   * If you want to get http information such as headers or status
   * Please return  response => response
  */

  /**
   * Determine the request status by custom code
   * Here is just an example
   * You can also judge the status by HTTP Status Code
   */
  response => {
    return response.data
  },
  error => {
    console.log('HTTP ERROR ->', error) // for debug
    switch (error.response.status) {
      case 400:
        console.log(error.response.data)
        break
      case 401:
        console.log('401 Unauthorized')
        break
      case 403:
        console.log('403 Forbidden')
        break
      case 404:
        console.log('404 Not Found')
        break
      case 422: // 不可处理的实体
        console.log('422 Unprocessable Entity')
        for (const value of error.response.data.detail) {
          console.log(value)
          Message({
            message: `${value.msg}: ${value.loc}`,
            type: 'error',
            duration: 5 * 1000
          })
        }
        return Promise.reject(error)
      default:
        console.log('Unhandled error code', error.response.status)
    }

    let msg
    if (error.response.data && error.response.data.detail) {
      msg = `Error ${error.response.status}: ${error.response.data.detail}`
    } else {
      msg = error.error
    }

    Message({
      message: msg,
      type: 'error',
      duration: 5 * 1000
    })
    return Promise.reject(error)
  }
)

export default service
