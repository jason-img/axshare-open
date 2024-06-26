<script setup>
import { onMounted, ref, reactive, watch } from 'vue'
import { ElMessage } from 'element-plus'

// 当前服务器 token
const currentToken = ref('')
// 服务器 token 字典
const serverTokens = ref({ 'axshare.pmtoolkit.org': '' })

// 状态标识：表单弹窗显示
const formDialogVisible = ref(false)
// 表单标签宽度
const formLabelWidth = '140px'
// 表单校验ref
const ruleFormRef = ref()
// 状态标识：项目下拉列表加载中
const loadingProject = ref(false)
// 项目下拉列表可选项
const projectOptions = ref([])
// 表单字段
const ruleForm = reactive({
  serverType: ref(0),
  serverAddress: '',
  currentProjectId: '',
})
// 状态标识：添加项目
const isAddingProject = ref(false)
// 添加的项目名称
const addingProjectName = ref('')

// 状态标识：同步中弹窗显示
const syncDialogVisible = ref(false)
// 同步进度
const syncPercentage = ref(0)
// fake 定时器ID
const intervalId = ref(0)

// 表单校验规则
const formRules = {
  serverType: [
    { required: true, message: '请选择服务器类型', trigger: 'change' },
  ],
  serverAddress: [
    {
      required: true,
      message: '请输入服务器地址',
      trigger: 'blur',
    },
  ],
  // affirm: [
  //   {
  //     required: true,
  //     // 自定义校验
  //     validator: (_1, _2, cb) => {
  //       const { checked1 } = ruleForm
  //       cb(checked1 ? '' : '请先阅读通知')
  //     },
  //     trigger: 'blur',
  //   },
  // ],
  currentProjectId: [
    {
      required: true,
      message: '请选择要同步的原型项目',
      trigger: 'submit',
    },
  ],
}

onMounted(() => {
  getTokenStorage()
  injectIcon()
})

watch(syncPercentage, (newValue) => {
  // fake
  if (newValue >= 100) {
    console.log('停止定时器')
    window.clearInterval(intervalId.value)
  }
})

function getTokenStorage() {
  /*
  * 从storage 获取服务器token
  */
  chrome.storage.sync.get(['tokens'], (result) => {
    if (result.tokens) {
      serverTokens.value = result.tokens
      currentToken.value = serverTokens['axshare.pmtoolkit.org']
    }
  })
}

function setTokenStorage() {
  /*
  * 将服务器token 保存到storage
  */
  chrome.storage.sync.set({ tokens: serverTokens })
}

function injectIcon() {
  /*
  * 向页面插入Icon 按钮，点击后显示同步窗口
  */
  let ul = document.getElementById('inspectControlFrameHeader')
  if (ul === null) {
    console.error('inspectControlFrameHeader is null')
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

function onServerTypeChanged() {
  /*
  * TODO 服务器类型更改
  */
  console.log('onServerTypeChanged')
  if (ruleForm.serverType === 0) {
    currentToken.value = serverTokens['axshare.pmtoolkit.org']
  } else if (ruleForm.serverAddress in serverTokens) {
    currentToken.value = serverTokens[ruleForm.serverAddress]
  } else {
    currentToken.value = ''
  }
}

function goAuth() {
  /*
  * TODO goAuth
  */
  ElMessage.success('Fake Auth!')

  setTimeout(() => {
    currentToken.value = 'fakeToken'

    // 添加到字典
    if (!ruleForm.serverAddress in serverTokens) {
      serverTokens[ruleForm.serverAddress] = currentToken.value
    }

    setTokenStorage()
  }, 200)
}

async function onSubmitForm() {
  /*
  * TODO 提交表单
  */
  console.log('onSubmitForm')
  await ruleFormRef.value.validate((valid, fields) => {
    if (valid) {
      console.log('表单校验通过，Fake Submit!')
      formDialogVisible.value = false
      syncDialogVisible.value = true

      // fake
      intervalId.value = setInterval(() => {
        syncPercentage.value += 5
      }, 100)
    } else {
      console.log('表单校验失败 ->', fields)
    }
  })
}

function onSyncCanceled() {
  /*
  * 取消正在进行中的同步
  */
  syncPercentage.value = 0
  syncDialogVisible.value = false
  formDialogVisible.value = true

  // fake
  window.clearInterval(intervalId.value)
}

function getRemoteProjects(query) {
  /*
  * TODO 请求项目列表
  */
  console.log('getRemoteProjects, query ->', query)
  const fakeList = [
    { id: 1, name: '项目1' },
    { id: 2, name: '项目2' },
    { id: 3, name: '项目3' },
  ]
  if (query) {
    console.log('fake send request...')
    loadingProject.value = true
    setTimeout(() => {
      projectOptions.value = fakeList.filter((item) => {
        return item.name.toLowerCase().includes(query.toLowerCase())
      })
      loadingProject.value = false
    }, 200)
  } else if (projectOptions.value.length === 0) {
    // query 为空，且projectOptions 为空，表示首次请求全部
    loadingProject.value = true
    setTimeout(() => {
      projectOptions.value = fakeList
      loadingProject.value = false
    }, 200)
  }
}

function onAddingProject() {
  /*
  * TODO 点击“添加项目”按钮
  */
  console.log('onAddingProject')
  isAddingProject.value = true
}

function onAddProjectConfirm() {
  /*
  * TODO 确认添加项目
  */
  console.log('onAddProjectConfirm')

  if (addingProjectName.value) {
    setTimeout(() => {
      const fakeNewProject = { id: 666, name: addingProjectName.value }
      projectOptions.value.push({
        id: fakeNewProject.id,
        name: fakeNewProject.name,
      })
      ruleForm.currentProjectId = fakeNewProject.id
      clearAddingState()
    }, 500)
  } else {
    ElMessage({
      message: '项目名称不能为空',
      type: 'error',
    })
  }
}

function clearAddingState() {
  /*
  * TODO 取消添加项目
  */
  console.log('clearAddingState')

  addingProjectName.value = ''
  isAddingProject.value = false
}

function onIconClicked() {
  /*
  * 点击Icon 图标，显示同步弹窗
  */
  formDialogVisible.value = true
}
</script>

<template>
  <div class="axshare-root">
    <el-dialog title="原型同步 - pmtoolkit.org" width="500" v-model="formDialogVisible">
      <el-form
        ref="ruleFormRef"
        :model="ruleForm"
        :rules="formRules"
        label-width="auto"
        class="demo-ruleForm"
        status-icon
      >
        <el-form-item label="同步到" :label-width="formLabelWidth" prop="serverType">
          <el-radio-group v-model="ruleForm.serverType" class="ml-4" :change="onServerTypeChanged">
            <el-radio :value="0" aria-selected="true" size="large">PMToolkit.org</el-radio>
            <el-radio :value="1" size="large">自建服务器</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="服务器地址" v-if="ruleForm.serverType===1" :label-width="formLabelWidth"
                      prop="serverAddress">
          <el-input v-model="ruleForm.serverAddress" />
        </el-form-item>
        <el-form-item v-if="currentToken !== ''" label="项目" :label-width="formLabelWidth" prop="currentProjectId">
          <el-select
            v-model="ruleForm.currentProjectId"
            placeholder="请选择或新增项目"
            filterable
            remote
            remote-show-suffix
            :remote-method="getRemoteProjects"
            :loading="loadingProject"
          >
            <el-option
              v-for="project in projectOptions"
              :key="project.id"
              :label="project.name"
              :value="project.id"
            />
            <template #footer>
              <el-button v-if="!isAddingProject" text bg size="small" @click="onAddingProject">新增项目</el-button>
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
        <el-form-item v-else :label-width="formLabelWidth">
          <el-button type="primary" @click="goAuth">去授权</el-button>
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="formDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="onSubmitForm">同步</el-button>
        </div>
      </template>
    </el-dialog>
    <el-dialog
      v-model="syncDialogVisible"
      title="同步中..."
      width="600"
    >
      <el-progress
        :text-inside="true"
        :stroke-width="26"
        :percentage="syncPercentage"
        striped
        style="margin: 50px 10px;"
      />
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
</style>
