<script setup lang="js">
import {useRoute, useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import axios from 'axios'
import {useCookies} from "vue3-cookies"
import {onMounted, reactive, ref} from "vue"
import {jwtDecode} from 'jwt-decode'
import {User, Lock} from '@element-plus/icons-vue'

let redirect_uri
let origin_redirect_uri
let accessToken
const isLoading = ref(false)
// 表单校验ref
const ruleFormRef = ref()
const postData = reactive({
  username: 'jason',
  password: '1'
})
const formRules = {
  username: [
    {required: true, message: '请输入用户名', trigger: 'blur'},
  ],
  password: [
    {required: true, message: '请输入密码', trigger: 'blur'},
  ],
}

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
  ruleFormRef.value.validate((valid) => {
    if (valid) {
      const formData = new FormData()
      formData.append('username', postData.username)
      formData.append('password', postData.password)
      axios.post(`/api/user/login`, formData).then(res => {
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
    } else {
      ElMessage.warning('请填写完整信息')
    }
  })
}

</script>

<template>
  <div class="account-card">
    <h1>{{ $env.VITE_APP_NAME }}</h1>
    <div>
      <el-form :model="postData" :rules="formRules" @submit.prevent="onFormSubmit" ref="ruleFormRef">
        <el-form-item label="" prop="username">
          <el-input :prefix-icon="User" v-model="postData.username" placeholder="请输入登录账号"></el-input>
        </el-form-item>
        <el-form-item label="" prop="password">
          <el-input :prefix-icon="Lock" v-model="postData.password" type="password"
                    placeholder="请输入登录密码"></el-input>
        </el-form-item>
        <el-form-item label="">
          <p class="tips-forget">
            <el-link class="tips-link" @click="router.push({name: 'find_password'})">忘记密码</el-link>
          </p>
          <el-button native-type="submit" :loading="isLoading" type="primary" style="position: unset;">
            登录
          </el-button>
        </el-form-item>
      </el-form>
    </div>
    <div class="tips-container">

      <p>没有账号？
        <el-link class="tips-link" @click="router.push({name: 'reg'})">立即注册</el-link>
      </p>
      <p>登录或注册既表示同意《
        <el-link class="tips-link" href="/services_agreement">
          {{ $env.VITE_APP_NAME }} 服务协议
        </el-link>
        》
      </p>
    </div>
  </div>
</template>

<style scoped>
.el-form-item {
  margin-top: 30px;
}

.tips-container, .tips-forget {
  text-align: right;
  width: 100%;
  font-size: 12px;
}
</style>