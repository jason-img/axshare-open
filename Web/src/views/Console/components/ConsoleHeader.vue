<script setup lang="js">
import router from "@/router.js";
import {Close} from '@element-plus/icons-vue'
import {onMounted} from "vue";

function gotoConsole() {
  if (router.currentRoute.value.name !== 'console') {
    router.push({name: 'console'})
  } else {
    router.push({name: 'console1'})
  }
}

</script>

<template class="fixed-header">
  <div class="navbar">
    <div class="hamburger-container"></div>
    <el-breadcrumb class="app-breadcrumb breadcrumb-container"/>
    <div class="right-menu">
      <el-button type="text" class="nav-btn" @click="gotoConsole">控制台</el-button>
      <el-dropdown class="user-info-container">
        <span>Username</span>
        <el-dropdown-item/>
      </el-dropdown>
    </div>
  </div>
  <div class="tags-view-container">
    <el-button class="close-btn" type="primary">
      <el-icon>
        <Close/>
      </el-icon>
    </el-button>
    <el-scrollbar class="scroll-container tags-view-wrapper"></el-scrollbar>
    <ul class="contextmenu">
      <li data-v-8e747f54="">刷新</li>
      <li data-v-8e747f54="">关闭</li>
      <li data-v-8e747f54="">关闭其他</li>
      <li data-v-8e747f54="">关闭所有</li>
    </ul>
  </div>
</template>

<style scoped>
.el-button--primary {
  color: #fff;
  background-color: #0bb78e;
  border-color: #0bb78e;
}

.el-button--primary:focus, .el-button--primary:hover {
  background: #3cc5a5;
  border-color: #3cc5a5;
  color: #fff;
}

.fixed-header {
  position: fixed;
  top: 0;
  right: 0;
  z-index: 9;
  width: calc(100% - 150px);
  transition: width .28s;
}

.navbar {
  height: 30px;
  overflow: hidden;
  position: relative;
  background: #24c69a;
  box-shadow: 0 1px 4px rgba(0, 21, 41, .08);
}

.navbar .hamburger-container {
  line-height: 30px;
  height: 100%;
  float: left;
  cursor: pointer;
  transition: background .3s;
  -webkit-tap-highlight-color: transparent;
  padding: 0 15px;
}

.app-breadcrumb {
  display: inline-block;
  font-size: 14px;
  line-height: 30px;
  margin-left: 8px;
}

.navbar .right-menu {
  float: right;
  height: 100%;
  line-height: 30px;
}

.navbar .nav-btn {
  padding: 5px;
  color: #fff !important;
  background: transparent !important;
  border: 0;
}

.navbar .right-menu .user-info-container {
  margin-right: 20px;
  margin-left: 20px;
  color: #fff;
  cursor: pointer;
}

.tags-view-container {
  height: 34px;
  width: 100%;
  background: #fff;
  border-bottom: 1px solid #d8dce5;
  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, .12), 0 0 3px 0 rgba(0, 0, 0, .04);
  display: flex;
  align-items: center;
}

.tags-view-container .close-btn {
  flex: none;
  margin: 0 5px;
  padding: 5px;
  border-radius: 1px;
}

.tags-view-container .tags-view-wrapper {
  flex: 1;
}

.tags-view-container .contextmenu {
  left: 0;
  top: 0;
  display: none;

  margin: 0;
  background: #fff;
  z-index: 3000;
  position: absolute;
  list-style-type: none;
  padding: 5px 0;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 400;
  color: #333;
  box-shadow: 2px 2px 3px 0 rgba(0, 0, 0, .3);
}
</style>