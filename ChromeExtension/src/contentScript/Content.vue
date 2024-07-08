<script setup lang="js">
import { onMounted, ref, reactive, onBeforeMount } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'
import { CopyDocument } from '@element-plus/icons-vue'
import clipboard from 'clipboard'

// 当前文档Axure 版本
let docInfo = {
  axureVersion: -1,
  docTitle: '',
}
// 本地start 文件所在路径
let localhost = '/'

// PMT服务器 登录状态
const pmtAuthed = ref(false)
// pmt server
const pmtServer = 'http://127.0.0.1:8000'  // 'https://axshare.pmtoolkit.org'
// 自建服务器 登录状态
const customAuthed = ref(false)
// 当前服务器地址
let currentServer = pmtServer
// 当前服务器 token
const currentToken = ref('')
// 已登录的服务器列表
const authedServers = ref([])
// 服务器 token 字典
const serverTokens = ref({ 'defaultServer': '' })
// 状态标识：表单弹窗显示
const formDialogVisible = ref(false)
// 表单标签宽度
const formLabelWidth = '140px'
// 表单校验ref
const ruleFormRef = ref()
// 状态标识：项目下拉列表加载中
const loadingProject = ref(false)
// 项目下拉列表可选项 { id: 'xyz1', name: '项目1', version: 9, shared: 1}
const projectOptions = ref([])
// 表单字段
const ruleForm = reactive({
  serverType: ref(0),
  serverUrl: ref(''),
  project: ref({}),
})
// 状态标识：添加项目
const isAddingProject = ref(false)
// 添加的项目名称
const addingProjectName = ref('')

// 状态标识：同步中弹窗显示
const syncDialogVisible = ref(false)
// 同步进度
const syncPercentage = ref(0)
// 文档当前分支
let currentBranch = ''
// 停止同步标识
let stopSyncFlag = false
// 总文件数
let totalFileCount = 0
// 当前已上传文件数
let uploadCount = 0
// 项目链接
const remoteProjectLink = ref('')

// 表单校验规则
const formRules = {
  serverType: [
    { required: true, message: '请选择服务器类型', trigger: 'change' },
  ],
  serverUrl: [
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
      trigger: 'submit',
    },
  ],
}


onBeforeMount(async () => {
  // 授权登录后回调原型地址，从url中获取授权的token
  let reload_url = document.location.href
  const matchToken = document.location.hash.match(/[#&]pmt_token=([^#&]{10,255})/)
  if (matchToken) {
    const hash_token = matchToken[1]
    reload_url = reload_url.replace(matchToken[0], '')

    const matchServer = document.location.hash.match(/[#&]pmt_server=([^#&]{10,255})/)
    if (matchServer) {

      reload_url = reload_url.replace(matchServer[0], '')
    }
    let hash_server = 'defaultServer'
    if (matchServer[1] !== pmtServer) {
      hash_server = url2key(matchServer[1])
    }
    serverTokens.value[hash_server] = hash_token
    await setTokenStorage(hash_server, hash_token)

    ElMessage({
      message: '授权成功',
      type: 'success',
    })
    // 从地址栏删除认证信息
    reload_url = reload_url.replace('&id', '#id')
    document.location.href = reload_url
  }

  getTokensStorage()
})

onMounted(() => {
  if (window.location.origin === 'file://') {
    const _arr = window.location.href.split('/')
    localhost = _arr.slice(0, _arr.length - 1).join('/') + '/'
  } else {
    localhost = window.location.origin + '/'
  }

  // 监听消息，获取当前文档Axure 版本
  window.addEventListener('message', (evt) => {
    if (evt.data.type && evt.data.type === 'setDocInfo') {
      docInfo = evt.data.message
    }
  }, false)

  // 发送消息
  chrome.runtime.sendMessage({ type: 'getDocInfo' })

  injectIcon()
})


function getTokensStorage() {
  /*
  * 从storage 获取全部服务器token
  */
  chrome.storage.sync.get(['tokens'], (result) => {
    // console.log('storage tokens ->', result.tokens)
    if (result.tokens) {
      // 初始化 serverTokens
      serverTokens.value = result.tokens
      if (serverTokens.value['defaultServer']) {
        currentToken.value = serverTokens.value['defaultServer']
        pmtAuthed.value = true
      } else {
        serverTokens.value['defaultServer'] = ''
      }

      // 初始化 authedServers
      if (serverTokens.value) {
        let arr = []
        for (let k in serverTokens.value) {
          if (k !== 'defaultServer' && serverTokens.value[k]) {
            arr.push(key2url(k))
          }
        }
        authedServers.value = arr
      }
    }
  })
}

async function setTokenStorage(server = null, token = null) {
  /*
  * 将服务器token 保存到storage
  */
  if (server && token) {
    const result = await chrome.storage.sync.get(['tokens'])
    let tokens = result['tokens'] ? result['tokens'] : {}
    tokens[server] = token
    serverTokens.value[server] = token
    await chrome.storage.sync.set({ tokens: tokens })
  } else {
    await chrome.storage.sync.set({ tokens: serverTokens.value })
  }
}

function onServerTypeChanged() {
  /*
  * 服务器类型更改
  */
  if (ruleForm.serverType === 0) {
    currentServer = pmtServer
    if (serverTokens.value['defaultServer']) {
      currentToken.value = serverTokens.value['defaultServer']
      pmtAuthed.value = true
    } else {
      currentToken.value = ''
      pmtAuthed.value = false
    }
  } else {
    currentServer = ruleForm.serverUrl

    const _key = url2key(ruleForm.serverUrl)
    if (ruleForm.serverUrl && serverTokens.value[_key]) {
      currentToken.value = serverTokens.value[_key]
      customAuthed.value = true
    } else {
      currentToken.value = ''
      customAuthed.value = false
    }
  }
}

function onServerUrlChanged() {
  /*
  * [服务器地址]字段失去焦点：更新登录状态
  */
  ruleFormRef.value.validate((valid, fields) => {
    if (valid || !fields.serverUrl) {
      currentServer = ruleForm.serverUrl

      let _key = url2key(ruleForm.serverUrl)
      if (serverTokens.value[_key]) {
        customAuthed.value = true
        currentToken.value = serverTokens.value[_key]
      } else {
        customAuthed.value = false
        currentToken.value = ''
      }
    } else {
      customAuthed.value = false
      currentToken.value = ''
    }
  })
}

function getRemoteProjects(query) {
  /*
  * 请求项目列表
  */

  loadingProject.value = true
  axios.get(
    currentServer + '/api/project/list?query=' + query,
  ).then(res => {
    projectOptions.value = res.data
    loadingProject.value = false
  }).catch(e => {
    console.log(e)
    ElMessage({
      message: '获取项目列表失败 ->' + e,
      type: 'error',
    })
    loadingProject.value = false
  })
}

function onAddProjectConfirm() {
  /*
  * 确认添加项目，调接口创建、返回项目
  */
  if (!addingProjectName.value) {
    ElMessage({
      message: '项目名称不能为空',
      type: 'error',
    })
    return
  }

  const formData = new FormData()
  formData.append('name', addingProjectName.value)

  axios.post(currentServer + '/api/project/create', formData).then(res => {
    projectOptions.value.push(res.data)
    ruleForm.project = res.data
    clearAddingState()
  }).catch(e => {
    console.log(e)
    ElMessage({
      message: '创建项目失败 ->' + e,
      type: 'error',
    })
  })
}

function clearAddingState() {
  /*
  * 取消添加项目
  */
  addingProjectName.value = ''
  isAddingProject.value = false
}

async function goAuth() {
  /*
  * 服务端授权
  */
  await ruleFormRef.value.validate((valid) => {
    if (valid) {
      window.location.href = currentServer + '/api/user/oauth.html?redirect=' + encodeURIComponent(window.location.href)
    }
  })
}

function cancelAuth() {
  /*
  * 清除当前服务器登录状态
  */
  if (ruleForm.serverType === 0) {
    serverTokens.value['defaultServer'] = ''
    currentToken.value = ''
    pmtAuthed.value = false
  } else if (ruleForm.serverUrl) {
    serverTokens.value[url2key(ruleForm.serverUrl)] = ''
    currentToken.value = ''
    customAuthed.value = false
    // 从已授权的服务器列表中删除
    authedServers.value.filter(item => item !== ruleForm.serverUrl)
  }

  setTokenStorage()
}

function url2key(url) {
  /*
  * 将URL 转换成合法的json key
  * 使用encodeURIComponent来编码URL，这样大部分特殊字符都会被替换为%xx的形式
  * 然后把% 替换为_
  */

  return encodeURIComponent(url).replace(/%/g, '__')
}

function key2url(key) {
  /*
  * 将url2key生成的 key 还原为url
  */
  return decodeURIComponent(key.replace(/__/g, '%'))
}


async function onStartSync() {
  /*
  * 提交表单
  */

  // 表单验证 debug: 确认是否已经同步
  await ruleFormRef.value.validate(async (valid) => {
    if (valid) {
      // 更新状态
      formDialogVisible.value = false
      syncDialogVisible.value = true
      uploadCount = 0
      syncPercentage.value = 0
      stopSyncFlag = false
      // 以当前时间戳（毫秒）作为版本分支
      currentBranch = new Date().getTime()

      // 基础文件路径
      const baseFiles = [
        'start.html',
        'data/document.js',
        'data/styles.css',
      ]

      // 获取原型页面节点
      const pageNodes = document.getElementsByClassName('sitemapPageLink')

      // 总文件数
      totalFileCount = baseFiles.length + pageNodes.length * 4 // html、js、css、images-zip

      // 先上传基础文件
      for (let file of baseFiles) {
        if (stopSyncFlag) {
          break
        }
        await uploadFile(file)
      }

      // 再循环全部页面
      for (let node of pageNodes) {
        if (stopSyncFlag) {
          break
        }
        // 页面包含 files/页面名称/data.js、styles.css，html 3部分
        const nodeName = node.getAttribute('nodeurl').split('.')[0]
        const nodeFiles = [
          [node.getAttribute('nodeurl'), true],  // 标识为页面，需要读取images
          ['files/' + nodeName + '/data.js'],
          ['files/' + nodeName + '/styles.css'],
        ]
        // 循环上传当前页面的3 个部分
        for (let node of nodeFiles) {
          if (stopSyncFlag) {
            break
          }
          await uploadFile(node[0], node[1])
        }
      }
    }
  })
}


async function uploadFile(filepath, isPage = false) {
  /*
  * 上传文件：调用方法获取文件内容，调用上传方法执行上传
  */

  // 获取文件Dom
  const data = await readUrlData(filepath)

  // 上传页面、基础文件
  const formData = new FormData()
  formData.append('files', data, filepath)
  await doUpload(formData)

  if (isPage) {
    // 页面：再获取文件Dom
    const domData = await readUrlData(filepath, 'document')

    // 获取Dom引用的全部图片
    const imagesFormData = await collectImages(domData)
    if (imagesFormData) {
      // 上传全部图片的formdata
      imagesFormData.append('is_images', true)
      await doUpload(imagesFormData)
    }
  }
}

async function collectImages(pageDom) {
  /*
  * 收集页面images
  */
  const formData = new FormData()
  const imgNodes = pageDom.getElementsByTagName('img')
  let uniqueImages = []
  // 遍历，去重src
  for (let node of imgNodes) {
    if (stopSyncFlag) {
      break
    }
    const imgSrc = node.getAttribute('src')
    if (!uniqueImages.includes(imgSrc)) {
      uniqueImages.push(imgSrc)
    }
  }

  if (uniqueImages.length === 0) {
    // 没有引用文件，直接更新进度条
    updateProgress()
    return null
  }

  for (let imgSrc of uniqueImages) {
    if (stopSyncFlag) {
      break
    }
    const imgData = await readUrlData(imgSrc)
    formData.append('files', imgData, imgSrc)
  }

  return formData
}

async function readUrlData(filepath, resType = 'blob') {
  /*
  * 获取文件数据
  */
  try {
    const response = await axios.get(localhost + filepath, { responseType: resType })
    return response.data
  } catch (e) {
    await onSyncError(e)
  }
}

async function doUpload(formData) {
  /*
  * 执行上传
  */
  // 项目ID
  formData.append('project_id', ruleForm.project.id)
  // axure 版本
  formData.append('axure_version', docInfo.axureVersion)
  // 文档分支
  formData.append('branch', currentBranch)

  try {
    await axios.post(currentServer + '/api/file/upload', formData)
    // 更新进度条
    updateProgress()
  } catch (e) {
    await onSyncError(e)
  }
}

function doRollbackBranch() {
  /*
  * 回滚文档版本
  */
  console.log('doRollbackBranch')

  const formData = new FormData()
  formData.append('project_id', ruleForm.project.id)
  formData.append('branch', currentBranch)

  axios.post(currentServer + '/api/project/branch/rollback', formData).then(response => {
    console.info('doRollbackBranch success! ->', response)
  }).catch(e => {
    console.info('doRollbackBranch failed! ->', e)
  })
}

async function onSyncError(e) {
  stopSyncFlag = true

  await ElMessageBox.confirm(`${e}，已停止同步`, '错误', {
    confirmButtonText: '重试',
    cancelButtonText: '取消',
    type: 'error',
    callback: (action) => {
      doRollbackBranch()
      if (action === 'confirm') {
        onStartSync()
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
  remoteProjectLink.value = currentServer + '/upload/' + ruleForm.project.id + 'start.html'

  // 显示浏览器 Notification
  const title = '原型同步成功'
  const options = {
    body: '【' + ruleForm.project.name + '】已同步成功，点击查看>', // 字符串，通知的主体内容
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
  * 更新进度条
  */
  uploadCount++
  if (uploadCount < totalFileCount) {
    syncPercentage.value = Math.round(uploadCount / totalFileCount * 100 * 100) / 100
  } else {
    onSyncSuccess()
    syncPercentage.value = 100
  }
}

function copyText(text) {
  /*
  * 复制文本或Element 到剪切板
  */
  clipboard.copy(text)
  ElMessage.success('已复制到剪贴板！')
}

function onIconClicked() {
  /*
  * 点击Icon 图标，显示同步弹窗
  */
  formDialogVisible.value = true
}

function injectIcon() {
  /*
  * 向页面插入Icon 按钮，点击后显示同步窗口
  */
  let ul = document.getElementById('inspectControlFrameHeader')
  if (ul === null) {
    console.info('inspectControlFrameHeader is null')
    return
  }

  let li = document.createElement('li')
  li.id = 'pmtoolkit-icon-li'
  li.style.cssText = 'font-size: 20px;'
  li.innerHTML = `<a id="pmtoolkit-icon" title="同步原型 - pmtoolkit.org"><span>
    <svg viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg" width="16" height="16">
        <path d="M108.544 108.544h808.96v808.96H108.544z" fill="#FFEA00"></path>
        <path d="M516.096 438.272c0-81.92-59.392-108.544-137.216-108.544h-122.88v376.832h59.392V552.96h61.44l86.016 151.552h67.584l-92.16-159.744c47.104-14.336 77.824-49.152 77.824-106.496z m-143.36 67.584h-57.344v-129.024h57.344c55.296 0 83.968 16.384 83.968 61.44s-28.672 67.584-83.968 67.584zM942.08 0H81.92C36.864 0 0 36.864 0 81.92v860.16c0 45.056 36.864 81.92 81.92 81.92h860.16c45.056 0 81.92-36.864 81.92-81.92V81.92c0-45.056-36.864-81.92-81.92-81.92z m20.48 921.6c0 22.528-18.432 40.96-40.96 40.96H102.4c-22.528 0-40.96-18.432-40.96-40.96V102.4c0-22.528 18.432-40.96 40.96-40.96h819.2c22.528 0 40.96 18.432 40.96 40.96v819.2zM706.56 329.728h-114.688v376.832h59.392v-143.36h57.344c81.92 0 141.312-38.912 141.312-120.832 0-83.968-59.392-112.64-143.36-112.64z m-4.096 186.368h-51.2v-139.264h49.152c59.392 0 92.16 16.384 92.16 65.536-2.048 49.152-30.72 73.728-90.112 73.728z" fill=""></path>
    </svg>
</span></a>`

  ul.appendChild(li)

  let icon = document.getElementById('pmtoolkit-icon')
  icon.addEventListener('click', onIconClicked)
}
</script>

<template>
  <div class="axshare-root">
    <el-dialog title="原型同步 - pmtoolkit.org" width="600" v-model="formDialogVisible">
      <el-form
        ref="ruleFormRef"
        :model="ruleForm"
        :rules="formRules"
        label-width="auto"
        class="demo-ruleForm"
        status-icon
      >
        <el-form-item label="同步到" :label-width="formLabelWidth" prop="serverType">
          <el-radio-group v-model="ruleForm.serverType" class="ml-4" @change="onServerTypeChanged">
            <el-radio :value="0" aria-selected="true" size="large">PMToolkit.org
              <el-popconfirm
                confirm-button-text="确认"
                cancel-button-text="取消"
                title="取消授权？"
                @confirm="cancelAuth"
              >
                <template #reference>
                  <el-tag v-show="pmtAuthed" type="success" effect="light" round>已授权</el-tag>
                </template>
              </el-popconfirm>
            </el-radio>
            <el-radio :value="1" size="large">自建服务器
              <el-popconfirm
                confirm-button-text="确认"
                cancel-button-text="取消"
                title="取消授权？"
                @confirm="cancelAuth"
              >
                <template #reference>
                  <el-tag v-show="customAuthed" type="success" effect="light" round>已授权</el-tag>
                </template>
              </el-popconfirm>
            </el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="服务器地址" v-if="ruleForm.serverType===1" :label-width="formLabelWidth" prop="serverUrl">
          <el-select
            v-model="ruleForm.serverUrl"
            filterable
            allow-create
            clearable
            default-first-option
            :reserve-keyword="true"
            :validate-event="false"
            placeholder="请选择或输入，例如：https://exmple.com:8080"
            @change="onServerUrlChanged"
          >
            <el-option
              v-for="(item, index) in authedServers"
              :key="index"
              :label="item"
              :value="item"
            />
          </el-select>
        </el-form-item>
        <el-form-item v-if="!currentToken" :label-width="formLabelWidth">
          <el-button type="primary" @click="goAuth">去授权</el-button>
        </el-form-item>
        <el-form-item v-else label="项目" :label-width="formLabelWidth" prop="project">
          <el-select
            v-model="ruleForm.project"
            placeholder="请选择或新增项目"
            filterable
            remote
            clearable
            remote-show-suffix
            :remote-method="getRemoteProjects"
            :loading="loadingProject"
            value-key="id"
          >
            <el-option
              v-for="project in projectOptions"
              :key="project.id"
              :label="project.name"
              :value="project"
              :disabled="project.version && project.version !== docInfo.axureVersion"
            >
              <span style="float: left">{{ project.name }}</span>
              <span v-if="project.version && project.version !== docInfo.axureVersion"
                    style="float: right; color: var(--el-text-color-secondary); font-size: 13px;">
              RP {{ project.version }}
              </span>
            </el-option>
            <template #footer>
              <el-button v-if="!isAddingProject" text bg size="small"
                         @click="isAddingProject = true;addingProjectName=docInfo.docTitle">新增项目
              </el-button>
              <template v-else>
                <el-input
                  v-model="addingProjectName"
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

      </el-form>
      <template #footer
                v-if="(ruleForm.serverType === 0 && pmtAuthed) || (ruleForm.serverType !== 0 && customAuthed)">
        <div class="dialog-footer">
          <el-button @click="formDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="onStartSync">同步</el-button>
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
        <el-text class="success-tips" v-if="ruleForm.project && ruleForm.project.shared">同步成功，地址：
          <a :href="remoteProjectLink">{{ remoteProjectLink }}</a>
          <a class="copy-icon" @click="copyText(remoteProjectLink)">
            <el-icon>
              <CopyDocument />
            </el-icon>
          </a>
        </el-text>
        <el-text class="success-tips" v-else>本项目未开启分享，仅本人与协作则可访问
          <a :href="remoteProjectLink +'?action=share'">开启分享</a>
        </el-text>
      </template>
      <template #footer>
        <div class="dialog-footer">
          <el-button v-if="syncPercentage < 100" type="danger" @click="onSyncCanceled">取消</el-button>
          <el-button v-else type="primary" @click="syncDialogVisible = false">完成</el-button>
        </div>
      </template>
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
