<script>
import { getToken } from '@/utils/auth'

export default {
  name: 'OAuth',
  data() {
    return {
      redirect_uri: '',
      accessToken: '',
      keyword: ''
    }
  },
  beforeMount() {
    this.redirect_uri = this.$route.query.redirect || '/'
    this.keyword = this.$route.query.keyword || 'pmt'
    this.accessToken = getToken()
  },
  methods: {
    handleSubmit() {
      window.location.href = `${this.redirect_uri}?${this.keyword}_server=${window.location.origin}&${this.keyword}_token=${this.accessToken}`
    }
  }
}
</script>

<template>
  <div class="oauth-container">
    <div class="title-container">
      <h3 class="title">OAuth</h3>
      <div class="auth-info">
        <span>该应用正在申请以下权限，请确认</span>
        <ul>
          <li>- 获取基本用户信息</li>
          <li>- 获取项目、版本列表</li>
          <li>- 创建新项目、版本</li>
          <li>- 更新项目、版本html</li>
        </ul>
      </div>
      <el-button class="oauth-btn" type="primary" @click="handleSubmit">确认授权</el-button>
    </div>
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

.oauth-container {
  position: absolute;
  top: 50%;
  left: 50%;
  margin: -200px 0 0 -180px;
  width: 315px;
  height: 350px;
  box-shadow: 0 0 100px rgba(0, 0, 0, .08);
  background-color: #fff;
  color: rgba(0, 0, 0, .65);
  padding: 24px;
}

.oauth-btn {
  width: 267px;
  position: absolute;
  bottom: 24px;
}
</style>
