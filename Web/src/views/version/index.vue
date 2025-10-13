<script>
import clipboard from 'clipboard'
import {Message, MessageBox} from 'element-ui'
import {formatDate} from '@/utils/filters'
import {getVersionList, addVersion, updateVersion, deleteVersion, cleanVersionHtml} from '@/api/version'

export default {
  name: 'Version',
  filters: {
    disabledFilter(status) {
      const statusMap = {
        false: 'success',
        true: 'danger'
      }
      return statusMap[status]
    },
    sharedFilter(status) {
      const statusMap = {
        0: '未分享',
        1: '公开分享',
        2: '密码分享'
      }
      return statusMap[status]
    },
    formatDate: formatDate
  },
  data() {
    return {
      list: null,
      listLoading: false,
      project_code: null,
      project_name: null,
      pageFilter: this.resetPageFilter(),
      formTitle: '',
      dialogEditFormVisible: false,
      formEditData: this.resetEditForm(),
      formEditLabelWidth: '120px'
    }
  },
  computed: {
    canEditCode() {
      return this.formEditData.id === undefined
    },
    canEditName() {
      return this.formTitle === '编辑版本' && this.formEditData.code === 0
    }
  },
  created() {
    this.project_code = this.$route.params.project_code
    this.project_name = this.$route.params.project_name
    if (this.project_code) {
      this.pageFilter.project_code = this.project_code
      this.listLoading = true
      this.fetchData()
    }
  },
  // watch:{},
  methods: {
    filterItemChange(itemName) {
      // 页面筛选项变更
      if (this.pageFilter[itemName] === '') {
        this.pageFilter[itemName] = undefined
      }
      this.fetchData()
    },
    handleUnlock() {
      // TODO 手动解锁
      Message.warning('TODO handleUnlock 手动解锁')
    },
    handleChangeAxureVersion(new_val, old_val) {
      // 实际修改Axure 版本时给出提醒
      if (old_val && new_val !== old_val) {
        MessageBox.confirm(`修改Axure版本可能导致已上传的原型无法访问！确定要将Axure版本从${old_val}修改为${new_val}吗？`, '修改Axure版本', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'danger'
        }).catch(() => {
          this.formEditData.axure_version = old_val
        })
      }
    },
    handleCreate() {
      // 响应【创建版本】按钮
      this.formEditData = this.resetEditForm()
      this.formTitle = '添加版本'
      this.dialogEditFormVisible = true
    },
    createVersion() {
      // 创建版本
      addVersion(this.formEditData).then(response => {
        console.log(response)
        this.fetchData()
        this.dialogEditFormVisible = false
      }).catch(error => {
        console.log(error)
      })
    },
    handleEdit(project) {
      // 响应【编辑】按钮
      this.formTitle = '编辑版本'
      this.formEditData = Object.assign({}, project)
      this.dialogEditFormVisible = true
    },
    editVersion(data) {
      // 更新版本
      console.log('editVersion ->', data || this.formEditData)
      updateVersion(data || this.formEditData).then(response => {
        console.log(response)
        this.fetchData()
        this.dialogEditFormVisible = false
      }).catch(error => {
        console.log(error)
      })
    },
    handleDelete(data) {
      const version = data[0]
      const action = data[1]
      let msg = ''
      let title = ''
      if (action === 'deleteVersion') {
        msg = `您确定要删除版本【${version.name}】吗？`
        title = '删除版本'
      } else if (action === 'cleanHtml') {
        msg = `您确定要清空版本【${version.name}】的HTML文件吗？`
        title = '清空版本HTML文件'
      } else {
        console.log('未知动作 ->', action)
        return
      }

      MessageBox.confirm(msg, title, {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'danger'
      }).then(() => {
        console.log(this.formEditData)
        this.deleteVersion(version.id, action)
      }).catch(() => {
      })

    },
    deleteVersion(version_id, action = 'deleteVersion') {
      // 删除版本
      console.log('deleteVersion ->', version_id, 'action ->', action)
      deleteVersion({version_id: version_id, action: action}).then(response => {
        console.log(response)
        this.fetchData()
      })
    },
    handleCopyLink(data) {
      const version = data[0]
      const action = data[1]
      const shareLink = `${document.location.origin}/share/${version.project_code}/${version.code}/#g=1`
      if (action === 'copy') {
        clipboard.copy(shareLink)
        Message.success('已复制到剪贴板！')
      } else {
        window.open(shareLink, '_blank')
      }
    },
    resetPageFilter() {
      // 重置页面筛选
      return {
        project_code: this.project_code,
        query: undefined,
        disabled: false,
        shared: undefined,
        page_number: 1,
        page_size: 30
      }
    },
    resetEditForm() {
      // 重置创建、编辑表单
      return {
        id: undefined,
        project_code: this.project_code,
        code: undefined,
        name: undefined,
        owner_id: undefined,
        teamwork_ids: undefined,
        shared: undefined,
        share_pwd: undefined,
        axure_version: undefined,
        disabled: undefined,
        modified_at: undefined,
        created_at: undefined
      }
    },
    fetchData() {
      this.listLoading = true
      getVersionList(this.pageFilter).then(response => {
        console.log(response)
        this.list = response
        if (this.list.length === 0) {
          Message.warning('没有数据可显示！')
        }
      }).finally(
        this.listLoading = false
      )
    },
    sharedVersion(version) {
      Message({
        message: `分享功能开发中，敬请期待。。。`,
        type: 'warning',
        duration: 2 * 1000
      })
    }
  }
}
</script>

<template>
  <div class="app-container">
    <div class="filter-container">
      <el-form :inline="true" :model="pageFilter" label-width="80px">
        <div class="filter-left-container">
          <el-form-item label="版本名称">
            <el-input v-model="pageFilter.query" clearable placeholder="版本名称" @change="filterItemChange('query')"/>
          </el-form-item>
          <el-form-item label="状态">
            <el-select
              v-model="pageFilter.disabled"
              placeholder="状态"
              clearable
              @change="filterItemChange('disabled')"
            >
              <el-option label="启用" :value="false"/>
              <el-option label="停用" :value="true"/>
            </el-select>
          </el-form-item>
          <el-form-item label="是否分享">
            <el-select v-model="pageFilter.shared" placeholder="状态" clearable @change="filterItemChange('shared')">
              <el-option label="未分享" :value="0"/>
              <el-option label="公开分享" :value="1"/>
              <el-option label="密码分享" :value="2"/>
            </el-select>
          </el-form-item>
        </div>
        <div class="filter-right-container">
          <el-form-item>
            <el-button
              class="add-btn"
              type="plan"
              icon="el-icon-plus"
              circle
              size="mini"
              title="添加版本"
              @click="handleCreate()"
            />
            <el-button type="primary" size="mini" @click="fetchData">查询</el-button>
            <el-button size="mini" @click="pageFilter=resetPageFilter()">重置</el-button>
          </el-form-item>
        </div>
      </el-form>
    </div>
    <div style="height: 10px"/>
    <el-table
      v-loading="listLoading"
      :data="list"
      element-loading-text="Loading"
      border
      fit
      highlight-current-row
    >
      <el-table-column label="项目名称" min-width="150">
        <template v-slot="scope">
          <span>{{ scope.row.project_name }}</span>
        </template>
      </el-table-column>
      <el-table-column label="项目编码" width="80">
        <template v-slot="scope">
          {{ scope.row.project_code }}
        </template>
      </el-table-column>
      <el-table-column label="版本名称" min-width="200">
        <template v-slot="scope">
          <span>{{ scope.row.name }}</span>
        </template>
      </el-table-column>
      <el-table-column label="版本编码" width="80">
        <template v-slot="scope">
          {{ scope.row.code }}
        </template>
      </el-table-column>
      <el-table-column label="Axure版本" width="90">
        <template v-slot="scope">
          {{ scope.row.axure_version ? scope.row.axure_version : '(未指定)' }}
        </template>
      </el-table-column>
      <el-table-column align="center" prop="created_at" label="是否分享" width="100">
        <template v-slot="scope">
          {{ scope.row.shared | sharedFilter }}
        </template>
      </el-table-column>
      <el-table-column align="center" label="分享密码" width="80">
        <template v-slot="scope">
          {{ scope.row.share_pwd ? scope.row.share_pwd : '-' }}
        </template>
      </el-table-column>
      <el-table-column class-name="status-col" label="状态" width="70" align="center">
        <template v-slot="scope">
          <el-tag :type="scope.row.disabled | disabledFilter">{{ scope.row.disabled ? '停用' : '启用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column align="center" label="同步锁" width="80">
        <template v-slot="scope">
          {{ scope.row.lock_code === 0 ? '无' : scope.row.lock_code }}
        </template>
      </el-table-column>
      <el-table-column align="center" prop="modified_at" label="更新/同步时间" width="170">
        <template v-slot="scope">
          <i class="el-icon-time"/>
          <span>{{ scope.row.modified_at | formatDate('yyyy-MM-dd HH:mm:ss') }}</span>
        </template>
      </el-table-column>
      <el-table-column align="center" prop="created_at" label="创建时间" width="170">
        <template v-slot="scope">
          <i class="el-icon-time"/>
          <span>{{ scope.row.created_at | formatDate('yyyy-MM-dd HH:mm:ss') }}</span>
        </template>
      </el-table-column>
      <el-table-column fixed="right" align="center" prop="created_at" label="操作" width="150">
        <template v-slot="scope">
          <el-button
            v-if="scope.row.lock_code !== 0"
            type="warning"
            plain
            size="mini"
            icon="el-icon-lock"
            circle
            title="手动解锁"
            @click="handleUnlock(scope.row)"
          />
          <el-button
            type="success"
            plain
            size="mini"
            icon="el-icon-edit"
            circle
            title="编辑"
            @click="handleEdit(scope.row)"
          />

          <el-dropdown @command="handleCopyLink" style="margin: 0 5px;">
            <span class="el-dropdown-link">
              <el-button
                type="primary"
                plain
                size="mini"
                icon="el-icon-link"
                circle
              />
            </span>
            <el-dropdown-menu v-slot="dropdown1">
              <el-dropdown-item :command="[scope.row, 'copy']">复制链接</el-dropdown-item>
              <el-dropdown-item :command="[scope.row, 'open']">打开链接</el-dropdown-item>
            </el-dropdown-menu>
          </el-dropdown>

          <el-dropdown @command="handleDelete" style="margin: 0 5px;">
            <span class="el-dropdown-link">
              <el-button
                type="danger"
                plain
                size="mini"
                icon="el-icon-delete"
                circle
              />
            </span>
            <el-dropdown-menu v-slot="dropdown2">
              <el-dropdown-item :command="[scope.row, 'cleanHtml']">清空HTML文件</el-dropdown-item>
              <el-dropdown-item :command="[scope.row, 'deleteVersion']">删除版本</el-dropdown-item>
            </el-dropdown-menu>
          </el-dropdown>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog :title="formTitle" :visible.sync="dialogEditFormVisible">
      <el-form :model="formEditData">
        <el-form-item label="版本名称" :label-width="formEditLabelWidth">
          <el-input v-model="formEditData.name" autocomplete="off" :disabled="!canEditName" maxlength="25"/>
        </el-form-item>
        <el-form-item label="版本编码" :label-width="formEditLabelWidth">
          <el-input v-model="formEditData.code" autocomplete="off" :disabled="!canEditCode" maxlength="4">
            <i class="el-icon-edit"/>
          </el-input>
        </el-form-item>
        <el-form-item label="是否分享" :label-width="formEditLabelWidth">
          <el-radio-group v-model="formEditData.shared">
            <el-radio :label="0">不分享</el-radio>
            <el-radio :label="1">公开分享</el-radio>
            <el-radio :label="2">密码分享</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="formEditData.shared === 2" label="分享密码" :label-width="formEditLabelWidth">
          <!--<el-input autocomplete="off" disabled value="分享密码开发中，敬请期待。。。" />-->
          <el-input v-model="formEditData.share_pwd" autocomplete="off" maxlength="8"/>
        </el-form-item>
        <el-form-item label="Axure版本" :label-width="formEditLabelWidth">
          <el-select ref="ruleFormAxureVersion" v-model="formEditData.axure_version" placeholder="请选择"
                     @change="(currentValue) => handleChangeAxureVersion(currentValue, $refs['ruleFormAxureVersion'].value)">
            <el-option
              v-for="item in [8,9,10]"
              :key="item"
              :label="item"
              :value="item"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" :label-width="formEditLabelWidth">
          <el-radio-group v-model="formEditData.disabled">
            <el-radio :label="false">启用</el-radio>
            <el-radio :label="true" @change="formEditData.shared=0">停用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="更新/同步时间" :label-width="formEditLabelWidth">
          <el-date-picker
            v-model="formEditData.modified_at"
            type="datetime"
            disabled
            placeholder="选择日期时间"
          />
        </el-form-item>
        <el-form-item label="创建时间" :label-width="formEditLabelWidth">
          <el-date-picker
            v-model="formEditData.created_at"
            type="datetime"
            disabled
            placeholder="选择日期时间"
          />
        </el-form-item>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button @click="dialogEditFormVisible = false">取 消</el-button>
        <el-button type="primary" @click="formEditData.id ? editVersion() : createVersion()">确 定</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<style scoped>
.app-container {
  padding-top: 10px;
}

i {
  margin-right: 2px;
}

.lock-code {
  color: orangered;
}
</style>
