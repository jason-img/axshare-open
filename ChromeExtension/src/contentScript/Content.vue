<script setup lang="js">
import { onBeforeMount, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'
import { CopyDocument } from '@element-plus/icons-vue'
import clipboard from 'clipboard'

const isDev = process.env.NODE_ENV === 'development'
const ACCESS_TOKEN_EXPIRE_DAYS = 7

// 当前文档Axure 版本
let docInfo = {
  axureVersion: 9,
  docTitle: '',
}
// 本地start 文件所在路径
let localUrl = '/'
// 本地页面地址前缀
let localPagePrefix = ''
// 默认服务器地址
const defaultServer = 'https://axshare_preview.yoyoy.top'
// AxShareOpen 分享路径前缀
const sharePathPrefix = 'share'
// 服务器字典 {addr: token}
let serverList = reactive({})
serverList[defaultServer] = ''
// 状态标识：表单弹窗显示
const formDialogVisible = ref(false)
// 状态标识：项目下拉列表加载中
const loadingProject = ref(false)
// 状态标识：版本下拉列表加载中
const loadingVersion = ref(false)
// 项目下拉列表可选项 [{ id: 'xyz1', name: '项目1', axure_version: 9, shared: 1}]
const projectList = ref([])
// 项目版本下拉列表可选项
const versionList = ref([])
// 表单校验ref
const ruleFormRef = ref()
// 表单字段
const formObj = reactive({
  server: '',
  token: '',
  project: {},
  version: {},
})
// 状态标识：添加项目/服务器
const isAdding = ref(false)
// 添加的项目名称/服务器地址
const addingText = ref('')

// 状态标识：同步中弹窗显示
const syncDialogVisible = ref(false)
// 同步进度
const syncPercentage = ref(0)
// 同步锁id
let sync_lock_code = ref(0)
// 停止同步标识
let stopSyncFlag = false
// 总文件数
let totalFileCount = 0
// 当前已上传文件数
let uploadCount = 0
// 项目链接
const remoteProjectLink = ref('')

// 状态标识：服务弹窗显示
const serviceDialogVisible = ref(false)

// 请求拦截器：携带token进行请求
axios.interceptors.request.use(config => {
  if (!config.headers.Authorization) {
    config.headers.Authorization = formObj.token ? `Bearer ${formObj.token}` : null
  }
  return config
})

// 返回拦截器：认证失败，删除token
axios.interceptors.response.use(
  res => {
    return res
  }, error => {
    if (error.response.status === 401) {
      // 认证失败，清除登录状态
      formObj.token = ''
      serverList[formObj.server] = ''
      setTokenStorage()
    }
    return Promise.reject(error)
  },
)


// 表单校验规则
const formRules = {
  server: [
    {
      required: true,
      message: '请输入服务器地址',
      trigger: 'blur',
    },
    {
      type: 'url',
      message: '请输入有效的服务器地址',
      trigger: ['blur', 'change'],
    },
  ],
  project: [
    {
      required: true,
      message: '请选择要同步的原型项目',
      trigger: 'blur',
    },
  ],
  version: [
    {
      required: true,
      message: '请选择项目版本',
      trigger: 'blur',
    },
  ],
}


onBeforeMount(async () => {
  // console.log('document.location ->', document.location)
  // 授权登录后回调原型地址，从url中获取授权的token
  const matchedUrlToken = document.location.href.match(/[?&]pmt_token=([^#&]{10,255})/)
  if (matchedUrlToken) {
    const matchServer = document.location.href.match(/[?&]pmt_server=([^#&]{10,255})/)

    const serverAddr = matchServer ? matchServer[1] : defaultServer

    const { tokens } = await chrome.storage.sync.get(['tokens'])
    if (tokens && JSON.stringify(tokens) !== '{}') {
      serverList = reactive(tokens)
    }
    serverList[serverAddr] = matchedUrlToken[1]

    setTokenStorage()

    ElMessage({
      message: '授权成功',
      type: 'success',
    })

    // 从地址栏删除认证信息（不保留地址栏历史记录）
    document.location.href = document.location.origin + document.location.pathname
  }

  chrome.storage.sync.get(['tokens', 'lastServer'], ({ tokens, lastServer }) => {
    if (tokens && JSON.stringify(tokens) !== '{}') {
      serverList = reactive(tokens)
      for (const addr in tokens) {
        if (tokens[addr]) {
          const userinfo = getTokenUserinfo(tokens[addr])
          // console.log('userinfo ->', userinfo)
          // console.log('addr ->', addr)
          // console.log('token ->', tokens[addr])
          // TOKEN 有效期小于3天则刷新
          // console.log('userinfo[\'exp\'] > Date.now() / 1000 ->', userinfo['exp'] > Date.now() / 1000)
          // console.log('userinfo[\'exp\'] < Date.now() / 1000 + 60 * 60 * 24 * 3 ->', userinfo['exp'] < Date.now() / 1000 + 60 * 60 * 24 * 3)
          if (userinfo['exp'] > Date.now() / 1000 && userinfo['exp'] < Date.now() / 1000 + 60 * 60 * 24 * 3) {
            refreshToken(addr, tokens[addr])
          }
        }
      }
    }

    if (serverList.hasOwnProperty(lastServer)) {
      formObj.server = lastServer
      formObj.token = serverList[lastServer]
    } else {
      const _map = new Map(Object.entries(serverList))
      const _server = _map.keys().next().value
      if (_server) {
        formObj.server = _server
        formObj.token = _map.get(_server)
      }
    }
  })
})

onMounted(() => {
  // console.log('onMounted')

  const _arr = window.location.href.split('/')
  localUrl = _arr.slice(0, _arr.length - 1).join('/') + '/'

  // 监听消息，获取当前文档Axure 版本
  window.addEventListener('message', (evt) => {
    if (evt.data.type && evt.data.type === 'setDocInfo') {
      docInfo = evt.data.message
      if (isDev) console.log('docInfo ->', docInfo)
    }
  }, false)

  // 发送消息
  chrome.runtime.sendMessage({ type: 'getDocInfo' })
  injectIcon()
})


function getTokenUserinfo(token) {
  const strings = token.split('.')
  // {username: 'jason', exp: 1736384828}
  // return JSON.parse(decodeURIComponent(escape(window.atob(strings[1].replace(/-/g, '+').replace(/_/g, '/')))))
  // window.atob() 对经过 Base64 编码的字符串进行解码
  return JSON.parse(window.atob(strings[1]))
}


async function refreshToken(serverAddr, token) {
  /*
  * 刷新token
  */
  axios.post(`${serverAddr}/api/user/token/refresh`,
    null,
    { headers: { Authorization: `Bearer ${token}` } },
  ).then(res => {
    console.log(`refreshToken：${serverAddr} ->`, res.data)
    serverList[serverAddr] = res.data['access_token']
    // console.log('serverList ->', serverList)
    setTokenStorage()
  }).catch(e => {
    console.log(`刷新Token失败：${serverAddr} ->`, e)
  })


}

function setTokenStorage() {
  /*
  * 将服务器token 保存到storage
  */
  // console.log('setTokenStorage')
  chrome.storage.sync.set({ tokens: serverList })
}


function onServerChanged() {
  /*
  * [服务器地址]字段值改变
  */
  ruleFormRef.value.validate((valid) => {
    if (valid) {
      formObj.token = serverList[formObj.server]
      projectList.value = []
      formObj.project = {}
      formObj.version = {}
      // 更新【最近选择的服务器】
      chrome.storage.sync.set({ lastServer: formObj.server })
    }
  })
}


function getRemoteProjects(query) {
  /*
  * 请求项目列表
  */
  if (formObj.server === undefined) return
  loadingProject.value = true
  axios.get(`${formObj.server}/api/project/list?disabled=0&query=${query}`).then(res => {
    if (res.data.length > 0) {
      projectList.value = res.data
    } else {
      projectList.value = [{ 'name': 'No data', 'disabled': true }]
    }
  }).catch(e => {
    projectList.value = []
    console.log(e)
    ElMessage({
      message: '获取项目列表失败 ->' + e,
      type: 'error',
    })
  }).finally(() => {
    loadingProject.value = false
  })
}

function getRemoteVersions(version_name) {
  /*
  * 请求项目版本列表
  */
  if (formObj.project === undefined || formObj.project.code === undefined) return
  let url = `${formObj.server}/api/version/list?disabled=0&project_code=${formObj.project.code}`
  if (version_name !== null) {
    url += `&version_name=${version_name}`
  }

  loadingVersion.value = true
  axios.get(url).then(res => {
    if (res.data.length > 0) {
      versionList.value = res.data
    } else {
      versionList.value = [{ 'name': 'No data', 'disabled': true }]
    }
  }).catch(e => {
    console.log(e)
    ElMessage({
      message: '获取项目版本列表失败 ->' + e,
      type: 'error',
    })
  }).finally(() => {
    loadingVersion.value = false
  })
}

function onAddProjectConfirm() {
  /*
  * 确认添加项目，调接口创建、返回项目
  */
  if (!addingText.value) {
    ElMessage({
      message: '项目名称不能为空',
      type: 'error',
    })
    return
  }

  const data = { name: addingText.value, axure_version: docInfo.axureVersion }

  axios.post(`${formObj.server}/api/project/create`, data).then(res => {
    projectList.value.push(res.data)
    formObj.project = res.data
    clearAddingState()
  }).catch(e => {
    console.log(e)
    ElMessage({
      message: '创建项目失败 ->' + e,
      type: 'error',
    })
  })
}


function onAddVersionConfirm() {
  /*
  * 确认添加版本，调接口创建、返回项目
  */
  if (!addingText.value) {
    ElMessage({
      message: '版本名称不能为空',
      type: 'error',
    })
    return
  }

  const data = {
    version_name: addingText.value,
    axure_version: docInfo.axureVersion,
    project_code: formObj.project.code,
  }

  axios.post(`${formObj.server}/api/version/create`, data).then(res => {
    versionList.value.push(res.data)
    formObj.version = res.data
    clearAddingState()
  }).catch(e => {
    console.log(e)
    ElMessage({
      message: '创建版本失败 ->' + e,
      type: 'error',
    })
  })
}


function onAddServerConfirm() {
  /*
  * 确认添加服务器
  */
  const _match = addingText.value.match(/^(https?:\/\/\S+(\b|$))/gi)

  if (!_match) {
    ElMessage({
      message: '请输入有效的服务器地址',
      type: 'error',
    })
    return
  }

  if (serverList[addingText.value] === undefined) {
    serverList[addingText.value] = ''
    formObj.server = addingText.value
    formObj.token = ''
    formObj.project = {}
    setTokenStorage()
  } else {
    ElMessage({
      message: '服务器已存在',
      type: 'error',
    })
  }
}


function clearAddingState() {
  /*
  * 清除项目、版本“添加”状态
  */
  addingText.value = ''
  isAdding.value = false
}


async function goAuth() {
  /*
  * 跳转到服务端授权页面
  */
  await ruleFormRef.value.validate((valid) => {
    if (valid) {
      window.location.href = `${formObj.server}/oauth?redirect=${window.location.origin}${window.location.pathname}`
    }
  })
}


async function cancelAuth() {
  /*
  * 清除当前服务器登录状态
  */
  await ElMessageBox.confirm(`确定要取消【${formObj.server}】的授权吗？`, '取消授权', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'error',
    callback: (action) => {
      if (action === 'confirm') {
        formObj.token = ''
        serverList[formObj.server] = ''

        setTokenStorage()
      }
    },
  })
}

function deleteServer() {
  /*
  * 从列表删除服务器地址
  */

  delete serverList[formObj.server]
  formObj.server = ''
  formObj.token = ''
  setTokenStorage()
  ElMessage({
    message: '删除成功',
    type: 'success',
  })
}

async function onStartSync(force_sync) {
  /*
  * 提交表单
  */

  // TODO 表单验证 debug: 确认是否已经同步
  await ruleFormRef.value.validate(async (valid) => {
    if (valid) {
      const loc = `${formObj.server}/${sharePathPrefix}/${formObj.project.code}/${formObj.version.code}/`
      // console.log('loc === localUrl ->', loc === localUrl)
      // console.log('localUrl ->', localUrl)
      // console.log('loc ->', loc)
      if (loc === localUrl) {
        ElMessage({
          message: '当前地址与目标项目、版本相同，禁止同步！',
          type: 'error',
        })
        return
      }

      // 更新状态
      formDialogVisible.value = false
      syncDialogVisible.value = true
      uploadCount = 0
      syncPercentage.value = 0
      stopSyncFlag = false
      // 获取锁
      sync_lock_code = await doSyncGetStart(force_sync)
      console.log('sync_lock_code ->', sync_lock_code)

      // 基础文件路径
      const baseFiles = [
        'start.html',
        'data/document.js',
        'data/styles.css',
      ]

      // 获取原型页面节点
      const pageNodes = document.getElementsByClassName('sitemapPageLink')

      // 总文件数
      totalFileCount = pageNodes.length + 1

      // 先上传基础文件
      await uploadFiles(baseFiles)

      // 再循环全部页面
      for (let node of pageNodes) {
        if (stopSyncFlag) {
          doRollback()
          break
        }
        // 页面包含 files/页面名称/data.js、styles.css，html 3部分
        const nodeName = node.getAttribute('nodeurl').split('.')[0]
        const nodePageUrl = node.getAttribute('nodeurl')

        // 再获取dom（需标识为页面）
        const domData = await readFileData(nodePageUrl, 'document')
        if (!domData) {
          continue
        }

        const pageResource = [
          nodePageUrl,
          `files/${nodeName}/data.js`,
          `files/${nodeName}/styles.css`
        ]

        // 获取Dom引用的全部图片
        const imageResource = await collectImages(domData)

        // 上传页面及引用的全部图片
        await uploadFiles(pageResource.concat(imageResource))

        // 上传完一个页面，重置本地页面地址前缀
        localPagePrefix = ''
        // console.log('set localPagePrefix ->', localPagePrefix)
      }
    }
  })
}


async function readFileData(filepath, resType = 'blob') {
  /*
  * 获取文件数据
  */
  try {
    const url = localUrl + localPagePrefix + filepath
    // console.log('readFileData ->', resType, url)
    const response = await axios.get(url, { responseType: resType })
    if (resType === 'document' && decodeURI(response.request.responseURL) !== url) {
      const realUrl = decodeURI(response.request.responseURL)
      localPagePrefix = realUrl.substring(localUrl.length)
      localPagePrefix = localPagePrefix.substring(0, localPagePrefix.length - filepath.length)
      // console.log('set localPagePrefix ->', localPagePrefix)
    }

    return response.data
  } catch (e) {
    console.log('获取文件失败 ->', filepath, e)
  }
}


async function collectImages(pageDom) {
  /*
  * 收集页面images
  */
  const imgNodes = pageDom.getElementsByTagName('img')
  let uniqueImages = []
  // 遍历，去重src
  for (let node of imgNodes) {
    if (stopSyncFlag) {
      doRollback()
      break
    }
    const imgSrc = node.getAttribute('src')
    if (!uniqueImages.includes(imgSrc)) {
      uniqueImages.push(imgSrc)
    }
  }

  // checkbox、 radio_button另外两个状态的图片
  let xpathResult = getElementsByXpath('//div[contains(@class, "checkbox") or contains(@class, "radio_button")]', pageDom)
  let node = null
  while ((node = xpathResult.iterateNext())) {
    if (!node) {
      break
    }

    const nodeId = node.getAttribute('id')
    const pathList = node.getElementsByTagName('img')[0].getAttribute('src').split('/')
    const srcBase = pathList.slice(0, pathList.length - 1).join('/')
    const srcList = [
      `${srcBase}/${nodeId}.svg`,
      `${srcBase}/${nodeId}_selected.svg`,
      `${srcBase}/${nodeId}_disabled.svg`,
    ]
    // RP 10 才有selected.disabled.svg
    if (docInfo.axureVersion === 10) {
      srcList.push(`${srcBase}/${nodeId}_selected.disabled.svg`)
    }
    for (let src of srcList) {
      if (!uniqueImages.includes(src)) {
        // console.log('add src ->', src)
        uniqueImages.push(src)
      }
    }
  }

  return uniqueImages
}


function getElementsByXpath(xpath, dom = document) {
  /*
  * 封装xpath
  */
  return dom.evaluate(xpath, dom)
}


async function uploadFiles(files) {
  /*
  * 生成formdata，执行上传
  */
  const _formData = new FormData()
  let count = 0
  for (let file of files) {
    let data = await readFileData(file)
    if (!data) {
      continue
    }
    _formData.append('files', data, file)
    count += 1
  }
  if (count > 0) {
    await doUpload(_formData)
  }
}


async function doUpload(_formData) {
  /*
  * 执行上传
  */
  // 项目ID
  _formData.append('project_code', formObj.project['code'])
  // 版本code
  _formData.append('version_code', formObj.version['code'])
  // axure 版本
  _formData.append('axure_version', docInfo.axureVersion)
  // 锁ID
  _formData.append('lock_code', sync_lock_code)

  try {
    await axios.post(`${formObj.server}/api/sync/upload`, _formData)
    // 更新进度条
    updateProgress()
  } catch (e) {
    await onSyncError(e)
  }
}

async function doSyncGetStart(force_sync) {
  /*
  * 开始上传，获取锁id
  */
  try {
    const res = await axios.post(`${formObj.server}/api/sync/get_start`, {
      'project_code': formObj.project['code'],
      'version_code': formObj.version['code'],
      'axure_version': docInfo.axureVersion,
      'force_sync': !!force_sync,
    })

    return res.data.data.lock_code
  } catch (e) {
    await onSyncError(e)
  }
}

async function doSyncSucceed() {
  /*
  * 通知服务端上传完成
  */

  try {
    await axios.post(`${formObj.server}/api/sync/success`, {
      'project_code': formObj.project['code'],
      'version_code': formObj.version['code'],
      'lock_code': sync_lock_code,
      'axure_version': docInfo.axureVersion,
    })
  } catch (e) {
    await onSyncError(e)
  }
}

function doRollback() {
  /*
  * 回滚同步，释放锁
  */
  axios.post(`${formObj.server}/api/sync/rollback`, {
    'project_code': formObj.project['code'],
    'version_code': formObj.version['code'],
    'lock_code': sync_lock_code,
  }).then(response => {
    console.info('doRollback success! ->', response.data)
  }).catch(e => {
    console.info('doRollback failed! ->', e)
  })
}

async function onSyncError(e) {
  /*
  * 同步错误回调
  */
  stopSyncFlag = true

  console.log(e)

  await ElMessageBox.confirm(`${e.message}：${JSON.stringify(e.response.data.detail)}`, '错误：已停止同步！', {
    confirmButtonText: e.response.status === 423 ? '强制同步' : '重试',
    cancelButtonText: '取消',
    type: 'error',
    callback: (action) => {
      doRollback()
      if (action === 'confirm') {
        onStartSync(e.response.status === 423)
      } else {
        onSyncCanceled()
      }
    },
  })

}


function onSyncCanceled() {
  /*
  * 取消正在进行中的同步
  */
  syncPercentage.value = 0
  syncDialogVisible.value = false
  formDialogVisible.value = true
  stopSyncFlag = true
}


function onSyncSuccess() {
  /*
  * 项目同步完成
  */
  // 更新项目远程地址
  remoteProjectLink.value = `${formObj.server}/share/${formObj.project['code']}/${formObj.version['code']}/start.html`

  doSyncSucceed()

  // 显示浏览器 Notification
  const title = '原型同步成功'
  const options = {
    body: `【${formObj.project.name}】已同步成功，点击查看>`, // 字符串，通知的主体内容
  }

  // 检查用户曾经是否同意接受通知
  if (Notification.permission === 'granted') {
    showNotification(title, options)
  } else if (Notification.permission === 'default') {
    // 用户还未选择，可以询问用户是否同意发送通知
    Notification.requestPermission().then(permission => {
      if (permission === 'granted') {
        showNotification(title, options)
      } else if (permission === 'default') {
        console.warn('用户关闭授权 未刷新页面之前 可以再次请求授权')
      } else {
        // denied
        console.log('用户拒绝授权 不能显示通知')
      }
    })
  } else {
    // denied 用户拒绝
    console.log('用户曾经拒绝显示通知')
  }
}

function showNotification(title, options) {
  /*
  * 显示浏览器 Notification
  */
  const notification = new Notification(title, options) // 显示通知
  notification.onclick = () => {
    window.open(remoteProjectLink.value, '_blank')
  }
}

function updateProgress() {
  /*
  * 更新同步进度条
  */
  uploadCount++
  if (uploadCount < totalFileCount) {
    syncPercentage.value = Math.round(uploadCount / totalFileCount * 100 * 100) / 100
  } else {
    onSyncSuccess()
    syncPercentage.value = 100
  }
}

function onIconClicked() {
  /*
  * 点击Icon 图标，显示同步弹窗
  */
  if (docInfo.isAxShareOpen) {
    serviceDialogVisible.value = true
  } else {
    formDialogVisible.value = true
  }
}

function injectIcon() {
  /*
  * 向页面插入Icon 按钮，点击后显示同步窗口
  */
  let ul = document.getElementById('inspectControlFrameHeader')
  if (ul !== null) {
    let li = document.createElement('li')
    li.id = 'pmtoolkit-icon-li'
    li.style.cssText = 'font-size: 22px;'
    li.innerHTML = `<a id="pmtoolkit-icon" title="同步原型 - pmtoolkit.org"><span>
    <svg viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg" width="16" height="16">
        <path d="M108.544 108.544h808.96v808.96H108.544z" fill="#FFEA00"></path>
        <path d="M516.096 438.272c0-81.92-59.392-108.544-137.216-108.544h-122.88v376.832h59.392V552.96h61.44l86.016 151.552h67.584l-92.16-159.744c47.104-14.336 77.824-49.152 77.824-106.496z m-143.36 67.584h-57.344v-129.024h57.344c55.296 0 83.968 16.384 83.968 61.44s-28.672 67.584-83.968 67.584zM942.08 0H81.92C36.864 0 0 36.864 0 81.92v860.16c0 45.056 36.864 81.92 81.92 81.92h860.16c45.056 0 81.92-36.864 81.92-81.92V81.92c0-45.056-36.864-81.92-81.92-81.92z m20.48 921.6c0 22.528-18.432 40.96-40.96 40.96H102.4c-22.528 0-40.96-18.432-40.96-40.96V102.4c0-22.528 18.432-40.96 40.96-40.96h819.2c22.528 0 40.96 18.432 40.96 40.96v819.2zM706.56 329.728h-114.688v376.832h59.392v-143.36h57.344c81.92 0 141.312-38.912 141.312-120.832 0-83.968-59.392-112.64-143.36-112.64z m-4.096 186.368h-51.2v-139.264h49.152c59.392 0 92.16 16.384 92.16 65.536-2.048 49.152-30.72 73.728-90.112 73.728z" fill=""></path>
    </svg>
</span></a>`

    ul.appendChild(li)

    let icon = document.getElementById('pmtoolkit-icon')
    icon.addEventListener('click', onIconClicked)
  } else if (isDev) {
    const msg = '同步图标注入失败，未找到元素：inspectControlFrameHeader'
    console.info(msg)
    ElMessage.error(msg)
  }
}
</script>

<template>
  <div class="axshare-root">
    <el-dialog title="AxShareOpen 原型同步" width="600" v-model="formDialogVisible">
        <el-form
          ref="ruleFormRef"
          :model="formObj"
          :rules="formRules"
          label-width="auto"
          class="demo-ruleForm"
          status-icon
        >
          <el-form-item label="服务器地址" label-width="140px" prop="server">
            <el-select
              v-model="formObj.server"
              filterable
              allow-create
              default-first-option
              :reserve-keyword="true"
              :validate-event="false"
              placeholder="请选择或输入，例如：https://exmple.com:8080"
              @change="onServerChanged"
            >
              <el-option
                v-for="(value, key, index) in serverList"
                :key="key"
                :label="key"
                :value="key"
              >
                <span style="float: left">{{ key }}</span>
                <span v-if="!serverList[key]"
                      style="float: right; color: var(--el-text-color-secondary); font-size: 13px;">未授权</span>
                <el-link v-else style="float: right; font-size: 13px;" @click="cancelAuth">取消授权</el-link>
              </el-option>
              <template #footer>
                <el-button v-if="!isAdding" text bg size="small" @click="isAdding = true">新增服务器</el-button>
                <template v-else>
                  <el-input
                    v-model="addingText"
                    class="option-input"
                    placeholder="请输入项目名称"
                    size="small"
                    style="margin-bottom: 5px;"
                  />
                  <el-button type="primary" size="small" @click="onAddServerConfirm">确认</el-button>
                  <el-button size="small" @click="clearAddingState">取消</el-button>
                </template>
              </template>
            </el-select>
          </el-form-item>
          <el-form-item v-if="formObj.server && !formObj.token" label-width="140px">
            <el-button type="primary" @click="goAuth">去授权</el-button>
            <el-link style="margin-left:5px" @click="deleteServer">删除服务器</el-link>
          </el-form-item>
          <template v-if="formObj.token" >
            <el-form-item label="项目" label-width="140px" prop="project">
              <el-select
                v-model="formObj.project"
                placeholder="请选择或新增项目"
                filterable
                remote
                clearable
                default-first-option
                remote-show-suffix
                :remote-method="getRemoteProjects"
                :loading="loadingProject"
                value-key="code"
              >
                <el-option
                  v-for="project in projectList"
                  :key="project.id"
                  :label="project.name"
                  :value="project"
                  :disabled="project.disabled === true"
                >
                  <span style="float: left">{{ project.name }}</span>
                </el-option>
                <template #footer>
                  <el-button v-if="!isAdding" text bg size="small" @click="isAdding = true;addingText=docInfo.docTitle">
                    新增项目
                  </el-button>
                  <template v-else>
                    <el-input
                      v-model="addingText"
                      class="option-input"
                      placeholder="请输入项目名称"
                      size="small"
                      style="margin-bottom: 5px;"
                    />
                    <el-button type="primary" size="small" @click="onAddProjectConfirm">确认</el-button>
                    <el-button size="small" @click="clearAddingState">取消</el-button>
                  </template>
                </template>
              </el-select>
            </el-form-item>
            <el-form-item label="版本" label-width="140px" prop="version">
              <el-select
                v-model="formObj.version"
                placeholder="请选择或新增版本"
                filterable
                remote
                clearable
                default-first-option
                remote-show-suffix
                :remote-method="getRemoteVersions"
                :loading="loadingVersion"
                value-key="id"
              >
                <el-option
                  v-for="version in versionList"
                  :key="version.id"
                  :label="version.name"
                  :value="version"
                  :disabled="version.disabled === true || (version.axure_version && version.axure_version !== docInfo.axureVersion)"
                >
                  <span style="float: left">{{ version.name }}</span>
                  <span v-if="version.axure_version && version.axure_version !== docInfo.axureVersion"
                        style="float: right; color: var(--el-text-color-secondary); font-size: 13px;">
              RP {{ version.axure_version }}
              </span>
                </el-option>
                <template #footer>
                  <el-button v-if="!isAdding" text bg size="small"
                             @click="isAdding = true;addingText=docInfo.docTitle">新增版本
                  </el-button>
                  <template v-else>
                    <el-input
                      v-model="addingText"
                      class="option-input"
                      placeholder="请输入版本名称"
                      size="small"
                      style="margin-bottom: 5px;"
                    />
                    <el-button type="primary" size="small" @click="onAddVersionConfirm">确认</el-button>
                    <el-button size="small" @click="clearAddingState">取消</el-button>
                  </template>
                </template>
              </el-select>
            </el-form-item>
          </template>
        </el-form>
        <template #footer v-if="formObj.token">
          <div class="dialog-footer">
            <el-link style="margin-right: 10px;float: left;" @click="cancelAuth">取消授权</el-link>
            <el-button @click="formDialogVisible = false">取消</el-button>
            <el-button type="primary" @click="onStartSync(false)"
                       :disabled="formObj.version === undefined || formObj.version.id === undefined">同步
            </el-button>

          </div>
        </template>
    </el-dialog>
    <el-dialog
      v-model="syncDialogVisible"
      title="同步"
      width="600"
    >
      <el-progress
        :text-inside="true"
        :stroke-width="26"
        :percentage="syncPercentage"
        striped
        style="margin: 50px 10px 10px 10px;"
      />
      <template v-if="syncPercentage === 100">
        <el-text class="success-tips" v-if="formObj.project && formObj.project.shared">同步成功，地址：
          <a :href="remoteProjectLink">{{ remoteProjectLink }}</a>
          <a class="copy-icon" @click="clipboard.copy(remoteProjectLink);ElMessage.success('已复制到剪贴板！')">
            <el-icon>
              <CopyDocument />
            </el-icon>
          </a>
        </el-text>
        <el-text class="success-tips" v-else>本项目未开启分享，仅本人与协作则可访问
          <a :href="`${remoteProjectLink}?action=share`" target="_blank">开启分享</a>
        </el-text>
      </template>
      <template #footer>
        <div class="dialog-footer">
          <el-button v-if="syncPercentage < 100" type="danger" @click="onSyncCanceled">取消</el-button>
          <el-button v-else type="primary" @click="syncDialogVisible = false">完成</el-button>
        </div>
      </template>
    </el-dialog>
    <el-dialog title="AxShareOpen" width="600" v-model="serviceDialogVisible">
      <el-text>当前原型已分享到AxShareOpen，确定要继续分享吗？</el-text>
      <div class="dialog-footer" style="margin-top: 30px;">
        <el-button @click="serviceDialogVisible = false">取消</el-button>
        <el-button @click="serviceDialogVisible = false; formDialogVisible = true" type="primary">继续</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<style scoped>
.axshare-root {
  position: fixed;
  top: 50px;
  width: 50%;
  left: 0;
  right: 0;
  margin: auto;
}

.success-tips {
  margin-left: 125px;
}

.copy-icon {
  margin-left: 3px;
  color: darkgray;
}
</style>
