<script setup lang="js">
import {useCookies} from "vue3-cookies"
import router from "@/router.js";
import {onMounted} from "vue";
import {ElMessage} from "element-plus";
import {Lock, User} from "@element-plus/icons-vue";

let accessToken

const {cookies} = useCookies()
onMounted(async () => {
  accessToken = cookies.get('accessToken')
  if (!accessToken) {
    doRedirect()
  }
})

function doRedirect() {
  router.push({path: "/login"})
}

function onLogout() {
  cookies.remove("accessToken")
  ElMessage({
    message: '您已退出登录！',
    type: 'success',
  })
  doRedirect()
}
</script>

<template>
  <div class="account-card">
    <h1>Home</h1>
    <el-button type="primary" @click="onLogout">退出</el-button>
  </div>
</template>

<style scoped>

</style>