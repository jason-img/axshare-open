<script setup lang="js">
import {useRoute, useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import {useCookies} from "vue3-cookies"
import {onBeforeMount, ref} from "vue"


let redirect_uri = undefined
let accessToken = undefined

const router = useRouter()
const route = useRoute()

onBeforeMount(async () => {
  // 获取查询参数
  redirect_uri = route.query.redirect
  console.log('redirect_uri ->', redirect_uri)

  accessToken = getCookies('accessToken')
})


function getCookies(name) {
  const {cookies} = useCookies()
  return cookies.get(name)
}

function onFormSubmit() {
  if (accessToken) {
    // 有accessToken，直接重定向
    window.location.href = redirect_uri
  } else {
    // 没有accessToken，跳登录页
    router.push({name: 'login', query: {redirect: '/oauth.html', origin_redirect: redirect_uri}})
  }
}

function onFormClean() {
  console.log('onFormClean')
}

</script>

<template>
  <div class="login">
    <el-form>
      <el-button type="primary" size="small" @click="onFormSubmit">授权</el-button>
      <el-button size="small" @click="onFormClean">清除</el-button>
    </el-form>
  </div>
</template>

<style scoped>

</style>