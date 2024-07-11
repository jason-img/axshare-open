<script>
import { useRoute, useRouter } from 'vue-router'
import {ElMessage} from 'element-plus'
import axios from 'axios'

export default {
  name: "LoginView",
  data() {
    return {
      redirect_uri: '',
      username: '',
      password: '',
    }
  },
  created() {
    const route = useRoute()

    // 获取动态路由参数
    this.redirect_uri = route.params.redirect_uri

    // 获取查询参数
    const queryParam = route.query.someQueryParam

    // 你也可以使用router.push或router.replace来改变路由
    // const router = useRouter()
    // router.push({ path: '/user/123' })
    // router.replace({ path: '/user/123' })
  },
  methods: {
    onFormSubmit() {
      const formData = new FormData()
      formData.append('username', this.username)
      formData.append('password', this.password)
      axios.post('http://127.0.0.1:8000/api/user/login', formData).then(res => {
        console.log(res.data)
      }).catch(e => {
        console.log(e)
        ElMessage({
          message: '登录失败 ->' + e,
          type: 'error',
        })
      })
    },
    onFormClean() {

    }
  }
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