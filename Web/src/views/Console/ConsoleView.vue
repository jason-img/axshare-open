<script setup>
import ConsoleSidebar from "./components/ConsoleSidebar.vue";
import ConsoleHeader from './components/ConsoleHeader.vue';
</script>

<template>
  <ConsoleSidebar/>
  <div class="main-container">
    <ConsoleHeader/>
    <div class="app-main">
      <div class="content-panel">
        <div class="search-area">
          <div class="search-outer search-box">
            <div class="search">
              <div class="search-left"></div>
              <div class="search-right"></div>
            </div>
          </div>
        </div>
        <div class="main-area">
          <div class="table-panel">
            <div class="table-panel-header table-panel-header-bottom">
              <div class="table-panel-header-left"></div>
              <div class="table-panel-header-right"></div>
            </div>
            <div class="table-panel-content">
              <el-table/>
            </div>
            <div class="table-panel-footer table-panel-footer-top">
              <div style="text-align: right;">
                <el-pagination/>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.main-container {
  height: 100%;
  transition: margin-left .28s;
  margin-left: 150px;
  position: relative;
}

.app-main {
  padding-top: 65px;
}

.content-panel {
  margin: 4px;
}

.search-outer {
  box-sizing: border-box;
  position: relative;
  padding-top: 3px;
  min-height: 36px;
  color: #606266;
  background-color: #fff;
  border-radius: 5px;
}

.search {
  display: flex;
  justify-content: space-between;
  padding: 0 8px;
  background-color: #fff;
  border-radius: 6px;
  height: 34px;
  overflow: hidden;
  transition: height .3s ease-in;
}

.search-left {
  flex: 1;
}

.search-right {
  padding-top: 2px;
}

.main-area {
  margin-top: 4px;
  padding: 8px;
  color: #606266;
  background-color: #fff;
  border-radius: 5px;
}

.table-panel-header-bottom {
  padding-bottom: 10px;
}

.table-panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-panel-header-left {
  flex: 1;
}

.table-panel-footer-top {
  padding-top: 10px;
}
</style>