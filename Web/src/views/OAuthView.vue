<script setup lang="js">
import {useRoute, useRouter} from 'vue-router'
import {useCookies} from "vue3-cookies"
import {onBeforeMount} from "vue"

let redirect_uri
let accessToken
const route = useRoute()
const router = useRouter()
const {cookies} = useCookies()

onBeforeMount(async () => {
  redirect_uri = route.query.redirect
  console.log('redirect_uri ->', redirect_uri)
  accessToken = cookies.get('accessToken')
  console.log('accessToken ->', accessToken)
})

function onFormSubmit() {
  if (accessToken) {
    window.location.href = `${redirect_uri}?pmt_server=${window.location.origin}&pmt_token=${accessToken}`
  } else {
    router.push({name: 'login', query: {redirect: '/oauth', origin_redirect: redirect_uri}})
  }
}

</script>

<template>
  <div class="account-card">
    <h1>{{ $env.VITE_APP_NAME }}</h1>
    <div class="auth-info">
      <span>该应用正在申请以下权限，请确认</span>
      <ul>
        <li>- 获取基本用户信息</li>
        <li>- 获取项目列表</li>
        <li>- 创建新项目</li>
        <li>- 更新项目 html</li>
      </ul>
    </div>
    <el-button type="primary" @click="onFormSubmit">确认授权</el-button>
  </div>
</template>

<style scoped>
.auth-info ul {
  margin-top: 8px;
  line-height: 1.75;
  color: #999;
  padding-left: 0;
  list-style: none;
}

.el-button {
  width: 315px;
  position: absolute;
  bottom: 24px;
}
</style>