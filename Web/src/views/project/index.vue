<script>
import {Message, MessageBox} from 'element-ui'
import {formatDate} from '@/utils/filters'
import {getProjectList, addProject, updateProject, deleteProject} from '@/api/project'

export default {
  name: 'Project',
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
  directives: {
    permission: {
      // TODO

    }
  },
  data() {
    return {
      list: null,
      listLoading: false,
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
    }
  },
  created() {
    this.listLoading = true
    this.fetchData()
  },
  // watch:{},
  methods: {
    filterItemChange(itemName) {
      // 页面筛选项目变更
      if (this.pageFilter[itemName] === '') {
        this.pageFilter[itemName] = undefined
      }
      this.fetchData()
    },
    fetchData() {
      // 获取列表数据
      this.listLoading = true
      const params = this.pageFilter
      getProjectList(params).then(response => {
        this.list = response
        if (this.list.length === 0) {
          Message.warning('没有数据可显示！')
        }
      }).finally(
        this.listLoading = false
      )
    },
    resetPageFilter() {
      // 重置页面筛选
      return {
        query: undefined,
        disabled: false,
        shared: undefined,
        user_id: undefined,
        page_number: 1,
        page_size: 30
      }
    },
    resetEditForm() {
      // 重置创建、编辑表单
      return {
        id: undefined,
        code: undefined,
        name: undefined,
        owner_id: undefined,
        teamwork_ids: undefined,
        shared: undefined,
        share_pwd: undefined,
        disabled: undefined,
        last_sync_at: undefined,
        created_at: undefined
      }
    },
    handleCreate() {
      // 响应【创建项目】按钮
      this.formEditData = this.resetEditForm()
      this.formTitle = '添加项目'
      this.dialogEditFormVisible = true
    },
    createProject() {
      // 创建项目
      addProject(this.formEditData).then(response => {
        this.fetchData()
        this.dialogEditFormVisible = false
      }).catch(error => {
        console.log(error)
      })
    },
    handleEdit(project) {
      // 响应【编辑】按钮
      this.formTitle = '编辑项目'
      this.formEditData = Object.assign({}, project)
      this.dialogEditFormVisible = true
    },
    editProject(data) {
      // 更新项目
      console.log('editProject ->', data || this.formEditData)
      updateProject(data || this.formEditData).then(response => {
        this.fetchData()
        this.dialogEditFormVisible = false
      }).catch(error => {
        console.log(error)
      })
    },
    handleDelete(project) {
      // 响应【删除】按钮
      MessageBox.confirm(`您确定要删除项目【${project.name}】吗？`, '删除项目', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'danger'
      }).then(() => {
        console.log(this.formEditData)
        this.deleteProject(project.code)
      }).catch(() => {})
    },
    deleteProject(project_code) {
      // 删除项目
      console.log('deleteProject ->', project_code)
      deleteProject({code: project_code}).then(response => {
        this.fetchData()
      })
    },
    handleViewVersion(project) {
      // 查看版本列表
      this.$router.push({
        name: 'Versions',
        params: {
          project_code: project.code,
          project_name: project.name
        }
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
          <el-form-item label="项目名称">
            <el-input v-model="pageFilter.query" clearable placeholder="项目名称" @change="filterItemChange('query')"/>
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
          <el-form-item label="用户ID" v-permission = "'admin'">
            <el-input v-model="pageFilter.user_id" clearable placeholder="用户ID"
                      @change="filterItemChange('user_id')"/>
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
              title="添加项目"
              @click="handleCreate()"
            />
            <el-button type="primary" size="mini" @click="fetchData">查询</el-button>
            <el-button size="mini" @click="pageFilter=resetPageFilter()">重置</el-button>
          </el-form-item>
        </div>
      </el-form>
    </div>
    <el-table
      v-loading="listLoading"
      :data="list"
      element-loading-text="Loading"
      border
      fit
      highlight-current-row
    >
      <el-table-column label="项目名称" min-width="200">
        <template v-slot="scope">
          <span>{{ scope.row.name }}</span>
        </template>
      </el-table-column>
      <el-table-column label="项目编码" min-width="80">
        <template v-slot="scope">
          {{ scope.row.code }}
        </template>
      </el-table-column>
      <!--      <el-table-column label="所有者" min-width="90" align="center">-->
      <!--        <template v-slot="scope">-->
      <!--          {{ scope.row.owner_name }}-->
      <!--        </template>-->
      <!--      </el-table-column>-->
      <!--      <el-table-column class-name="status-col" label="团队成员" min-width="95" align="center">-->
      <!--        <template v-slot="scope">-->
      <!--          {{ scope.row.teamwork_names ? scope.row.teamwork_names : '-' }}-->
      <!--        </template>-->
      <!--      </el-table-column>-->
      <el-table-column align="center" prop="created_at" label="是否分享" min-width="100">
        <template v-slot="scope">{{ scope.row.shared | sharedFilter }}</template>
      </el-table-column>
      <el-table-column align="center" label="分享密码" min-width="80">
        <template v-slot="scope">
          {{ scope.row.share_pwd ? scope.row.share_pwd : '-' }}
        </template>
      </el-table-column>
      <el-table-column class-name="status-col" label="状态" min-width="70" align="center">
        <template v-slot="scope">
          <el-tag :type="scope.row.disabled | disabledFilter">{{ scope.row.disabled ? '停用' : '启用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column align="center" prop="last_sync_at" label="最近同步时间" width="170">
        <template v-slot="scope">
          <i v-if="scope.row.last_sync_at" class="el-icon-time"/>
          <span>{{ scope.row.last_sync_at | formatDate('yyyy-MM-dd HH:mm:ss') }}</span>
        </template>
      </el-table-column>
      <el-table-column align="center" prop="created_at" label="创建时间" width="170">
        <template v-slot="scope">
          <i class="el-icon-time"/>
          <span>{{ scope.row.created_at | formatDate('yyyy-MM-dd HH:mm:ss') }}</span>
        </template>
      </el-table-column>
      <el-table-column fixed="right" align="center" prop="created_at" label="操作" min-width="130">
        <template v-slot="scope">
          <el-button
            type="success"
            plain
            size="mini"
            icon="el-icon-edit"
            circle
            title="编辑"
            @click="handleEdit(scope.row)"
          />
          <el-button
            type="primary"
            plain
            size="mini"
            icon="el-icon-view"
            circle
            title="查看版本"
            @click="handleViewVersion(scope.row)"
          />
          <el-button
            type="danger"
            plain
            size="mini"
            icon="el-icon-delete"
            circle
            title="删除"
            @click="handleDelete(scope.row)"
          />
        </template>
      </el-table-column>
    </el-table>

    <el-dialog :title="formTitle" :visible.sync="dialogEditFormVisible">
      <el-form :model="formEditData">
        <el-form-item label="项目名称" :label-width="formEditLabelWidth">
          <el-input v-model="formEditData.name" autocomplete="off" maxlength="25"/>
        </el-form-item>
        <el-form-item label="项目编码" :label-width="formEditLabelWidth">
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
        <el-form-item label="状态" :label-width="formEditLabelWidth">
          <el-radio-group v-model="formEditData.disabled">
            <el-radio :label="false">启用</el-radio>
            <el-radio :label="true" @change="formEditData.shared=0">停用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="最近同步时间" :label-width="formEditLabelWidth">
          <el-date-picker
            v-model="formEditData.last_sync_at"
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
        <el-button type="primary" @click="formEditData.id ? editProject() : createProject()">确 定</el-button>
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

.add-btn {
  margin-right: 15px;
}
</style>
