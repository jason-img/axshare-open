<script setup lang="js">
import {useRoute, useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import axios from 'axios'
import {useCookies} from "vue3-cookies"
import {onMounted, reactive, ref} from "vue"
import {jwtDecode} from 'jwt-decode'
import {Notification} from '@element-plus/icons-vue'

const baseUrl = 'http://127.0.0.1:8000'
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
    } else {
      ElMessage.warning('请填写完整信息')
    }
  })
}

</script>

<template>
  <div class="admin-login-container">
    <div class="header">
      <el-icon size="36px">
        <Notification/>
      </el-icon>
      {{ $env.VITE_APP_NAME }}
    </div>
    <div class="admin-login">
      <div class="admin-login-banner">
        <img src="/static/login-banner.png" alt=""/>
      </div>
      <div class="admin-login-form">
        <h3 class="title">管理员登录</h3>

        <el-form :model="postData" :rules="formRules" @submit.prevent="onFormSubmit" ref="ruleFormRef">
          <el-form-item label="" prop="username" style="margin-bottom: 40px">
            <el-input autocomplete="off" v-model="postData.username" placeholder="请输入登录账号"></el-input>
          </el-form-item>
          <el-form-item label="" prop="password" style="margin-bottom: 40px">
            <el-input v-model="postData.password" type="password" placeholder="请输入登录密码"></el-input>
          </el-form-item>
          <el-form-item>
            <el-button native-type="submit" autocomplete="off" :loading="isLoading" type="primary"
                       class="admin-block-button login-btn">
              登录
            </el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>


<style scoped>
.admin-login-container {
  width: 100%;
  height: 100%;
  background: url('/static/login-bg.png') no-repeat fixed;
  background-size: cover;
  overflow: auto;

  .header {
    display: flex;
    align-items: center;
    font-size: 30px;
    color: #fff;
    padding: 25px;

    img {
      margin-right: 24px;
    }
  }

  .admin-login {
    background: #ffffff;
    border-radius: 0;
    padding: 30px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-sizing: border-box;
  }

  .admin-login-banner {
    overflow: hidden;
    height: 100%;
    display: flex;
    align-items: center;

    img {
      height: 450px;
    }
  }

  .login-btn {
    width: 50px;
    line-height: 54px;
    font-size: 16px;
    padding: 0;
  }

  .admin-login-form {
    width: 378px;
    flex-shrink: 0;
    padding: 0 90px;

    .title {
      text-align: center;
      font-size: 30px;
      color: #409eff;
    }
  }
}
</style>