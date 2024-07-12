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