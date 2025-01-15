<script setup>

</script>

<template class="app-wrapper openSidebar hasTagsView">
  <div class="sidebar-container has-logo is-collapsed">
    <div class="sidebar-logo-container collapse"></div>
    <div class="el-scrollbar"></div>
    <span></span>
  </div>
</template>

<style scoped>
.sidebar-container {
  transition: width .28s;
  width: 150px !important;
  background-color: #2eb58d;
  height: 100%;
  position: fixed;
  top: 0;
  bottom: 0;
  left: 0;
  z-index: 1001;
  overflow: hidden;
  box-sizing: border-box;
}

.app-wrapper {
  position: relative;
  height: 100%;
  width: 100%;
}

.sidebar-container.has-logo .el-scrollbar {
  height: calc(100% - 50px);
}

.menu-item {
  overflow: hidden;
  padding: 15px 10px;
  white-space: nowrap;
  color: #fff;
  cursor: pointer;
  outline: 0 solid #fff;
  font-size: 14px;
}
</style>