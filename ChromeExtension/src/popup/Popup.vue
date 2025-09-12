<script setup lang="js">
import { ElMessage, ElMessageBox } from 'element-plus'
import { DeleteFilled } from '@element-plus/icons-vue'
import { onBeforeMount, onMounted, ref } from 'vue'

// 服务器字典 {addr: token}
let serverList = ref({})

function clearStorage() {
  ElMessageBox.confirm(`确定要清除全部服务器吗？`, '清除服务器', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'error',
    callback: (action) => {
      if (action === 'confirm') {
        chrome.storage.sync.clear().then(() => {
          ElMessage({
            message: '清除成功',
            type: 'success',
          })
          getServers()
        }).catch(e => {
          console.log('清除失败 ->', e)
          ElMessage({
            message: '清除失败 -> ' + e,
            type: 'error',
          })
        })
      }
    },
  })
}

function getTokenUserinfo(token) {
  const strings = token.split('.')
  // {username: 'jason', exp: 1736384828}
  // return JSON.parse(decodeURIComponent(escape(window.atob(strings[1].replace(/-/g, '+').replace(/_/g, '/')))))
  return JSON.parse(window.atob(strings[1]))
}

function getServers() {
  chrome.storage.sync.get(['tokens', 'lastServer'], ({ tokens, lastServer }) => {
    if (tokens && JSON.stringify(tokens) !== '{}') {
      serverList.value = tokens
    } else {
      serverList.value = {}
    }
  })
}

function logout(server) {
  ElMessageBox.confirm(`确定要删除【${server}】吗？`, '删除服务器', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'error',
    callback: (action) => {
      if (action === 'confirm') {
        chrome.storage.sync.get(['tokens'], ({ tokens }) => {
          if (tokens && JSON.stringify(tokens) !== '{}') {
            serverList.value = tokens
            delete serverList.value[server]
            chrome.storage.sync.set({ tokens: serverList.value }).then(() => {
              ElMessage({
                message: '删除除成功',
                type: 'success',
              })
            })
          }
        })
      }
    },
  })
}

onMounted(() => {
  console.log('onMounted')
})

onBeforeMount(() => {
  console.log('onBeforeMount')
  getServers()
})
</script>

<template>
  <p style="position:absolute; right:0" ><a href="https://github.com/jason-img/axshare-open" target="_blank" title="github项目地址">
    <img src="https://img.shields.io/badge/github-axshare%20open-brightgreen.svg" alt="github"></a>
  </p>
  <main style="min-width: 15rem;">
    <h3 >AxShare Open</h3>
    <div v-if="Object.keys(serverList).length !== 0">
      <h4 style="text-align: left">已记住的服务器</h4>
      <p v-for="(value, key, index) in serverList" style="text-align: left">
        <a class="server-link" :href="key" target="_blank" style="margin: 0" title="打开">{{ key }}</a>
        <el-icon class="close-icon" @click="logout(key)" title="删除服务器">
          <DeleteFilled />
        </el-icon>
      </p>
      <p style="margin-top: 25px">
        <el-button @click="clearStorage" size="small" title="清除全部服务器">Clear All</el-button>
      </p>
    </div>

    <p v-else>没有登录任何服务器</p>
  </main>
</template>

<style scoped>
:root {
  font-family: system-ui,
  -apple-system,
  BlinkMacSystemFont,
  'Segoe UI',
  Roboto,
  Oxygen,
  Ubuntu,
  Cantarell,
  'Open Sans',
  'Helvetica Neue',
  sans-serif;

  color-scheme: light dark;
  background-color: #242424;
}

@media (prefers-color-scheme: light) {
  :root {
    background-color: #fafafa;
  }
}

body {
  color-scheme: light dark;
}

main {
  text-align: center;
  padding: 1em;
  margin: 0 auto;
}

h3 {
  color: #42b983;
  text-transform: uppercase;
  font-size: 1.5rem;
  font-weight: 200;
  line-height: 1.2rem;
  margin: 2rem auto;
}

.close-icon {
  margin-left: 5px;
}

.server-link:hover {
  color: #42b983;
}

.close-icon {
  color: darkred;
  align-self: baseline;
}

.close-icon:hover {
  cursor: pointer;
  color: orangered;
}

a {
  margin: 0.5rem;
  color: #333333;
  text-decoration: none;
}
</style>
