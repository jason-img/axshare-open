<script>
import {Message, MessageBox} from 'element-ui'
import {formatDate} from '@/utils/filters'
import {getUserList, updateUser} from '@/api/user'

export default {
  name: 'User',
  filters: {
    disabledFilter(status) {
      const statusMap = {
        false: 'success',
        true: 'danger'
      }
      return statusMap[status]
    },
    formatDate: formatDate
  },
  data() {
    return {
      upload_avatar_url: '/user/avatar/upload',
      list: null,
      listLoading: false,
      pageFilter: this.resetPageFilter(),
      formTitle: '',
      dialogEditFormVisible: false,
      formEditData: this.resetEditForm(),
      formEditLabelWidth: '120px'
    }
  },
  created() {
    this.listLoading = true
    this.fetchData()
  },
  // watch:{},
  methods: {
    filterItemChange(itemName) {
      // 页面筛选用户变更
      if (this.pageFilter[itemName] === '') {
        this.pageFilter[itemName] = undefined
      }
      this.fetchData()
    },
    fetchData() {
      // 获取列表数据
      this.listLoading = true
      const params = this.pageFilter
      getUserList(params).then(response => {
        console.log(response)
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
        deleted: false,
        role: undefined,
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
    handleEdit(project) {
      // 响应【编辑】按钮
      this.formTitle = '编辑用户'
      this.formEditData = Object.assign({}, project)
      this.dialogEditFormVisible = true
    },
    editUser() {
      // 更新用户
      console.log('editUser ->', this.formEditData)
      updateUser(this.formEditData).then(response => {
        console.log(response)
        this.fetchData()
        this.dialogEditFormVisible = false
      }).catch(error => {
        console.log(error)
      })
    },
    handleViewProject(project) {
      // 查看用户的项目列表
      this.$router.push({
        name: 'Projects',
        params: {
          project_code: project.code,
          project_name: project.name
        }
      })
    },
    handleAvatarSuccess(res, file) {
      console.log('handleAvatarSuccess ->', res, file)

      this.formEditData.avatar = URL.createObjectURL(file.raw)
    },
    beforeAvatarUpload(file) {
      console.log('beforeAvatarUpload ->', file)

      const isJPG = file.type === 'image/jpeg'
      const isLt2M = file.size / 1024 / 1024 < 2

      if (!isJPG) {
        this.$message.error('上传头像图片只能是 JPG 格式!')
      }
      if (!isLt2M) {
        this.$message.error('上传头像图片大小不能超过 2MB!')
      }
      return isJPG && isLt2M
    }
  }
}
</script>

<template>
  <div class="app-container">
    <div class="filter-container">
      <el-form :inline="true" :model="pageFilter" label-width="80px">
        <div class="filter-left-container">
          <el-form-item label="用户名称">
            <el-input v-model="pageFilter.query" clearable placeholder="用户名或全名"
                      @change="filterItemChange('query')"/>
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
          <el-form-item label="删除">
            <el-select
              v-model="pageFilter.deleted"
              placeholder="删除"
              clearable
              @change="filterItemChange('deleted')"
            >
              <el-option label="未删除" :value="false"/>
              <el-option label="已删除" :value="true"/>
            </el-select>
          </el-form-item>
          <el-form-item label="角色">
            <el-select v-model="pageFilter.role" placeholder="状态" clearable @change="filterItemChange('role')">
              <el-option label="用户" value="user"/>
              <el-option label="管理员" value="admin"/>
            </el-select>
          </el-form-item>
        </div>
        <div class="filter-right-container">
          <el-form-item>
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
      <el-table-column label="用户ID">
        <template v-slot="scope">
          <span>{{ scope.row.uid }}</span>
        </template>
      </el-table-column>
      <el-table-column label="头像" min-width="50">
        <template v-slot="scope">
          <img :src="scope.row.avatar" v-if="scope.row.avatar" style="height: 40px" alt=""/>
        </template>
      </el-table-column>
      <el-table-column label="用户名" min-width="80">
        <template v-slot="scope">
          <span>{{ scope.row.username }}</span>
        </template>
      </el-table-column>
      <el-table-column label="全名" min-width="80">
        <template v-slot="scope">
          <span>{{ scope.row.fullname }}</span>
        </template>
      </el-table-column>
      <el-table-column class-name="status-col" label="角色" min-width="70" align="center">
        <template v-slot="scope">
          <span>{{ scope.row.role === 'admin' ? '管理员' : '用户' }}</span>
        </template>
      </el-table-column>
      <el-table-column class-name="status-col" label="状态" min-width="70" align="center">
        <template v-slot="scope">
          <el-tag :type="scope.row.disabled | disabledFilter">{{ scope.row.disabled ? '停用' : '启用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column class-name="status-col" label="删除" min-width="70" align="center">
        <template v-slot="scope">
          <el-tag :type="scope.row.deleted | disabledFilter">{{ scope.row.deleted ? '已删除' : '未删除' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column align="center" prop="last_login_at" label="最近登录时间" width="170">
        <template v-slot="scope">
          <i v-if="scope.row.last_login_at" class="el-icon-time"/>
          <span>{{ scope.row.last_login_at | formatDate('yyyy-MM-dd HH:mm:ss') }}</span>
        </template>
      </el-table-column>
      <el-table-column align="center" prop="modified_at" label="更新时间" width="170">
        <template v-slot="scope">
          <i class="el-icon-time"/>
          <span>{{ scope.row.modified_at | formatDate('yyyy-MM-dd HH:mm:ss') }}</span>
        </template>
      </el-table-column>
      <el-table-column align="center" prop="created_at" label="注册时间" width="170">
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
            title="查看项目"
            @click="handleViewProject(scope.row)"
          />
        </template>
      </el-table-column>
    </el-table>

    <el-dialog :title="formTitle" :visible.sync="dialogEditFormVisible">
      <el-form :model="formEditData">
        <el-form-item label="ID" :label-width="formEditLabelWidth">
          <el-input v-model="formEditData.uid" autocomplete="off" maxlength="25" disabled/>
        </el-form-item>
        <el-form-item label="用户名" :label-width="formEditLabelWidth">
          <el-input v-model="formEditData.username" autocomplete="off" maxlength="25" disabled/>
        </el-form-item>
        <el-form-item label="全名" :label-width="formEditLabelWidth">
          <el-input v-model="formEditData.fullname" autocomplete="off" maxlength="25"/>
        </el-form-item>
        <el-form-item label="头像" :label-width="formEditLabelWidth">
          <el-upload
            class="avatar-uploader"
            :action="upload_avatar_url"
            :show-file-list="false"
            :on-success="handleAvatarSuccess"
            :before-upload="beforeAvatarUpload">
            <img v-if="formEditData.avatar" :src="formEditData.avatar" class="avatar" alt="">
            <i v-else class="el-icon-plus avatar-uploader-icon"></i>
          </el-upload>
        </el-form-item>

        <el-form-item label="角色" :label-width="formEditLabelWidth">
          <el-radio-group v-model="formEditData.role">
            <el-radio label="user">用户</el-radio>
            <el-radio label="admin">管理员</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="状态" :label-width="formEditLabelWidth">
          <el-radio-group v-model="formEditData.disabled">
            <el-radio :label="false">启用</el-radio>
            <el-radio :label="true" @change="formEditData.shared=0">停用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="删除" :label-width="formEditLabelWidth">
          <el-radio-group v-model="formEditData.deleted">
            <el-radio :label="false">未删除</el-radio>
            <el-radio :label="true">已删除</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="最近登录时间" :label-width="formEditLabelWidth">
          <el-date-picker
            v-model="formEditData.last_login_at"
            type="datetime"
            disabled
            placeholder="选择日期时间"
          />
        </el-form-item>
        <el-form-item label="更新时间" :label-width="formEditLabelWidth">
          <el-date-picker
            v-model="formEditData.modified_at"
            type="datetime"
            disabled
            placeholder="选择日期时间"
          />
        </el-form-item>
        <el-form-item label="注册时间" :label-width="formEditLabelWidth">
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
        <el-button type="primary" @click="editUser">确 定</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<style scoped>
.avatar-uploader .el-upload {
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
}

.avatar-uploader .el-upload:hover {
  border-color: #409EFF;
}

.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 80px;
  height: 80px;
  line-height: 80px;
  text-align: center;
}

.avatar {
  width: 80px;
  height: 80px;
  display: block;
}
</style>
