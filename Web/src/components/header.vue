<script setup lang="js">
import router from "@/router.js";

</script>

<template>
  <div class="fixed-header">
    <div class="navbar">
      <div class="hamburger-container"></div>
      <div class="right-menu">
        <el-button type="text" class="top-btn" @click="router.push({name: 'console'})">控制台</el-button>
      </div>
    </div>
  </div>
</template>

<style scoped>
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
}

.navbar .right-menu {
  float: right;
  height: 100%;
  line-height: 30px;
}
</style>