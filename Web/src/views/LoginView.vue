<script setup lang="js">
import {useRoute, useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import axios from 'axios'
import {useCookies} from "vue3-cookies"
import {onBeforeMount, ref} from "vue"

let redirect_uri = undefined
let origin_redirect_uri = undefined
let accessToken = undefined
const username = ref('')
const password = ref('')

const router = useRouter()
const route = useRoute()

onBeforeMount(async () => {
  // 获取动态路由参数
  console.log(route)
  redirect_uri = route.query.redirect
  origin_redirect_uri = route.query.origin_redirect
  console.log('redirect_uri ->', redirect_uri)
  console.log('origin_redirect_uri ->', origin_redirect_uri)

  accessToken = getCookies('accessToken')
  if (accessToken) {
    redirectTo()
  }
})

function getCookies(name) {
  const {cookies} = useCookies()
  return cookies.get(name)
}

function setCookies(name, value, expireTimes) {
  const {cookies} = useCookies()
  cookies.set(name, value, expireTimes)
}

function redirectTo() {
  router.push({path: redirect_uri, query:{redirect: origin_redirect_uri}})
}

function onFormSubmit() {
  const formData = new FormData()
  formData.append('username', username.value)
  formData.append('password', password.value)
  axios.post('http://127.0.0.1:8000/api/user/login', formData).then(res => {
    console.log(res.data)
    setCookies('accessToken', res.data.access_token, 1)
    if (redirect_uri) {
      redirectTo()
    }
  }).catch(e => {
    console.log(e)
    ElMessage({
      message: '登录失败 ->' + e,
      type: 'error',
    })
  })
}

function onFormClean() {
  console.log('onFormClean')
}

</script>

<template>
  <div class="login">
    <el-form>
      <el-form-item label="用户名" prop="username">
        <el-input
            v-model="username"
            class="username"
            placeholder="请输入用户名"
            size="small"
            style="margin-bottom: 5px;"
        />
      </el-form-item>
      <el-form-item label="密码" prop="password">
        <el-input
            v-model="password"
            class="password"
            placeholder="请输入密码"
            size="small"
            style="margin-bottom: 5px;"
        />
      </el-form-item>
      <el-button type="primary" size="small" @click="onFormSubmit">登录</el-button>
      <el-button size="small" @click="onFormClean">清除</el-button>
    </el-form>
  </div>
</template>

<style scoped>

</style>