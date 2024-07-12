<script setup lang="js">
import {useRoute, useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import axios from 'axios'
import {useCookies} from "vue3-cookies"
import {onMounted, ref} from "vue"
import {jwtDecode} from 'jwt-decode'

const baseUrl = 'http://127.0.0.1:8000'
let redirect_uri
let origin_redirect_uri
let accessToken
const username = ref('jason')
const password = ref('1')
const route = useRoute()
const router = useRouter()
const {cookies} = useCookies()

onMounted(async () => {
  redirect_uri = route.query.redirect ? route.query.redirect : '/'
  origin_redirect_uri = route.query.origin_redirect
  accessToken = cookies.get('accessToken')
  if (accessToken) {
    doRedirect()
  }
})

function doRedirect() {
  if (origin_redirect_uri) {
    router.push({path: redirect_uri, query: {redirect: origin_redirect_uri}})
  } else {
    router.push({path: redirect_uri})
  }
}

function onFormSubmit() {
  const formData = new FormData()
  formData.append('username', username.value)
  formData.append('password', password.value)
  axios.post(`${baseUrl}/api/user/login`, formData).then(res => {
    const expTimestamp = jwtDecode(res.data['access_token']).exp
    cookies.set('accessToken', res.data['access_token'], new Date(expTimestamp * 1000))
    ElMessage({
      message: '登录成功',
      type: 'success',
    })
    doRedirect()
  }).catch(e => {
    console.log(e)
    ElMessage({
      message: '登录失败 ->' + e,
      type: 'error',
    })
  })
}

function onFormClean() {
  username.value = ''
  password.value = ''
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
            type="password"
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