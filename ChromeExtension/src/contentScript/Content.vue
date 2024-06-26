<template>
  <div class="axshare-root">
    <el-dialog title="原型同步 - pmtoolkit.org" width="600px" v-model="dialogFormVisible">
      <el-form
        ref="ruleFormRef"
        style="max-width: 600px"
        :model="ruleForm"
        :rules="rules"
        label-width="auto"
        class="demo-ruleForm"
        status-icon
      >
        <el-form-item label="同步到" :label-width="formLabelWidth">
          <el-radio-group v-model="ruleForm.serverType" class="ml-4">
            <el-radio :value="0" aria-selected="true" size="large">PMToolkit.org</el-radio>
            <el-radio :value="1" size="large">自建服务器</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="服务器地址" v-if="ruleForm.serverType===1" :label-width="formLabelWidth">
          <el-input v-model="ruleForm.serverAddress" />
        </el-form-item>
        <el-form-item label="扩展密码" v-if="ruleForm.serverType===1" :label-width="formLabelWidth">
          <el-input v-model="ruleForm.serverPass" />
        </el-form-item>
        <el-form-item label="项目" :label-width="formLabelWidth">
          <el-select
            v-model="ruleForm.project"
            placeholder="请选择或新增项目"
            filterable
            remote
            reserve-keyword
            remote-show-suffix
            :remote-method="getRemoteProject"
            :loading="projectLoading"
          >
            <el-option label="Zone No.1" value="shanghai" />
            <el-option label="Zone No.2" value="beijing" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogFormVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm">同步</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, ref, reactive } from 'vue'

const dialogFormVisible = ref(false)
const formLabelWidth = '140px'
const ruleFormRef = ref()
const projectLoading = ref(false)
const projects = ref([])
const ruleForm = reactive({
  serverType: ref(0),
  serverAddress: '',
  serverPass: '',
  project: '',
})

const rules = reactive({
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
  serverPass: [
    {
      required: true,
      message: '请输入服务器密码',
      trigger: 'blur',
    },
  ],
  project: [
    {
      required: true,
      message: '请选择要同步的原型项目',
      trigger: 'change',
    },
  ],
})

onMounted(() => {
  injectIcon()
})

function injectIcon() {
  let ul = document.getElementById('inspectControlFrameHeader')
  if (ul == null) {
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
  // icon.addEventListener('mouseenter', onIconMouseEnter)
  // icon.addEventListener('mouseleave', onIconMouseLeave)
  icon.addEventListener('click', onIconClicked)
}

const submitForm = async (formEl) => {
  console.log('SyncProject')
  if (!formEl) return
  await formEl.validate((valid, fields) => {
    if (valid) {
      console.log('submit!')
    } else {
      console.log('error submit!', fields)
    }
  })
}

function getRemoteProject(query) {
  const myList = [
    '123',
    '234',
    '345'
  ]
  if (query) {
    projectLoading.value = true
    setTimeout(() => {
      projectLoading.value = false
      projects.value = myList
      // projects.value = myList.value.filter((item) => {
      //   return item.label.toLowerCase().includes(query.toLowerCase())
      // })
    }, 200)
  } else {
    projects.value = []
  }
}

function onIconClicked() {
  dialogFormVisible.value = !dialogFormVisible.value
}
</script>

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
