<script>
import {getMsgList, createMsg, editMsg} from "@/api/msgSync";
import {formatDate} from '@/utils/filters'
import {Message, MessageBox} from "element-ui";
import {updateProject} from "@/api/project";

export default {
  name: 'msgSync',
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
      platform: 'mobile',
      beforeBlurMsg: undefined,
      dataList: [],
      listLoading: false,
      pageFilter: this.resetPageFilter(),
    }
  },
  created() {
    this.fetchData()
  },
  methods: {
    fetchData() {
      // 获取列表数据
      this.listLoading = true
      const params = this.pageFilter
      getMsgList(params).then(response => {
        this.dataList = response
        if (this.dataList.length === 0) {
          Message.warning('没有数据可显示！')
        }
      }).finally(
        this.listLoading = false
      )
    },
    filterItemChange(itemName) {
      // 页面筛选项目变更
      if (this.pageFilter[itemName] === '') {
        this.pageFilter[itemName] = undefined
      }
      this.fetchData()
    },
    handleCreate() {
      this.listLoading = true
      createMsg({msg: '新消息'}).then(response => {
        this.fetchData()
      }).finally(
        this.listLoading = false
      )
    },
    handleFocus(msg) {
      this.beforeBlurMsg = msg
    },
    handleBlur(row) {
      console.log('handleMsgChange ->', row)
      if (row.msg !== this.beforeBlurMsg) {
        this.updateMsg({id: row.id, msg: row.msg})
      }
    },
    handleDisable(msgId) {
      console.log('handleMsgDisable ->', msgId)
      MessageBox.confirm(`是否删除ID: ${msgId}的消息？`, '删除消息', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'danger'
      }).then(() => {
        this.updateMsg({id: msgId, disabled: true})
      }).catch(() => {
      })
    },
    updateMsg(data) {
      this.listLoading = true
      editMsg(data).then(response => {
        console.log(response)
        Message.success('保存成功！')
        this.fetchData()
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
  },
}
</script>

<template>
  <div class="app-container">
    <div class="filter-container">
      <el-form :inline="true" :model="pageFilter" label-width="80px">
        <div class="filter-left-container">
          <el-form-item label="消息内容">
            <el-input v-model="pageFilter.query" clearable @change="filterItemChange('query')"/>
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
        </div>
        <div class="filter-right-container">
          <el-form-item>
            <el-button type="primary" size="mini" @click="fetchData">查询</el-button>
            <el-button size="mini" @click="pageFilter=resetPageFilter()">重置</el-button>
            <el-button class="add-btn" icon="el-icon-plus" size="mini" @click="handleCreate()">新增</el-button>
          </el-form-item>
        </div>
      </el-form>
    </div>
    <template v-for="item in dataList">
      <el-card class="box-card">
        <div slot="header" class="clearfix">
          <el-tag :type="item.disabled | disabledFilter" title="状态">ID：{{ item.id }}</el-tag>
          <span style="margin-left: 25px;" title="最近更新时间">
            <i class="el-icon-time" style="margin-right: 2px;"></i>
            {{ item.modified_at | formatDate }}
          </span>
          <i class="el-icon-close disableIcon" @click="handleDisable(item.id)"></i>
        </div>
        <div class="text item">
          <el-input type="textarea" v-model="item.msg" maxlength='1024'
                    show-word-limit :autosize='{ minRows: 3 }' @focus='handleFocus(item.msg)'
                    @blur="handleBlur(item)"></el-input>
        </div>
      </el-card>
    </template>
  </div>
</template>

<style scoped>
.disableIcon {
  float: right;
  cursor: pointer;
}

.disableIcon:hover {
  color: red;
}

.add-btn {
  margin-left: 25px;
  background: orangered;
  color: white;
}

.box-card {
  width: 100%;
  margin-bottom: 15px;
}

.card-footer {
  margin-top: 5px;
}
</style>
